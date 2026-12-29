"""Grava uma imagem completa em um cartao. APAGA TUDO o que houver nele.

  restaurar.py IMAGEM.img ALVO                      mostra o que faria e o codigo
  restaurar.py IMAGEM.img ALVO --confirmo CODIGO    grava e confere

Serve para voltar ao backup e para criar o segundo cartao de testes.
"""
import hashlib, os, sys
from cartao import Disco, Erro, sha256_de
from escrita import Alvo

if len(sys.argv) not in (3, 5):
    raise SystemExit(__doc__)
img, alvo = sys.argv[1:3]
if not os.path.isfile(img + ".sha256"):
    raise Erro("imagem sem arquivo .sha256; use uma feita por backup.py")
d = Disco(alvo); tam = os.path.getsize(img)
if d.tamanho < tam:
    raise Erro(f"o cartao tem {d.tamanho} bytes e a imagem {tam}: nao cabe")
ini = d.base(0, 1 << 20); d.f.close()
sha = sha256_de(img)
if sha != open(img + ".sha256").read().split()[0].lower():
    raise Erro("a imagem nao confere com o sha256")
cod = "R" + hashlib.sha256(sha.encode() + str(d.tamanho).encode() + ini).hexdigest()[:8]
if len(sys.argv) == 3:
    print(f"vai APAGAR o disco {alvo} ({d.tamanho / 1e9:.2f} GB) e gravar {img}. Nada gravado. Codigo: {cod}"); raise SystemExit
if sys.argv[3] != "--confirmo" or sys.argv[4] != cod:
    raise Erro("codigo nao confere; nada gravado")
w = Alvo(alvo)
with open(img, "rb") as f:
    o = 0
    while x := f.read(1 << 20):
        w.escrever(o, x); o += len(x)
        if o % (1 << 29) == 0: print(f"{o / 1e9:.1f} GB", flush=True)
    w.descarregar(); f.seek(0); o = 0
    while x := f.read(1 << 20):
        if w.ler(o, len(x)) != x: raise Erro(f"releitura diferente na posicao {o}; o cartao pode ser falso ou estar com defeito")
        o += len(x)
print("RESTAURADO e relido igual")
