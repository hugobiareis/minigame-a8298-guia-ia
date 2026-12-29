# Menu, busca e correções

```
python tools/programas.py sistema novos so-jogos busca volta-lista controle-snes transparencia-snes
python tools/sistema.py trocar ALVO programas.plano apps/home.axf=novos/home.axf apps/explorer.axf=novos/explorer.axf apps/game_sfc.axf=novos/game_sfc.axf
```

Escolha só o que a pessoa quer. Mudanças no mesmo programa precisam ir juntas, porque cada execução parte do original.

| Mudança | Programa | O que faz | Situação |
|---|---|---|---|
| `so-jogos` | home | esconde filmes, música, e-book e ferramentas; os ajustes ficam | Testado |
| `busca` | explorer | "Outros" abre `e:\GAME\BUSCA`, que precisa existir | Testado |
| `volta-lista` | explorer | do primeiro jogo vai ao último, e o contrário | Testado |
| `controle-snes` | game_sfc | jogos que abriam mas não obedeciam ao controle | Testado |
| `transparencia-snes` | game_sfc | camadas que sumiam da tela | Só no PC |

## Como os programas são guardados

- `.axf` é um ELF para ARM. As seções de código e dados ficam comprimidas em blocos `AZ10`.
- `AZ10`: 4 bytes de marca, tamanho original, propriedade LZMA, dicionário e um fluxo LZMA1 **sem marcador de fim**. O módulo `lzma` do Python escreve esse marcador; por isso `az10.py` usa o 7-Zip.
- O bloco novo precisa caber no espaço do antigo. No `explorer` sobram poucos bytes: foi preciso zerar textos internos de depuração e código que deixou de ser usado.
- `theme.bin`: tabela em 0x740, 889 itens de 64 bytes, com nome em +4, posição em +56 e tamanho em +60.

## Por que cada correção funciona

- **controle-snes:** alguns jogos fazem uma 17ª leitura do controle para saber se ele está conectado. O emulador respondia "não". A mudança liga esse sinal para os dois controles.
- **transparencia-snes:** a transparência estava ligada, mas o modo de 16 bits de que ela depende estava desligado. Assim, tudo o que era desenhado só na tela secundária sumia. A mudança liga o modo. Cenas pesadas podem ficar um pouco menos fluidas.
- **volta-lista:** na primeira linha, "para cima" chamava a troca de página, que não faz nada na primeira página. A mudança chama a função de linha, que já sabe dar a volta, e corrige a posição da página.

## Descobrir uma mudança nova

1. Extraia o código com `az10.abrir` e desmonte-o como ARM (por exemplo, com o Capstone).
2. Procure a causa pelo comportamento e pelos textos do programa.
3. Prefira trocar poucas instruções, sem mudar tamanhos.
4. Simule o trecho no PC com muitas entradas, comparando antes e depois.
5. Registre o SHA-256 do código original junto dos endereços.
6. Teste no aparelho antes de chamar de "Testado".
