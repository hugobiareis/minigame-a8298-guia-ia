# Backup, planos e gravação

As ferramentas que mudam algo nunca gravam no cartão. Elas criam um arquivo `.plano` com os setores que mudam, em duas versões: antes e depois.

`gravar.py` então:

1. recusa discos do computador, discos grandes e cartões diferentes do que gerou o plano;
2. confere se o cartão ainda está igual ao "antes";
3. exige o backup completo e o código mostrado no ensaio;
4. trava o volume no Windows, grava, relê tudo e desfaz sozinho se algo não bater.

- Aplique um plano antes de criar o próximo: um plano feito sobre o estado antigo será recusado.
- Guarde os planos. Com `--desfazer`, eles voltam na ordem inversa.
- Se faltar energia no meio, rode o mesmo plano com `--desfazer`. Se não resolver, restaure o backup.
- Depois que um jogo novo ou um save ocupa um espaço liberado, um desfazer antigo pode ser recusado. Nesse caso, faça um plano novo.
- O arquivo de plano contém partes do cartão. Não o publique.
- Para treinar, use uma cópia da imagem como alvo no lugar de `\\.\PhysicalDriveN`.
