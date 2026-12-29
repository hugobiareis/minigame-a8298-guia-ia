"""Copia o cartao inteiro, inclusive as areas que o Windows nao mostra, e confere.

  backup.py ORIGEM SAIDA.img
"""
import hashlib, os, shutil, sys, time
from cartao import Disco, Erro, sha256_de

if len(sys.argv) != 3:
    raise SystemExit(__doc__)
org, sai = sys.argv[1:]
d = Disco(org)
if os.path.exists(sai):
    raise Erro("a saida ja existe; escolha outro nome")
if shutil.disk_usage(os.path.dirname(os.path.abspath(sai))).free < d.tamanho + (1 << 30):
    raise Erro(f"faltam {d.tamanho / 1e9:.1f} GB livres neste disco")
t, h, o = time.time(), hashlib.sha256(), 0
with open(sai, "xb") as f:
    while o < d.tamanho:
        x = d.base(o, min(1 << 22, d.tamanho - o))
        f.write(x); h.update(x); o += len(x)
        if o % (1 << 29) == 0:
            print(f"{o / 1e9:.1f} de {d.tamanho / 1e9:.1f} GB, {time.time() - t:.0f}s", flush=True)
print("conferindo: relendo o cartao e o arquivo...", flush=True)
h2, o = hashlib.sha256(), 0
while o < d.tamanho:
    x = d.base(o, min(1 << 22, d.tamanho - o)); h2.update(x); o += len(x)
if not h.digest() == h2.digest() == bytes.fromhex(sha256_de(sai)):
    raise Erro("as leituras nao batem: cartao ou leitor com defeito. Nao use este backup")
open(sai + ".sha256", "w").write(f"{h.hexdigest()}  {os.path.basename(sai)}\n")
os.chmod(sai, 0o444)
print(f"BACKUP CERTO em {time.time() - t:.0f}s | sha256 {h.hexdigest()} | guarde outra copia fora deste computador")
