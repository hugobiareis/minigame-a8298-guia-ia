"""Mudancas prontas nos programas do A-8298 / X12. Precisa dos arquivos ORIGINAIS da propria pessoa.

  programas.py SISTEMA_ORIGINAL SAIDA mudanca...

  so-jogos            esconde filmes, musica, e-book e ferramentas; ficam os jogos e os ajustes
  busca               o botao "Outros" abre e:\\GAME\\BUSCA (crie a pasta com jogos.py organizar --busca)
  volta-lista         do primeiro jogo, "para cima" vai ao ultimo; do ultimo, "para baixo" vai ao primeiro
  controle-snes       jogos de SNES que abriam mas ignoravam o controle
  transparencia-snes  camadas que sumiam (ex.: o chao em Donkey Kong Country 3)

SISTEMA_ORIGINAL e a pasta criada por "sistema.py extrair" a partir do BACKUP de fabrica.
Peca de uma vez tudo o que quer no mesmo programa: cada execucao parte do original.
"""
import hashlib, os, struct, sys
import az10
from cartao import Erro

SHA = {"home": "99ddad9f3eede79ae77f904eefc64468f877b3beb755699cceb60e3e3766ca31",
       "explorer": "db11e8db533d089b987ca3c629efbc15fbfd745c0f5da59b45f75c2ddc026615",
       "game_sfc": "745463cfb1b61c9ec045a0139003f89d16e71894c60bafc5cf7847220e5d94fe"}
VOLTA = """
47f0 382394e5
47fc 000051e38406941501604210060050110400a0e10200009a0110a0e38afeffeb120000ea
4828 382394e5
4834 000051e38406941501604210060050110400a0e10200009a0010a0e37cfeffeb040000ea
4744 382394e5843694e5032082e0481394e5041391e57c0694e5001081e0020051e13c13949501005291
4770 0110a0e3f0e08fe21dffff2afdfeffea
4784 382394e5843694e5032082e0481394e5041391e57c0694e5001081e0020051e13c13949501005291
47b0 0010a0e3b0e08fe2d8feff2aedfeffea
b944 0a0000ea
bb8c 3c5094e5010040e25c0084e50510a0e1b20400eb950000e0540084e5441094e5ae0400eb9c1194e5910000e0500084e5580094e5050050e10110a0c30410a0d3300000ea
"""
# mudanca -> (programa, [(endereco, bytes novos)], [(inicio, fim) zerados])
MUD = {
    "so-jogos": ("home", [(0x2E24, "0460a0e3")] + [(x, "0400a0e3") for x in (0x33F8, 0x3534, 0x3544, 0x36B8, 0x36C8, 0x36D8)]
                 + [(x, "040050e3") for x in (0x3A4C, 0x3AF8, 0x3BC8)], []),
    "busca": ("explorer", [(0x4E04, "791f8fe2"), (0x4FF0, b"e:\\GAME\\BUSCA\0".hex())], []),
    "volta-lista": ("explorer", [(int(l.split()[0], 16), l.split()[1]) for l in VOLTA.split("\n") if l], [(0xB948, 0xB974), (0xBBD0, 0xBC50)]),
    "controle-snes": ("game_sfc", [(0x60660, "0201a0e3"), (0x60684, "20008013"), (0x606F8, "20008013")], []),
    "transparencia-snes": ("game_sfc", [(0xC6D4, "2c5180e5")], []),
}
TEXTOS_DEPURACAO = (0x45BC, 0x45E0, 0x4604)      # mensagens internas zeradas para o explorer caber


def mudar(sistema, saida, nomes):
    por = {}
    for n in nomes:
        if n not in MUD: raise Erro(f"mudanca desconhecida: {n}")
        por.setdefault(MUD[n][0], []).append(n)
    os.makedirs(saida, exist_ok=True)
    for prog, lista in por.items():
        b = bytearray(open(os.path.join(sistema, "apps", prog + ".axf"), "rb").read())
        sec = [struct.unpack_from("<10I", b, struct.unpack_from("<I", b, 32)[0] + i * 40) for i in range(3)]
        o1, o2 = sec[1][4], sec[2][4]
        c = bytearray(az10.abrir(b, o1))
        if hashlib.sha256(c).hexdigest() != SHA[prog]:
            raise Erro(f"{prog}.axf nao e a versao conhecida (ou ja foi modificado). NAO use estes enderecos: veja docs/06-modelo-novo.md")
        for n in lista:
            for o, h in MUD[n][1]: x = bytes.fromhex(h); c[o:o + len(x)] = x
            for i, f in MUD[n][2]: c[i:f] = bytes(f - i)
            if n == "volta-lista":
                for o in TEXTOS_DEPURACAO: f = c.index(0, o); c[o:f] = bytes(f - o)
        r = az10.fechar(bytes(c), bytes(b[o1:o1 + 13]))
        if len(r) > o2 - o1: raise Erro(f"{prog}: comprimido ficou com {len(r)} bytes e so cabem {o2 - o1}")
        b[o1:o2] = r.ljust(o2 - o1, b"\0")
        open(os.path.join(saida, prog + ".axf"), "wb").write(b)
        print(f"{prog}.axf pronto: {', '.join(lista)} | {len(r)} de {o2 - o1} bytes")


if __name__ == "__main__":
    if len(sys.argv) < 4: raise SystemExit(__doc__)
    mudar(sys.argv[1], sys.argv[2], sys.argv[3:])
