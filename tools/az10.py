"""Formato AZ10 do firmware: "AZ10", tamanho original (u32), propriedade LZMA (1 byte),
dicionario (u32) e um fluxo LZMA1 puro, SEM marcador de fim.

O lzma do Python escreve o marcador de fim, por isso a compressao usa o 7-Zip.
"""
import lzma, os, shutil, struct, subprocess, tempfile
from cartao import Erro


def cab(d, p=0):
    if d[p:p + 4] != b"AZ10":
        raise Erro("bloco AZ10 nao encontrado")
    return struct.unpack_from("<I", d, p + 4)[0], d[p + 8], struct.unpack_from("<I", d, p + 9)[0]


def abrir(d, p=0):
    n, q, dic = cab(d, p)
    f = [dict(id=lzma.FILTER_LZMA1, dict_size=max(dic, 4096), lc=q % 9, lp=q // 9 % 5, pb=q // 45)]
    r = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=f).decompress(d[p + 13:], n)
    if len(r) != n:
        raise Erro("bloco AZ10 incompleto")
    return r


def sete_zip():
    for x in (os.environ.get("SETEZIP"), shutil.which("7z"), shutil.which("7zz"), r"C:\Program Files\7-Zip\7z.exe"):
        if x and os.path.exists(x):
            return x
    raise Erro("instale o 7-Zip ou indique o programa na variavel SETEZIP")


def fechar(dados, cabecalho):
    """Comprime com os mesmos parametros do bloco original e confere a volta."""
    n, q, dic = cab(cabecalho)
    if n != len(dados):
        raise Erro("o conteudo precisa manter o tamanho original")
    with tempfile.TemporaryDirectory() as t:
        a, b = os.path.join(t, "r.bin"), os.path.join(t, "r.7z")
        open(a, "wb").write(dados)
        subprocess.run([sete_zip(), "a", "-t7z", f"-m0=lzma:d={dic}b:lc={q % 9}:lp={q // 9 % 5}:pb={q // 45}:fb=273:a=1:mc=10000",
                        "-mhc=off", "-mf=off", "-mmt=1", b, a], check=True, stdout=subprocess.DEVNULL)
        z = open(b, "rb").read()
    r = cabecalho[:13] + z[32:32 + struct.unpack_from("<Q", z, 12)[0]]
    if abrir(r) != dados:
        raise Erro("a compressao nao voltou igual")
    return r
