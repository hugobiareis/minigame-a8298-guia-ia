"""Lista, renomeia, ordena, remove e acrescenta jogos. Tudo vira plano; nada e gravado aqui.

  jogos.py listar ALVO LISTA.csv
      uma linha por jogo: caminho, tamanho, sha1, titulo_interno, nome_novo (vazio para preencher)

  jogos.py organizar ALVO PLANO [--nomes LISTA.csv] [--remover REMOVER.txt] [--adicionar NOVOS.csv] [--busca]
      --nomes      usa a coluna nome_novo (sem extensao); linhas vazias ficam como estao
      --remover    um caminho por linha, ex.: GAME/FC/Jogo.nes (sai de todas as pastas em que aparece)
      --adicionar  colunas arquivo;pasta;nome   ex.: C:/roms/a.sfc;SFC;Meu Jogo
      --busca      cria ou refaz GAME/BUSCA/<letra> com "Nome [CONSOLE]", sem ocupar espaco de novo
      As pastas de console ficam sempre em ordem alfabetica e os saves acompanham o jogo.

BUSCA e CLASSIC podem ter nomes que apontam para os MESMOS blocos da pasta do console. Por isso
nunca apague esses arquivos pelo Windows nem rode chkdsk: o jogo some dos dois lugares.
"""
import argparse, collections, csv, hashlib, re, struct
from cartao import Erro, abrir, salvar_plano, volumes
from conferir import conferir

ETIQUETA = dict(FC="NES", SFC="SNES", MD="MEGA", GB="GB", GBC="GBC", GBA="GBA", MAME="ARCADE")
POR_TIPO = dict(nes="NES", sfc="SNES", smc="SNES", gba="GBA", gb="GB", gbc="GBC", bin="MEGA", md="MEGA", gen="MEGA")   # ha jogos de NES nas pastas GB e GBC
SAVE = re.compile(r"(?i)^(.*?)(\d*\.stat|\.sav)$")
LIMITE_NOVOS = 300 << 20


def titulo_interno(nome, d):
    x = nome.rsplit(".", 1)[-1].lower(); t = b""
    if x in ("sfc", "smc"):
        h = 512 if len(d) % 1024 == 512 else 0
        for p in (0xFFC0, 0x7FC0):
            b = d[h + p:h + p + 32]
            if len(b) == 32 and struct.unpack_from("<H", b, 28)[0] ^ struct.unpack_from("<H", b, 30)[0] == 0xFFFF: t = b[:21]; break
    elif x == "gba": t = d[0xA0:0xAC]
    elif x in ("gb", "gbc"): t = d[0x134:0x143]
    elif x in ("bin", "md", "gen"): t = d[0x150:0x180]
    return re.sub(r"\s+", " ", "".join(chr(c) if 32 <= c < 127 else " " for c in t)).strip()


def listar(alvo, saida):
    d, v = abrir(alvo, "jogos"); v = v["jogos"]; visto, k = {}, 0
    with open(saida, "x", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(["caminho", "tamanho", "sha1", "titulo_interno", "nome_novo"])
        for n, a, c, s, q in v.andar():
            p = n.split("/")
            if a & 16 or len(p) < 3 or p[0] != "GAME" or p[1] in ("BUSCA",) or SAVE.match(n) or not c: continue
            if c not in visto: x = v.ler(c, s); visto[c] = (hashlib.sha1(x).hexdigest(), titulo_interno(n, x))
            w.writerow([n, s, *visto[c], ""]); k += 1
    print(k, "jogos em", saida)


# --- pastas
def entrada(b11, attr, c, tam, molde):
    e = bytearray(molde); e[:11] = b11; e[11] = attr; e[12] = 0
    struct.pack_into("<H", e, 20, c >> 16); struct.pack_into("<H", e, 26, c & 0xFFFF); struct.pack_into("<I", e, 28, tam); return bytes(e)


def nome_longo(nome, curto):
    k = 0
    for c in curto: k = ((k & 1) << 7) + (k >> 1) + c & 255
    u = nome.encode("utf-16le"); p = [u[i:i + 26] for i in range(0, len(u), 26)]
    if len(p[-1]) < 26: p[-1] = (p[-1] + b"\0\0").ljust(26, b"\xff")
    return b"".join(bytes([j | (0x40 if j == len(p) else 0)]) + p[j - 1][:10] + b"\x0f\0" + bytes([k]) + p[j - 1][10:22] + b"\0\0" + p[j - 1][22:] for j in range(len(p), 0, -1))


def montar(itens):
    """itens: (nome, atributo, bloco, tamanho, molde) -> bytes, em ordem alfabetica"""
    itens = sorted(itens, key=lambda x: x[0].lower()); r = b""
    rep = [n for n, k in collections.Counter(x[0].lower() for x in itens).items() if k > 1]
    if rep: raise Erro(f"nomes repetidos na mesma pasta: {rep[:5]}")
    for i, (n, a, c, t, m) in enumerate(itens):
        if len(n) > 200 or re.search(r'[\\/:*?"<>|\x00-\x1f]', n) or n != n.strip(" .") or not n: raise Erro(f"nome invalido: {n!r}")
        ext = "" if a & 16 else re.sub(r"[^A-Z0-9]", "", n.rpartition(".")[2].upper())[:3]
        curto = (f"G{i:07d}" + ext.ljust(3)).encode(); r += nome_longo(n, curto) + entrada(curto, a, c, t, m)
    return r


def regravar(v, c, itens, pai=None, molde=None):
    """Reescreve a pasta nos mesmos blocos, pedindo mais se faltar. c=None cria."""
    corpo = montar(itens)
    if c is None: ch = v.alocar(max(1, -(-(len(corpo) + 96) // v.cs))); cab = entrada(b".          ", 16, ch[0], 0, molde) + entrada(b"..         ", 16, pai, 0, molde)
    else:
        ch = v.cadeia(c); cab = v.d.raw(v.pos(c), 64); falta = -(-(len(corpo) + 96) // v.cs) - len(ch)
        if cab[:2] != b". " or cab[32:35] != b".. ": raise Erro("pasta sem inicio padrao")
        if falta > 0: n = v.alocar(falta); v.set(ch[-1], n[0]); ch += n
    v.escrever_blocos(ch, cab + corpo); return ch[0]


def organizar(a):
    d, vs = abrir(a.alvo, "jogos"); v = vs["jogos"]
    molde = lambda q: v.d.raw(q[-1], 32)
    tudo = {n: (x, c, s, q) for n, x, c, s, q in v.andar()}
    raiz = tudo["GAME"][1]; pastas = [n for n, e in tudo.items() if e[0] & 16 and re.fullmatch(r"GAME/[^/]+", n) and n != "GAME/BUSCA"]
    P = {p: [[n, x, c, s, molde(q)] for n, x, c, s, q in v.entradas(tudo[p][1]) if n not in (".", "..")] for p in pastas}
    antes, mapa, fora = {n for n in tudo}, {}, set()
    # remover: todos os nomes que usam os mesmos blocos
    if a.remover:
        for l in open(a.remover, encoding="utf-8-sig"):
            l = l.strip()
            if not l: continue
            if l not in tudo or tudo[l][0] & 16 or not l.startswith("GAME/"): raise Erro(f"nao e um jogo do cartao: {l}")
            fora.add(tudo[l][1])
        dentro = [n for n, e in tudo.items() if e[1] in fora and n.count("/") > 2 and not n.startswith("GAME/BUSCA/")]
        if dentro: raise Erro(f"jogos em subpastas (fliperama) ainda nao sao removidos por aqui: {dentro[:3]}")
        for p in P: P[p] = [i for i in P[p] if i[2] not in fora or i[1] & 16]
        for c in fora: v.liberar(c)
        print("saem:", sorted(n for n, e in tudo.items() if e[1] in fora))
    # renomear, levando os saves junto
    if a.nomes:
        for r in csv.DictReader(open(a.nomes, encoding="utf-8-sig"), delimiter=";"):
            novo, cam = r["nome_novo"].strip(), r["caminho"]
            if not novo: continue
            if cam not in tudo: raise Erro(f"a lista nao combina com o cartao: {cam}")
            if tudo[cam][1] in fora: continue
            if cam.count("/") > 2: raise Erro(f"subpastas nao sao renomeadas por aqui: {cam}")
            p, _, f = cam.rpartition("/"); alvo = novo + "." + f.rpartition(".")[2]; mapa[p, f] = alvo
        for (p, f), novo in mapa.items(): tudo_f = [i for i in P[p] if i[0] == f]; assert len(tudo_f) == 1; tudo_f[0].append(novo)
        for p in P:
            for i in P[p]:
                m = SAVE.match(i[0])
                if not m or len(i) == 6: continue
                for (p2, f), novo in mapa.items():
                    if p2 == p and m[1] == f: i.append(novo + m[2])
                    elif p2 == p and m[1] == f.rpartition(".")[0]: i.append(novo.rpartition(".")[0] + m[2])
            P[p] = [[i[5]] + i[1:5] if len(i) == 6 else i for i in P[p]]
    # acrescentar
    if a.adicionar:
        total, base = 0, molde(tudo["GAME"][3])
        for r in csv.DictReader(open(a.adicionar, encoding="utf-8-sig"), delimiter=";"):
            p, x = "GAME/" + r["pasta"].strip(), open(r["arquivo"], "rb").read(); ext = r["arquivo"].rpartition(".")[2].lower()
            if p not in P or p in ("GAME/MAME", "GAME/CLASSIC"): raise Erro(f"pasta nao aceita: {p}")
            if ext in ("smc", "sfc") and len(x) % 1024 == 512: x = x[512:]          # cabecalho de copiadora: o aparelho espera sem ele
            if ext == "smc": ext = "sfc"
            total += len(x)
            if total > LIMITE_NOVOS: raise Erro("mais de 300 MB de uma vez; divida em partes")
            ch = v.alocar(-(-len(x) // v.cs)); v.escrever_blocos(ch, x)
            P[p].append([r["nome"].strip() + "." + ext, 0x20, ch[0], len(x), base])
    for p in P: regravar(v, tudo[p][1], P[p])
    # busca
    tem = "GAME/BUSCA" in tudo
    if a.busca or tem:                                  # se existe, precisa acompanhar as mudancas
        B, ja = collections.defaultdict(list), set()
        for p in P:
            e = ETIQUETA.get(p[5:])
            if not e: continue
            for n, x, c, s, m in P[p]:
                if SAVE.match(n) or not c: continue
                L = n[0].upper() if n[0].isascii() and n[0].isalpha() else "0-9"
                base, _, ext = (n, "", "") if x & 16 else n.rpartition("."); e2 = POR_TIPO.get(ext.lower(), e); k = 1
                while True:                             # o mesmo nome pode existir em duas pastas
                    nb = base + (f" (v{k})" if k > 1 else "") + f" [{e2}]" + ("." + ext if ext else ""); k += 1
                    if (L, nb.lower()) not in ja: break
                ja.add((L, nb.lower())); B[L].append((nb, x, c, s, m))
        velhas = {n.rpartition("/")[2]: e for n, e in tudo.items() if re.fullmatch(r"GAME/BUSCA/[^/]+", n) and e[0] & 16}
        for n, e in tudo.items():                       # saves criados dentro da busca continuam la
            m = re.fullmatch(r"GAME/BUSCA/([^/]+)/([^/]+)", n)
            if m and SAVE.match(m[2]) and any(SAVE.match(m[2])[1] in (i[0], i[0].rpartition(".")[0]) for i in B[m[1]]): B[m[1]].append((m[2], *e[:3], molde(e[3])))
            elif m and SAVE.match(m[2]): raise Erro(f"o save {n} ficaria sem jogo; mova-o antes ou nao renomeie este jogo")
        md = molde(tudo["GAME"][3]); bc = tudo["GAME/BUSCA"][1] if tem else v.alocar(1)[0]; sub = []
        for L in sorted(set(B) | set(velhas)): sub.append((L, 16, regravar(v, velhas[L][1] if L in velhas else None, B[L], bc, md), 0, md))
        if not tem: v.escrever_blocos([bc], entrada(b".          ", 16, bc, 0, md) + entrada(b"..         ", 16, raiz, 0, md))
        regravar(v, bc, sub)
        if not tem:
            topo = [(n, x, c, s, molde(q)) for n, x, c, s, q in v.entradas(raiz) if n not in (".", "..")] + [("BUSCA", 16, bc, 0, md)]
            regravar(v, raiz, topo)
    # recentes: cada .KG guarda o caminho de um jogo
    k = 0
    for n, (x, c, s, q) in tudo.items():
        if not n.startswith("GAME_MEM") or x & 16 or not c: continue
        cam = v.ler(c, s).decode("latin1"); f = cam.replace("\\", "/").rpartition("/"); novo = mapa.get((f[0][3:], f[2]))
        if novo:
            b = (cam[:len(cam) - len(f[2])] + novo).encode("latin1", "replace")
            if len(b) <= v.cs: v.escrever_blocos(v.cadeia(c)[:1], b); v.d.edit(q[-1] + 28, struct.pack("<I", len(b))); k += 1
    v.fechar()
    v2 = volumes(d)["jogos"]; prob, avi, res = conferir(d, v2); dep = {n for n, *_ in v2.andar()}
    if prob: raise Erro("o plano deixaria problemas, nao foi salvo: " + "; ".join(prob[:5]))
    print(f"resultado previsto: {res} | saem {len(antes - dep)} nomes, entram {len(dep - antes)}, recentes ajustados {k}"); [print("aviso:", x) for x in avi]
    salvar_plano(d, vs, a.plano, "organizar jogos: " + ", ".join(x for x in ("nomes", "remover", "adicionar", "busca") if getattr(a, x)) )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="q", required=True)
    l = s.add_parser("listar"); l.add_argument("alvo"); l.add_argument("saida")
    o = s.add_parser("organizar"); o.add_argument("alvo"); o.add_argument("plano"); [o.add_argument("--" + x) for x in ("nomes", "remover", "adicionar")]; o.add_argument("--busca", action="store_true")
    a = p.parse_args(); listar(a.alvo, a.saida) if a.q == "listar" else organizar(a)
