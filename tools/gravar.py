"""Ensaia, grava, confere e desfaz planos.

  gravar.py PLANO ALVO                                   ensaio, so leitura; mostra o codigo de confirmacao
  gravar.py PLANO ALVO --backup IMG --confirmo CODIGO    grava, rele e desfaz sozinho se algo falhar
  gravar.py PLANO ALVO --backup IMG --confirmo CODIGO --desfazer

A IA so pode usar --confirmo depois do "sim" da pessoa para ESTE plano.
"""
import argparse, os
from cartao import Erro, abrir, ler_plano, sha256_de
from escrita import Alvo

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("plano"); p.add_argument("alvo"); p.add_argument("--backup"); p.add_argument("--confirmo"); p.add_argument("--desfazer", action="store_true")
a = p.parse_args()
m, tr = ler_plano(a.plano)
if a.desfazer:
    tr = [(o, d, v) for o, v, d in tr]
d, v = abrir(a.alvo)
if d.tamanho != m["tamanho"] or {k: x.serie for k, x in v.items()} != m["series"]:
    raise Erro("este plano foi feito para outro cartao")
if any(o < 32 * 512 or o % 512 or len(x) % 512 or o + len(x) > d.tamanho for o, x, _ in tr):
    raise Erro("plano com posicoes fora do limite")
for o, antes, depois in tr:
    atual = d.base(o, len(antes))
    if atual != antes:
        # um desfazer apos queda de energia encontra parte antes, parte depois
        if a.desfazer and all(atual[i:i + 512] in (antes[i:i + 512], depois[i:i + 512]) for i in range(0, len(antes), 512)):
            continue
        raise Erro("o cartao mudou desde que o plano foi feito (por exemplo, um save novo). Refaca o plano; nada gravado")
d.f.close()
codigo = ("D" if a.desfazer else "G") + sha256_de(a.plano)[:8]
print(f"ensaio certo: {m['descricao']} | {len(tr)} trechos, {sum(len(x) for _, x, _ in tr) / 1e6:.2f} MB")
if not a.confirmo:
    print("ENSAIO: nada gravado. Mostre a pessoa o que muda e peca o sim. Codigo:", codigo)
    raise SystemExit
if a.confirmo != codigo:
    raise Erro("codigo de confirmacao nao confere; nada gravado")
if not a.backup or not os.path.isfile(a.backup) or os.path.getsize(a.backup) != d.tamanho or not os.path.isfile(a.backup + ".sha256"):
    raise Erro("preciso do backup completo e conferido (backup.py) antes de gravar")
if os.path.exists(a.alvo) and os.path.samefile(a.backup, a.alvo):
    raise Erro("o alvo e o proprio backup; use uma copia")

w = Alvo(a.alvo)
ordem = sorted(tr, key=lambda t: -t[0])                 # dados e pastas antes das tabelas
ok = False
try:
    for o, _, depois in ordem:
        w.escrever(o, depois)
    w.descarregar()
    ok = all(w.ler(o, len(x)) == x for o, _, x in tr)
except OSError as e:
    print("falha:", e)
if not ok:
    try:
        for o, antes, _ in reversed(ordem):
            w.escrever(o, antes)
        w.descarregar()
        volta = all(w.ler(o, len(x)) == x for o, x, _ in tr)
    except OSError:
        volta = False
    raise Erro("gravacao falhou. " + ("Tudo voltou ao estado anterior." if volta else "NAO consegui desfazer: nao use o cartao; rode de novo com --desfazer ou restaure o backup."))
print("GRAVADO e relido igual. Agora rode conferir.py e teste no aparelho.")
