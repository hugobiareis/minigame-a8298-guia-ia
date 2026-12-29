# Fundo, ícones e abertura

Trabalhe sempre a partir da pasta `sistema`, extraída do backup. Os arquivos novos têm o mesmo tamanho dos originais; isso permite trocá-los sem mexer na estrutura do sistema.

```
python tools/aparencia.py fundo sistema novos imagem.png
python tools/aparencia.py icones-extrair sistema icones HOME_
python tools/aparencia.py icones-trocar sistema novos icones
python tools/aparencia.py abertura sistema novos video.mp4
python tools/sistema.py trocar ALVO visual.plano apps/home0.bmp=novos/home0.bmp apps/home1.bmp=novos/home1.bmp apps/home2.bmp=novos/home2.bmp apps/theme.bin=novos/theme.bin system/logo/logo.mp4=novos/logo.mp4
```

## Fundo
- A tela mostra 856x480. No arquivo, a imagem fica girada 90 graus; a ferramenta cuida disso.
- Texturas e ruído comprimem mal e podem não caber. Prefira áreas lisas.
- Deixe o centro e a base sem detalhes importantes: os ícones ficam por cima.

## Ícones
- São 32 bits com transparência. Cada console tem 8 versões: `FCS` é o ícone selecionado, `UFCS` o normal, `TV` a saída para televisão e `CHI` o menu em chinês.
- Tamanhos: 163x163 na tela e 126x160 na TV. O fliperama usa 324x162 e 280x160.
- `HOME_OTHER_*` é o botão "Outros", que pode virar a busca.
- Edite os PNGs mantendo o nome do arquivo. Se um não couber, use menos cores e degradês.

## Abertura
- Formato que funciona: H.264 High 3.0, 852x480, 25 quadros por segundo, 2,2 segundos, com som AAC 44,1 kHz estéreo.
- O limite é o tamanho do vídeo original. A ferramenta reduz a qualidade se for preciso e completa o arquivo com um bloco vazio.
- Assista ao resultado e mostre-o à pessoa antes de gravar.

Desenhe personagens originais. Não copie personagens protegidos nem publique as artes no projeto.
