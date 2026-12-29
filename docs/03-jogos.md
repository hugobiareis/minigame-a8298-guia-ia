# Jogos: nomes, ordem, busca, incluir e remover

```
python tools/jogos.py listar ALVO lista.csv
python tools/jogos.py organizar ALVO jogos.plano --nomes lista.csv --busca
```

## Descobrir o nome certo

`listar` traz o SHA-1 e o título gravado dentro do arquivo, quando existe. NES não tem título interno. Use nesta ordem:

1. **SHA-1 em listas públicas de nomes** (No-Intro, por exemplo). Em NES e em SNES com cabeçalho de 512 bytes, as listas costumam calcular sem o cabeçalho: teste as duas formas. Baixe só as listas, nunca os jogos, e peça autorização.
2. **Título interno.**
3. **Nome atual do arquivo**, sem números e espaços no começo.
4. **Pergunte à pessoa** ou marque como dúvida. Não invente.

Preencha `nome_novo` sem a extensão. Cuidados:

- Espaços e caracteres invisíveis no começo estragam a ordem alfabética.
- Prefira letras sem acento e nomes de até 60 caracteres.
- Para versões do mesmo jogo, use `(v2)`, `(J)`, `(E)`. Não apague repetidos sem mostrar a lista e receber o "sim".
- Mostre uma amostra dos nomes à pessoa antes de gravar.
- `organizar` leva os saves e os recentes junto com o jogo.
- Jogos de fliperama não são renomeados: o emulador depende do nome do arquivo.

## Busca de A a Z

`--busca` cria `GAME/BUSCA/<letra>` com nomes como `Super Mario World [SNES]`. Os nomes apontam para os mesmos blocos do jogo, então quase não ocupam espaço. Para abrir essa pasta pelo menu, aplique também a mudança `busca` de [05-programas.md](05-programas.md) e, se quiser, troque o ícone do botão.

Isto não é um teclado de digitação: a pessoa escolhe a letra. Um save feito pela busca fica separado do save feito pela pasta do console.

## Acrescentar

Crie um CSV separado por ponto e vírgula, com as colunas `arquivo;pasta;nome`, e use `--adicionar`. Limite de 300 MB por plano.

- Use apenas jogos que a pessoa já tem e pode usar.
- O cabeçalho de 512 bytes de arquivos `.smc` é retirado.
- Não copie saves de emuladores do PC (`.srm`, `.zst`): o formato é outro.
- Jogos que pedem mouse ou pistola não têm como ser usados.
- Funcionar em um emulador no PC não garante que funcione no aparelho. Teste poucos antes de incluir muitos.
- Deixe espaço livre para saves; 100 MB é uma folga confortável.

## Remover

Coloque um caminho por linha em um arquivo e use `--remover`. O jogo sai de todas as pastas em que aparece. Mostre a lista e receba o "sim".
