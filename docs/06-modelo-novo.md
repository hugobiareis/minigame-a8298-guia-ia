# Modelo ainda não testado

Vale tentar: em muitos aparelhos baratos o sistema fica no cartão, e um backup restaurado conserta. Mas isso precisa ser **provado**, não suposto.

## Antes de mudar qualquer coisa

1. **Avise a pessoa:** o modelo não foi testado e o aparelho pode não ligar até o backup ser restaurado. Continue só com o "sim".
2. **Anote o modelo:** nome no anúncio, na etiqueta e no manual (podem ser diferentes), tamanho da tela e o que `sistema.py identificar` mostrou. Sem abrir o aparelho, trate o chip como "provável".
3. **O sistema está no cartão?** Desligue o aparelho, tire o cartão e ligue.
   - Não liga ou fica sem imagem: bom sinal, mas ainda não é prova.
   - Abre um menu normal: há sistema na memória interna. Mude só jogos e imagens do cartão, nunca programas.
4. **Faça o backup** e guarde outra cópia fora do computador.
5. **Prove o caminho de volta:** restaure o backup em um **segundo cartão** e ligue o aparelho com ele. Se funcionar, guarde o cartão original e trabalhe no segundo.
   - Sem segundo cartão, explique que o único original será modificado e que o caminho de volta não foi provado. A pessoa decide.

## Durante

- **Nunca copie endereços** de outro modelo ou de outra versão. Se o SHA-256 não bater, as mudanças de `programas.py` não servem.
- Comece pelo mais seguro, um passo por vez, testando no aparelho a cada passo:
  1. renomear ou acrescentar um jogo;
  2. trocar o fundo;
  3. trocar um ícone;
  4. trocar a abertura;
  5. só então mudar programas.
- Se as pastas não forem `GAME/FC`, `GAME/SFC` e assim por diante, `jogos.py` não serve sem adaptação.
- Se não houver volumes FAT ou marcas `eGON`, o aparelho pode ser de outra família. Leia e documente; não grave.
- **Nunca grave na memória interna.** Consultar o aparelho em modo FEL também fica fora deste guia.

## Depois

Preencha uma ficha a partir de [dispositivos/MODELO.md](../dispositivos/MODELO.md), inclusive com o que **não** funcionou, e ofereça enviá-la. Isso evita que outra pessoa repita o mesmo erro.
