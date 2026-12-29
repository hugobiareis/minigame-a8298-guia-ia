"""Confere o volume de jogos sem gravar nada.   conferir.py ALVO [--depois-de PLANO]

Com --depois-de, confere o resultado de um plano ainda nao gravado.
"""
import collections, struct, sys
from cartao import Disco, abrir, ler_plano, volumes


def conferir(disco, v):
    """Devolve (problemas, avisos, resumo)."""
    prob, avi, dono = [], [], {}
    t = v.spf * 512
    if any(disco.raw(v.F + i * t, t) != bytes(v.fat) for i in range(1, v.nf)):
        prob.append("as copias da FAT sao diferentes")
    usados, arq, pastas = set(v.cadeia(v.raiz)), 0, collections.defaultdict(list)
    for n, a, c, s, q in v.andar():
        pastas[n.rpartition("/")[0]].append((n.rpartition("/")[2], a))
        if not c:
            if s: prob.append(f"{n}: tem tamanho mas nao tem dados")
            continue
        ch = v.cadeia(c)
        if any(v.prox(k) == 0 for k in ch): prob.append(f"{n}: aponta para bloco livre")
        if not a & 16:
            arq += 1
            if len(ch) != -(-s // v.cs): avi.append(f"{n}: quantidade de blocos diferente do tamanho")
        for k in ch:                                    # a mesma cadeia com dois nomes e normal (BUSCA)
            if dono.setdefault(k, c) != c: prob.append(f"{n}: divide blocos com outro arquivo"); break
        usados.update(ch)
    orf = sum(1 for k in range(2, v.ncl + 2) if v.prox(k) and k not in usados)
    if orf: avi.append(f"{orf} blocos ocupados sem dono ({orf * v.cs / 1e6:.1f} MB); nao atrapalham")
    livres = v.livres()
    fs = disco.raw(v.B + v.fsinfo * 512, 512)
    if fs[:4] == b"RRaA" and struct.unpack_from("<I", fs, 488)[0] != livres: avi.append("contador de espaco livre desatualizado")
    for p, l in pastas.items():
        nomes = [x[0].lower() for x in l]
        if len(set(nomes)) != len(nomes): prob.append(f"{p}: nomes repetidos")
        jogos = [x for x in nomes if not x.endswith((".sav", ".stat"))]
        if p.count("/") == 1 and p.startswith("GAME/") and jogos != sorted(jogos): avi.append(f"{p}: fora de ordem alfabetica")
    return prob, avi, f"{arq} arquivos, {livres * v.cs / 1e6:.0f} MB livres"


if __name__ == "__main__":
    if len(sys.argv) not in (2, 4): raise SystemExit(__doc__)
    d, v = abrir(sys.argv[1], "jogos")
    if len(sys.argv) == 4:
        for o, _, x in ler_plano(sys.argv[3])[1]: d.edit(o, x)
        v = volumes(d)
    p, a, r = conferir(d, v["jogos"])
    print(r); [print("aviso:", x) for x in a]; [print("PROBLEMA:", x) for x in p[:50]]
    print("RESULTADO:", "com problemas" if p else "certo"); raise SystemExit(bool(p))
