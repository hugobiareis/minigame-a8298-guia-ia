# O cartão por dentro

Valores do A-8298 / X12. Em outros modelos, use `sistema.py identificar`.

| Setor (512 bytes) | Conteúdo |
|---|---|
| 0 | tabela de partições; aponta para um início que não corresponde ao volume real |
| 16 | `eGON.BT0` e, em seguida, `eGON.BT1`: programas de inicialização |
| 40960 | tabela `softw311` |
| 40962 | volume do **sistema**: FAT16, blocos de 2048 bytes, `d:` no aparelho |
| 131074 | volume dos **jogos**: FAT32, blocos de 4096 bytes, `e:` no aparelho |

- Por causa da tabela de partições, o Windows não consegue abrir o cartão pelo leitor e oferece formatar. Recuse.
- Pelo cabo USB do próprio aparelho, o Windows mostra só o volume dos jogos. O sistema só aparece no leitor.
- O cartão testado tem 8.053.063.680 bytes, mesmo anunciado como 16 GB. Confira a capacidade real.
- Há 2775 blocos ocupados sem dono em cartões de fábrica. Não atrapalham.

## Arquivos do sistema

| Caminho | Função |
|---|---|
| `apps/home.axf` | menu principal |
| `apps/explorer.axf` | lista de jogos |
| `apps/theme.bin` | ícones e figuras do menu |
| `apps/home0.bmp`, `home1.bmp`, `home2.bmp` | fundos do menu |
| `apps/game_*.axf` | um emulador por console |
| `system/logo/logo.mp4` | animação de abertura |
| `regdef/` | ajustes salvos pelo aparelho; mudam com o uso |

O aparelho também regrava o arquivo `SECRET.BIN` ao ligar. Não apague o `secret.bin` do volume dos jogos.

## Volume dos jogos

- `GAME/<console>`: CLASSIC, FC (NES), SFC (SNES), MD (Mega Drive), GB, GBC, GBA e MAME (fliperama, uma pasta por jogo).
- O emulador é escolhido **pela extensão**, não pela pasta. Há jogos de NES dentro de GB e GBC.
- A lista aparece na ordem em que os nomes estão gravados na pasta.
- `GAME_MEMORY/*.KG`: os últimos jogos abertos. Não são saves; cada arquivo guarda um caminho.
- `.sav` é o save do jogo; `.stat` é o ponto salvo pelo menu. Os dois levam o nome do jogo: `Jogo.sav`, `Jogo.sfc0.stat`.
- MOVIE, MUSIC, EBOOK e PHOTO são recriadas vazias pelo menu se forem apagadas.
