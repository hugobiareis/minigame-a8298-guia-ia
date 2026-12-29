"""Testes com um cartao inventado (sem firmware e sem jogos).   python testes/testar.py"""
import csv, os, re, struct, subprocess, sys, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(AQUI, "..", "tools"); sys.path.insert(0, T)
from cartao import abrir

S = 512


def cria(p):
    """FAT16 no setor 40962 e FAT32 no 131074, como no A-8298."""
    tot = 24000; spf = 24; rsv = 32; o2 = 131074 * S; o1 = 40962 * S
    with open(p, "wb") as f:
        f.truncate(o2 + tot * S)
        b = bytearray(S); b[0:3] = b"\xeb\x3c\x90"; struct.pack_into("<HBHBHHBHHHII", b, 11, S, 4, 1, 2, 256, 40000, 0xF8, 88, 63, 255, 0, 0); b[39:43] = b"SIST"; b[54:62] = b"FAT16   "; b[510:] = b"\x55\xaa"
        f.seek(o1); f.write(b); F = bytearray(88 * S); struct.pack_into("<4H", F, 0, 0xFFF8, 0xFFFF, 0xFFFF, 0xFFFF)
        [(f.seek(o1 + S + i * 88 * S), f.write(F)) for i in (0, 1)]; r = o1 + S + 2 * 88 * S; d = r + 256 * 32
        e = lambda n, a, c, t: n + bytes([a]) + bytes(8) + struct.pack("<HHHHI", c >> 16, 0, 0, c & 0xFFFF, t)
        f.seek(r); f.write(e(b"APPS       ", 16, 2, 0)); f.seek(d); f.write(e(b"UM      BIN", 32, 3, 1000)); f.seek(d + 2048); f.write(b"A" * 1000)
        b = bytearray(S); b[0:3] = b"\xeb\x58\x90"; struct.pack_into("<HBHBHHBHHHII", b, 11, S, 8, rsv, 2, 0, 0, 0xF8, 0, 63, 255, 0, tot); struct.pack_into("<IHHIHH", b, 36, spf, 0, 0, 2, 1, 6); b[67:71] = b"JOGO"; b[82:90] = b"FAT32   "; b[510:] = b"\x55\xaa"
        f.seek(o2); f.write(b); fs = bytearray(S); fs[0:4] = b"RRaA"; fs[484:488] = b"rrAa"; fs[510:] = b"\x55\xaa"; f.seek(o2 + S); f.write(fs)
        F = bytearray(spf * S); D = o2 + (rsv + 2 * spf) * S; n = [2]; struct.pack_into("<2I", F, 0, 0x0FFFFFF8, 0x0FFFFFFF)
        def grava(x):
            k = max(1, -(-len(x) // 4096)); c = n[0]; n[0] += k; f.seek(D + (c - 2) * 4096); f.write(x)
            for i in range(k): struct.pack_into("<I", F, (c + i) * 4, c + i + 1 if i < k - 1 else 0x0FFFFFFF)
            return c
        raiz = grava(bytes(4096)); ini = lambda c, p: e(b".          ", 16, c, 0) + e(b"..         ", 16, p, 0)
        def pasta(pai, it): c = n[0]; grava(ini(c, pai) + b"".join(it(c) if callable(it) else it)); return c
        fc = [e(x, 32, grava(y), len(y)) for x, y in ((b"ZELDA   NES", b"z" * 9000), (b"MARIO   NES", b"m" * 5000), (b"MARIO   SAV", b"s" * 100))]
        cf = pasta(0, fc); cs = pasta(0, [e(b"KIRBY   SFC", 32, grava(b"k" * 40000), 40000)]); cm = pasta(0, []); cj = pasta(cm, [e(b"JOGO    KG ", 32, grava(b"g" * 6000), 6000)])
        f.seek(D + (cm - 2) * 4096); f.write(ini(cm, 0) + e(b"ARCADE1    ", 16, cj, 0))
        g = pasta(0, [e(b"FC         ", 16, cf, 0), e(b"SFC        ", 16, cs, 0), e(b"MAME       ", 16, cm, 0)])
        x = b"e:\\GAME\\FC\\MARIO.NES"; gm = pasta(0, [e(b"REC00   KG ", 32, grava(x), len(x))])
        f.seek(D); f.write(e(b"GAME       ", 16, g, 0) + e(b"GAME_MEM   ", 16, gm, 0)); [(f.seek(o2 + (rsv + i * spf) * S), f.write(F)) for i in (0, 1)]


def roda(*a, falha=False):
    r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(T, a[0]), *a[1:]], capture_output=True, text=True, encoding="utf-8")
    assert (r.returncode != 0) == falha, f"{a}\n{r.stdout}\n{r.stderr}"
    return r.stdout + r.stderr


def aplica(plano, img, bk, *x):
    c = re.search(r"Codigo: (\w+)", roda("gravar.py", plano, img, *x))[1]; return roda("gravar.py", plano, img, "--backup", bk, "--confirmo", c, *x)


def nomes(img): return {n: (c, t) for n, a, c, t, q in abrir(img, "jogos")[1]["jogos"].andar() if not a & 16}


with tempfile.TemporaryDirectory() as t:
    j = lambda *x: os.path.join(t, *x)
    cria(j("c.img")); print(roda("sistema.py", "identificar", j("c.img"))); roda("backup.py", j("c.img"), j("bk.img")); roda("conferir.py", j("c.img")); orig = open(j("c.img"), "rb").read()
    roda("backup.py", j("c.img"), j("bk.img"), falha=True)
    roda("jogos.py", "listar", j("c.img"), j("l.csv")); L = list(csv.DictReader(open(j("l.csv"), encoding="utf-8-sig"), delimiter=";")); assert len(L) == 4, L
    for r in L: r["nome_novo"] = {"GAME/FC/MARIO.NES": "Super Mario", "GAME/FC/ZELDA.NES": "A Lenda"}.get(r["caminho"], "")
    w = csv.DictWriter(open(j("n.csv"), "w", newline="", encoding="utf-8-sig"), L[0].keys(), delimiter=";"); w.writeheader(); w.writerows(L); del w
    open(j("novo.smc"), "wb").write(b"h" * 512 + b"n" * 65536); open(j("a.csv"), "w", encoding="utf-8").write(f"arquivo;pasta;nome\n{j('novo.smc')};SFC;Novo Jogo\n")
    import gc; gc.collect()
    roda("jogos.py", "organizar", j("c.img"), j("1.plano"), "--nomes", j("n.csv"), "--adicionar", j("a.csv"), "--busca"); assert open(j("c.img"), "rb").read() == orig, "montar plano nao pode gravar"
    aplica(j("1.plano"), j("c.img"), j("bk.img")); roda("conferir.py", j("c.img")); N = nomes(j("c.img"))
    assert N["GAME/FC/Super Mario.SAV"][1] == 100 and N["GAME/SFC/Novo Jogo.sfc"][1] == 65536
    assert N["GAME/BUSCA/S/Super Mario [NES].NES"] == N["GAME/FC/Super Mario.NES"] and "GAME/BUSCA/A/ARCADE1 [ARCADE]/JOGO.KG" in N
    v = abrir(j("c.img"), "jogos")[1]["jogos"]; e = v.achar("GAME_MEM/REC00.KG"); assert v.ler(e[2], e[3]) == b"e:\\GAME\\FC\\Super Mario.NES"; v.d.f.close()
    open(j("r.txt"), "w", encoding="utf-8").write("GAME/FC/A Lenda.NES\n"); roda("jogos.py", "organizar", j("c.img"), j("2.plano"), "--remover", j("r.txt")); aplica(j("2.plano"), j("c.img"), j("bk.img")); roda("conferir.py", j("c.img")); N = nomes(j("c.img"))
    assert not [x for x in N if "Lenda" in x]
    open(j("um.bin"), "wb").write(b"B" * 1000); open(j("dois.bin"), "wb").write(b"B" * 999); roda("sistema.py", "trocar", j("c.img"), j("x.plano"), "apps/um.bin=" + j("dois.bin"), falha=True)
    roda("sistema.py", "trocar", j("c.img"), j("3.plano"), "apps/um.bin=" + j("um.bin")); aplica(j("3.plano"), j("c.img"), j("bk.img"))
    roda("gravar.py", j("1.plano"), j("c.img"), falha=True)
    for k in "321": aplica(j(k + ".plano"), j("c.img"), j("bk.img"), "--desfazer")
    assert open(j("c.img"), "rb").read() == orig, "desfazer precisa voltar ao inicio"
    open(j("c.img"), "r+b").write(b"\xff" * 5000); c = re.search(r"Codigo: (\w+)", roda("restaurar.py", j("bk.img"), j("c.img")))[1]; roda("restaurar.py", j("bk.img"), j("c.img"), "--confirmo", c); assert open(j("c.img"), "rb").read() == orig
    os.chmod(j("bk.img"), 0o644)
print("TODOS OS TESTES PASSARAM")
