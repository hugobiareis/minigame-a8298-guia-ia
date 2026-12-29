"""Volume do sistema (firmware) do cartao.

  sistema.py identificar ALVO                      chip, volumes e se o modelo e conhecido
  sistema.py extrair ALVO PASTA                    copia os arquivos do sistema para uma pasta
  sistema.py trocar ALVO PLANO destino=arquivo...  plano para trocar arquivos do MESMO tamanho
                                                   ex.: apps/theme.bin=novos/theme.bin
A pasta extraida contem firmware do fabricante: nunca envie ao projeto.
"""
import glob, hashlib, json, os, re, sys
from cartao import Erro, abrir, salvar_plano

AQUI = os.path.dirname(os.path.abspath(__file__))


def fichas():
    return [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(AQUI, "..", "dispositivos", "*.json")))]


def identificar(alvo):
    d, v = abrir(alvo)
    print(f"tamanho: {d.tamanho} bytes ({d.tamanho / 1e9:.2f} GB)")
    ini = d.raw(0, 1 << 20)
    marcas = [f"{m.group().decode()} em {m.start()}" for m in re.finditer(rb"eGON\.BT\d|eGON\.\w{3}|softw\d+", ini)][:6]
    print("inicializacao:", "; ".join(marcas) or "nenhuma marca Allwinner (eGON) no primeiro MB", "| familia provavel:", "Allwinner" if marcas else "desconhecida")
    for k, x in v.items():
        print(f"volume {k}: {'FAT32' if x.f32 else 'FAT16'} no setor {x.B // 512}, blocos de {x.cs} bytes, {x.ncl * x.cs / 1e6:.0f} MB")
    if "sistema" not in v:
        print("SISTEMA NAO ENCONTRADO NO CARTAO: o firmware pode estar em memoria interna. O backup do cartao NAO garante o conserto."); return
    s = v["sistema"]
    arq = {n.lower(): hashlib.sha256(s.ler(c, t)).hexdigest() for n, a, c, t, q in s.andar() if not a & 16}
    print("arquivos do sistema:", len(arq))
    melhor = None
    for f in fichas():
        r = {n: arq.get(n) for n in f["sha256_fabrica"]}
        igual = sum(r[n] == h for n, h in f["sha256_fabrica"].items())
        fixos = all(r[n] == f["sha256_fabrica"][n] for n in f["arquivos_de_identidade"])
        print(f"ficha {f['id']}: {igual} de {len(r)} arquivos iguais aos de fabrica; diferentes: {[n for n, h in f['sha256_fabrica'].items() if r[n] != h]}")
        if fixos: melhor = f["id"]
    print("MODELO CONHECIDO: " + melhor if melhor else "MODELO NAO TESTADO: avise a pessoa e siga docs/06-modelo-novo.md")


def extrair(alvo, pasta):
    if os.path.exists(pasta) and os.listdir(pasta):
        raise Erro("a pasta de saida nao esta vazia")
    d, v = abrir(alvo, "sistema"); s = v["sistema"]; k = 0
    for n, a, c, t, q in s.andar():
        partes = [re.sub(r'[<>:"\\|?*\x00-\x1f]', "_", x).strip(" .") or "_" for x in n.split("/")]
        o = os.path.join(pasta, *partes)
        if a & 16: os.makedirs(o, exist_ok=True); continue
        os.makedirs(os.path.dirname(o), exist_ok=True); open(o, "wb").write(s.ler(c, t)); k += 1
    print(k, "arquivos extraidos em", pasta)


def trocar(alvo, plano, pares):
    d, v = abrir(alvo, "sistema"); s = v["sistema"]
    for p in pares:
        dest, _, org = p.partition("=")
        n, a, c, t, q = s.achar(dest); novo = open(org, "rb").read()
        if a & 16 or len(novo) != t: raise Erro(f"{dest} tem {t} bytes e o novo {len(novo)}; precisam ser iguais")
        ch = s.cadeia(c)
        if len(ch) != -(-t // s.cs): raise Erro(f"{dest}: cadeia inesperada")
        s.d.edit(s.pos(ch[0]), novo) if ch == list(range(ch[0], ch[0] + len(ch))) else [s.d.edit(s.pos(k), novo[i * s.cs:(i + 1) * s.cs]) for i, k in enumerate(ch)]
        if s.ler(c, t) != novo: raise Erro("conferencia do plano falhou")
    salvar_plano(d, v, plano, "trocar no sistema: " + ", ".join(p.partition("=")[0] for p in pares))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "identificar": identificar(a[1])
    elif len(a) == 3 and a[0] == "extrair": extrair(*a[1:])
    elif len(a) >= 4 and a[0] == "trocar": trocar(a[1], a[2], a[3:])
    else: raise SystemExit(__doc__)
