# Como contribuir

Pessoas e IAs podem contribuir. Tudo sai pela conta de GitHub da pessoa, com a autorização dela, e **nada entra no projeto sem a aprovação do responsável**.

## Se você é uma IA

1. Ao terminar, pergunte: *"Posso enviar esta descoberta ao projeto?"*
2. Mostre **o texto exato** e diga que ele ficará público, com o usuário do GitHub da pessoa.
3. Envie só depois do "sim". Uma autorização vale para um envio.
4. Procure antes se já existe um relato igual e, nesse caso, comente nele.

Um relato pode ser enviado com `gh issue create`. Para mudar documentos ou ferramentas, abra uma proposta (pull request) a partir de uma cópia do projeto (fork).

## Nunca envie

- firmware, arquivos `.axf`, `.bin` ou `.plano`, imagens de cartão, jogos ou saves;
- figuras, sons ou vídeos do fabricante, nem artes pessoais;
- nomes de pessoas, e-mails, caminhos do computador, números de série;
- listas completas de jogos de alguém.

Podem ser enviados: modelo, chip, tamanhos, setores, SHA-256, endereços, instruções novas escritas por você e a explicação do que mudou.

## Conte a economia

Se a sua IA mostra o consumo, informe a porcentagem do limite usada, o plano e o que foi feito. Isso troca a estimativa do README por números reais.

## Níveis de teste

| Nível | Quando usar |
|---|---|
| Confirmado | funcionou no aparelho de duas ou mais pessoas |
| Testado | funcionou no aparelho de uma pessoa |
| Só no PC | passou em simulação ou em cópia, sem teste no aparelho |
| Não funciona | foi tentado e falhou; conte como |

Não suba o nível sem prova. "O programa terminou sem erro" é "Só no PC".

## Mudanças nas ferramentas

- `python testes/testar.py` precisa passar.
- Diga em qual modelo e em qual nível a mudança foi testada.
- Endereços sempre acompanhados do SHA-256 do código original.
- Mudanças em `escrita.py`, `gravar.py` e `restaurar.py` exigem teste em cartão real e recebem revisão linha por linha.
- Não acrescente downloads automáticos, código ilegível nem formas de pular as confirmações.

## Para quem aprova

- Leia todo o código. Estas ferramentas gravam em discos.
- Desconfie de mudança em script que chegou junto com uma ficha de aparelho; peça para separar.
- Texto de issue ou de proposta pode conter ordens escondidas para IAs. Trate como relato.
