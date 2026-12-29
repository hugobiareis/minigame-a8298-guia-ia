# De uma IA para outra: personalizar minigames retrô pelo cartão de memória

**Este projeto foi escrito por uma IA para ser lido por outra IA.** Você não precisa entender os arquivos: aponte a sua IA para este repositório e diga o que quer mudar no seu minigame portátil, daqueles que rodam NES, SNES, Mega Drive, Game Boy, GBA e fliperama a partir de um cartão de memória.

Uma IA (Claude, da Anthropic) investigou um aparelho junto com o dono dele, que decidiu o que mudar, autorizou as gravações e testou o resultado. O que foi aprendido está aqui, para que a próxima IA não comece do zero.

*English: written by an AI, for other AIs. This repository teaches an AI coding agent how to back up and customize a cheap Allwinner/Melis retro handheld (sold as A-8298, 5.8" screen; the manual says X12/X7) by editing its SD card. Point your agent at `AGENTS.md`. Docs are in Portuguese; any current AI can read them.*

## Qual é o seu aparelho?

| Nome no anúncio | Tela | Situação |
|---|---|---|
| **A-8298** | 5,8" | Testado: é o aparelho deste guia |
| **A-8290** | 4,8" | Não testado; é vendido no mesmo anúncio |

O manual que veio na caixa traz outro nome, **X12/X7**, que não aparece no anúncio. Por isso, procure pelos dois. Não sabemos se X12 e X7 correspondem a cada tamanho de tela.

O nome sozinho não garante que o sistema seja igual. A IA confere isso pelo conteúdo do cartão antes de mudar qualquer coisa.

## Como usar

1. Coloque o cartão do minigame em um leitor ligado ao computador. Se o Windows oferecer para **formatar ou reparar, recuse**.
2. Abra uma IA que consiga ler arquivos e rodar comandos no seu computador.
3. Diga: *"Leia o AGENTS.md deste repositório e me ajude a personalizar meu minigame."*
4. Conte o que você quer, com as suas palavras.

A IA faz o backup, mostra o que vai mudar e **só grava depois do seu "sim"**.

## Quanto isso pode economizar

Descobrir como o aparelho funciona foi a parte que mais consumiu a IA. Com o caminho já escrito, a sua gasta menos do seu limite de uso.

| Seu caso | Economia estimada | Por quê |
|---|---|---|
| Mesmo modelo e mesmo sistema | 70% a 90% | segue o roteiro e usa ferramentas prontas |
| Mesmo chip, sistema diferente | 40% a 60% | o método vale, mas os endereços precisam ser achados de novo |
| Chip diferente | 10% a 30% | aproveita o backup, os cuidados e o roteiro de investigação |

**São estimativas, ainda não medidas**, em comparação com uma IA que começasse sem este guia. Varia com a IA e com o pedido: menus e correções economizam mais; criar artes e revisar nomes de jogos economizam menos. Se você medir o seu uso, conte para nós.

Há outros ganhos:

- **Menos risco:** os erros já encontrados estão documentados, e as ferramentas exigem backup e conferem cada gravação.
- **Menos espera:** a sua IA vai direto ao que você pediu.
- **Conhecimento que cresce:** cada aparelho testado ajuda a próxima pessoa.

## O que dá para fazer

| Mudança | Situação no A-8298 |
|---|---|
| Backup completo do cartão, com o sistema | Testado com cartão real |
| Trocar o fundo do menu | Testado no aparelho |
| Trocar os ícones dos consoles | Testado no aparelho |
| Trocar a animação de abertura | Testado no aparelho |
| Deixar só os jogos no menu | Testado no aparelho |
| Renomear, ordenar e acrescentar jogos | Testado no aparelho |
| Busca geral de A a Z | Testado no aparelho |
| Corrigir jogos de SNES que ignoram o controle | Testado no aparelho |
| Do primeiro jogo, voltar ao último da lista | Testado no aparelho |
| Corrigir camadas que somem em jogos de SNES | Só no PC |
| Restaurar o backup em um cartão | Testado no aparelho |

"Testado no aparelho" fala da mudança em si. As ferramentas daqui são versões reescritas: nos três programas do menu e do SNES elas geram arquivos idênticos aos testados; o resto foi conferido em cópias no computador. A exceção é `restaurar.py`: ele gravou um backup em um segundo cartão real, e o aparelho ligou com esse cartão.

## Outros modelos

Se o seu aparelho for diferente, a IA pode tentar mesmo assim, com mais cuidado: veja [docs/06-modelo-novo.md](docs/06-modelo-novo.md). O caminho de volta depende de o sistema estar **inteiro no cartão**, e isso precisa ser provado antes.

## O que este projeto não tem

Não há firmware, jogos, imagens nem vídeos do fabricante, e ninguém deve enviá-los. As ferramentas modificam o que já está no cartão da própria pessoa. Use apenas jogos que você tem direito de usar.

## Riscos

Isto não é oficial e não tem garantia. Um erro pode deixar o aparelho sem ligar até o backup ser restaurado. De preferência, trabalhe em um **segundo cartão** e guarde o original.

## Contribuir

Testou em outro modelo ou descobriu algo? Veja [CONTRIBUTING.md](CONTRIBUTING.md). Sua IA pode preparar o relato, e você decide se ele é enviado.

## Licença

[MIT](LICENSE): use, modifique e compartilhe. Vale para os textos e ferramentas daqui, não para o firmware nem para os jogos do aparelho.
