"""Base das ferramentas: le cartao ou imagem, entende FAT16/FAT32 e monta planos de gravacao.

Nada aqui grava no cartao. As mudancas ficam em memoria (Disco.edit) e viram um
arquivo .plano, que so gravar.py aplica.
"""
import hashlib, io, json, os, struct, sys, zipfile

SETOR = 512
LBA_CONHECIDOS = (40962, 131074)      # sistema e jogos no A-8298 / X12
VARRER = 256 << 20                    # onde procurar volumes em modelo desconhecido
FIM = 0x0FFFFFF8


class Erro(SystemExit):
    def __init__(self, msg):
        super().__init__("ERRO: " + msg)


def eh_dispositivo(caminho):
    return caminho.startswith(("\\\\.\\", "/dev/"))


def tamanho_de(f, caminho):
    if eh_dispositivo(caminho) and os.name == "nt":
        import ctypes, msvcrt
        from ctypes import wintypes as W
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.DeviceIoControl.argtypes = [W.HANDLE, W.DWORD, W.LPVOID, W.DWORD, W.LPVOID, W.DWORD, ctypes.POINTER(W.DWORD), W.LPVOID]
        r, n = ctypes.c_longlong(), W.DWORD()
        if not k.DeviceIoControl(msvcrt.get_osfhandle(f.fileno()), 0x7405C, None, 0, ctypes.byref(r), 8, ctypes.byref(n), None):
            raise Erro("leitor sem cartao ou sem permissao de leitura")
        return r.value
    f.seek(0, 2)
    return f.tell()


class Disco:
    """Leitura por posicao absoluta, com as mudancas planejadas por cima."""

    def __init__(self, caminho):
        self.caminho = caminho
        try:
            self.f = open(caminho, "rb", 0)
            self.tamanho = tamanho_de(self.f, caminho)
        except OSError as e:
            raise Erro(f"nao consegui ler {caminho}: {e}")
        self.ed = {}

    def base(self, o, n):
        """Conteudo real, sem as mudancas planejadas."""
        a = o // SETOR * SETOR
        fim = -(-(o + n) // SETOR) * SETOR
        self.f.seek(a)
        r = bytearray()
        while len(r) < fim - a:
            x = self.f.read(min(1 << 20, fim - a - len(r)))
            if not x:
                raise Erro(f"leitura curta na posicao {a + len(r)}")
            r += x
        return bytes(r[o - a:o - a + n])

    def raw(self, o, n):
        a = o // SETOR * SETOR
        fim = -(-(o + n) // SETOR) * SETOR
        r = bytearray(self.base(a, fim - a))
        if self.ed:
            for s in range(a, fim, SETOR):
                if s in self.ed:
                    r[s - a:s - a + SETOR] = self.ed[s]
        return bytes(r[o - a:o - a + n])

    def edit(self, o, dados):
        i = 0
        while i < len(dados):
            s = (o + i) // SETOR * SETOR
            k = o + i - s
            n = min(SETOR - k, len(dados) - i)
            b = bytearray(dados[i:i + n]) if n == SETOR else bytearray(self.raw(s, SETOR))
            b[k:k + n] = dados[i:i + n]
            self.ed[s] = bytes(b)
            i += n


class Fat:
    """Volume FAT16 ou FAT32 dentro do disco."""

    def __init__(self, disco, base):
        self.d, self.B = disco, base
        b = self.boot = disco.raw(base, SETOR)
        if b[510:] != b"\x55\xaa":
            raise Erro(f"nao ha volume FAT no setor {base // SETOR}")
        self.f32 = b[82:87] == b"FAT32"
        self.bps, self.spc, rsv, self.nf, nraiz = struct.unpack_from("<HBHBH", b, 11)
        if self.bps != SETOR or not self.spc or not self.nf:
            raise Erro("volume com formato inesperado")
        self.spf = struct.unpack_from("<I", b, 36)[0] if self.f32 else struct.unpack_from("<H", b, 22)[0]
        self.raiz = struct.unpack_from("<I", b, 44)[0] if self.f32 else 0
        self.fsinfo = struct.unpack_from("<H", b, 48)[0] if self.f32 else 0
        self.F = base + rsv * SETOR
        self.R = self.F + self.nf * self.spf * SETOR
        self.nraiz = nraiz
        self.D = self.R + nraiz * 32
        self.cs = self.spc * SETOR
        total = struct.unpack_from("<H", b, 19)[0] or struct.unpack_from("<I", b, 32)[0]
        self.ncl = (total - rsv - self.nf * self.spf - nraiz * 32 // SETOR) // self.spc
        self.fat = bytearray(disco.raw(self.F, self.spf * SETOR))
        self.fat0 = bytes(self.fat)
        self.serie = b[67:71].hex() if self.f32 else b[39:43].hex()

    # --- tabela de blocos
    def prox(self, c):
        if self.f32:
            return struct.unpack_from("<I", self.fat, c * 4)[0] & 0x0FFFFFFF
        x = struct.unpack_from("<H", self.fat, c * 2)[0]
        return x | 0x0FFF0000 if x >= 0xFFF0 else x

    def set(self, c, x):
        if not self.f32:
            raise Erro("o volume do sistema nao pode mudar de estrutura; so troque arquivos do mesmo tamanho")
        struct.pack_into("<I", self.fat, c * 4, struct.unpack_from("<I", self.fat, c * 4)[0] & 0xF0000000 | x)

    def cadeia(self, c):
        r, visto = [], set()
        while 2 <= c < 0x0FFFFFF0:
            if c in visto or c >= self.ncl + 2:
                raise Erro(f"cadeia de blocos corrompida em {c}")
            visto.add(c)
            r.append(c)
            c = self.prox(c)
        return r

    def pos(self, c):
        return self.D + (c - 2) * self.cs

    def livres(self):
        return sum(1 for c in range(2, self.ncl + 2) if self.prox(c) == 0)

    def alocar(self, n):
        r, c = [], getattr(self, "_cur", 2)
        while len(r) < n and c < self.ncl + 2:
            if self.prox(c) == 0:
                r.append(c)
            c += 1
        if len(r) < n:
            raise Erro("nao ha espaco livre suficiente no cartao")
        self._cur = c
        for a, b in zip(r, r[1:] + [0x0FFFFFFF]):
            self.set(a, b)
        return r

    def liberar(self, c):
        for k in self.cadeia(c):
            self.set(k, 0)
        self._cur = 2

    def fechar(self):
        """Leva as mudancas da tabela para as copias da FAT e para o contador de espaco livre."""
        for i in range(0, len(self.fat), SETOR):
            if self.fat[i:i + SETOR] != self.fat0[i:i + SETOR]:
                for t in range(self.nf):
                    self.d.edit(self.F + t * self.spf * SETOR + i, bytes(self.fat[i:i + SETOR]))
        if self.f32:
            o = self.B + self.fsinfo * SETOR
            if self.d.raw(o, 4) == b"RRaA":
                self.d.edit(o + 488, struct.pack("<II", self.livres(), 2))

    # --- pastas e arquivos
    def blocos_dir(self, c):
        """[(posicao, bytes)] de uma pasta; c=0 e a raiz fixa do FAT16."""
        if not c and not self.f32:
            return [(self.R, self.d.raw(self.R, self.nraiz * 32))]
        return [(self.pos(k), self.d.raw(self.pos(k), self.cs)) for k in self.cadeia(c)]

    def entradas(self, c):
        """nome, atributo, bloco inicial, tamanho, [posicoes das entradas de 32 bytes]"""
        nome, slots = [], []
        for o, raw in self.blocos_dir(c):
            for i in range(0, len(raw), 32):
                e = raw[i:i + 32]
                if e[0] == 0:
                    return
                if e[0] == 0xE5:
                    nome, slots = [], []
                    continue
                if e[11] == 15:
                    nome.insert(0, e[1:11] + e[14:26] + e[28:32])
                    slots.append(o + i)
                    continue
                n83 = (e[:8].decode("cp437").rstrip() + "." + e[8:11].decode("cp437").rstrip()).rstrip(".")
                n = b"".join(nome).decode("utf-16le", "replace").split("\0")[0] if nome else n83
                q = slots + [o + i]
                nome, slots = [], []
                if e[11] & 8 or not n.strip("."):
                    continue
                alto = struct.unpack_from("<H", e, 20)[0] << 16 if self.f32 else 0
                yield n, e[11], alto | struct.unpack_from("<H", e, 26)[0], struct.unpack_from("<I", e, 28)[0], q

    def andar(self, c=None, p=""):
        for n, a, cl, s, q in self.entradas(self.raiz if c is None else c):
            yield p + n, a, cl, s, q
            if a & 16:
                yield from self.andar(cl, p + n + "/")

    def achar(self, caminho):
        c, r = self.raiz, None
        for parte in caminho.strip("/").split("/"):
            r = next((e for e in self.entradas(c) if e[0].lower() == parte.lower()), None)
            if r is None:
                raise Erro(f"nao achei {caminho}")
            c = r[2]
        return r

    def ler(self, c, tamanho):
        """Le um arquivo juntando blocos vizinhos."""
        r, ch, i = bytearray(), self.cadeia(c) if c else [], 0
        while i < len(ch) and len(r) < tamanho:
            j = i
            while j + 1 < len(ch) and ch[j + 1] == ch[j] + 1 and j - i < 255:
                j += 1
            r += self.d.raw(self.pos(ch[i]), (j - i + 1) * self.cs)
            i = j + 1
        if len(r) < tamanho:
            raise Erro("arquivo menor que o tamanho anotado")
        return bytes(r[:tamanho])

    def escrever_blocos(self, cadeia, dados):
        for i, k in enumerate(cadeia):
            p = dados[i * self.cs:(i + 1) * self.cs]
            self.d.edit(self.pos(k), p.ljust(self.cs, b"\0"))


def volumes(disco):
    """Acha os volumes FAT. Devolve {'sistema': Fat16, 'jogos': Fat32} (o que existir)."""
    def tentar(o):
        if o + SETOR > disco.tamanho:
            return None
        b = disco.raw(o, SETOR)
        if b[510:] == b"\x55\xaa" and b[0] in (0xEB, 0xE9) and (b[82:87] == b"FAT32" or b[54:59] == b"FAT16"):
            return Fat(disco, o)
    achados = [v for v in (tentar(l * SETOR) for l in LBA_CONHECIDOS) if v]
    if len(achados) < 2:
        achados, o = [], 0
        while o < min(VARRER, disco.tamanho):
            n = min(1 << 20, disco.tamanho - o)
            bloco = disco.raw(o, n)
            for i in range(0, n, SETOR):
                if bloco[i + 510:i + 512] == b"\x55\xaa" and (bloco[i + 82:i + 87] == b"FAT32" or bloco[i + 54:i + 59] == b"FAT16"):
                    try:
                        achados.append(Fat(disco, o + i))
                    except SystemExit:
                        pass
            o += n
    r = {}
    for v in achados:                       # a copia do setor de inicio do FAT32 vem depois: fica a primeira
        r.setdefault("jogos" if v.f32 else "sistema", v)
    return r


def abrir(caminho, *precisa):
    d = Disco(caminho)
    v = volumes(d)
    for p in precisa:
        if p not in v:
            raise Erro(f"nao encontrei o volume '{p}'; modelo desconhecido? veja docs/06-modelo-novo.md")
    return d, v


# --- planos
def salvar_plano(disco, vols, saida, descricao):
    """Guarda so os setores que mudam, com o conteudo de antes (para desfazer) e de depois."""
    tr = []
    for o in sorted(disco.ed):
        novo, velho = disco.ed[o], disco.base(o, SETOR)
        if novo == velho:
            continue
        if tr and tr[-1][0] + len(tr[-1][1]) == o and len(tr[-1][1]) < 1 << 20:
            tr[-1][1] += velho
            tr[-1][2] += novo
        else:
            tr.append([o, bytearray(velho), bytearray(novo)])
    if not tr:
        raise Erro("nada muda; plano nao criado")
    a, b = b"".join(t[1] for t in tr), b"".join(t[2] for t in tr)
    m = dict(formato=1, descricao=descricao, tamanho=disco.tamanho, series={k: v.serie for k, v in vols.items()},
             trechos=[[t[0], len(t[1])] for t in tr], sha_antes=hashlib.sha256(a).hexdigest(), sha_depois=hashlib.sha256(b).hexdigest())
    with zipfile.ZipFile(saida, "x", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        z.writestr("manifesto.json", json.dumps(m, ensure_ascii=False, indent=1))
        z.writestr("antes.bin", a)
        z.writestr("depois.bin", b)
    print(f"plano salvo: {saida} | {len(tr)} trechos, {len(b) / 1e6:.1f} MB | {descricao}")
    print("nada foi gravado no cartao. Proximo passo: ensaio com gravar.py")


def ler_plano(caminho):
    with zipfile.ZipFile(caminho) as z:
        m, a, b = json.loads(z.read("manifesto.json")), z.read("antes.bin"), z.read("depois.bin")
    if m.get("formato") != 1 or hashlib.sha256(a).hexdigest() != m["sha_antes"] or hashlib.sha256(b).hexdigest() != m["sha_depois"]:
        raise Erro("plano danificado")
    if len(a) != len(b) or sum(n for _, n in m["trechos"]) != len(a):
        raise Erro("plano incoerente")
    r, p = [], 0
    for o, n in m["trechos"]:
        r.append((o, a[p:p + n], b[p:p + n]))
        p += n
    return m, r


def sha256_de(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        while x := f.read(1 << 22):
            h.update(x)
    return h.hexdigest()


def info_disco_windows(caminho):
    """Dados do Windows sobre o disco fisico; usado para recusar discos do computador."""
    import re, subprocess
    m = re.fullmatch(r"\\\\\.\\PhysicalDrive(\d+)", caminho, re.I)
    if not m:
        raise Erro("use o caminho \\\\.\\PhysicalDriveN")
    ps = (f"$ErrorActionPreference='Stop'; $d=Get-Disk -Number {m[1]}; $l=@(Get-Partition -DiskNumber {m[1]} -ErrorAction SilentlyContinue | "
          "Where-Object DriveLetter | ForEach-Object {[string]$_.DriveLetter}); @{barramento=[string]$d.BusType; boot=($d.IsBoot -or $d.IsSystem); "
          "nome=$d.FriendlyName; tamanho=$d.Size; letras=$l} | ConvertTo-Json -Compress")
    s = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    if s.returncode:
        raise Erro("o Windows nao informou os dados do disco")
    r = json.loads(s.stdout)
    r["letras"] = [x for x in r["letras"] if x.strip("\0 ")]
    return r


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
