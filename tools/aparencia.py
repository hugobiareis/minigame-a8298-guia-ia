"""Fundo do menu, icones e animacao de abertura. Precisa do Pillow e do 7-Zip; a abertura, do ffmpeg.

  aparencia.py fundo SISTEMA SAIDA imagem.png          faz home0/1/2.bmp (ideal: 856x480)
  aparencia.py icones-extrair SISTEMA PASTA [TEXTO]    PNGs do tema (TEXTO filtra; ex.: HOME_)
  aparencia.py icones-trocar SISTEMA SAIDA PASTA       faz theme.bin com os PNGs editados
  aparencia.py abertura SISTEMA SAIDA video            faz logo.mp4 (usa os primeiros 2,2 s; 852x480)

SISTEMA e a pasta de "sistema.py extrair". Os PNGs extraidos sao do fabricante: nao envie ao projeto.
"""
import os, shutil, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import az10
from cartao import Erro

TEMA, ITENS, LINHA = 0x740, 889, 64


def bmp(raw):
    if raw[:2] != b"BM" or struct.unpack_from("<H", raw, 28)[0] != 32: raise Erro("imagem do firmware em formato inesperado")
    w, h = struct.unpack_from("<ii", raw, 18)
    return w, h, struct.unpack_from("<I", raw, 10)[0]


def por_imagem(raw, im):
    """Troca os pontos mantendo o cabecalho original."""
    from PIL import Image
    w, h, p = bmp(raw)
    if im.size != (w, abs(h)): im = im.resize((w, abs(h)), Image.LANCZOS)
    if h > 0: im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    x = im.convert("RGBA").tobytes("raw", "BGRA")
    return raw[:p] + x + raw[p + len(x):]


def fundo(sis, sai, arq):
    from PIL import Image, ImageOps
    im = ImageOps.fit(Image.open(arq).convert("RGB"), (856, 480), Image.LANCZOS).transpose(Image.Transpose.ROTATE_90)  # a tela e montada deitada
    for n in ("home0.bmp", "home1.bmp", "home2.bmp"):
        o = open(os.path.join(sis, "apps", n), "rb").read(); r = az10.fechar(por_imagem(az10.abrir(o), im), o[:13])
        if len(r) > len(o): raise Erro(f"a imagem comprimida ficou com {len(r)} bytes e so cabem {len(o)}. Use menos detalhes, ruido ou textura")
        open(os.path.join(sai, n), "wb").write(r.ljust(len(o), b"\0")); print(n, "pronto:", len(r), "de", len(o))


def itens(d):
    r = []
    for i in range(ITENS):
        e = TEMA + i * LINHA; o, n = struct.unpack_from("<2I", d, e + 56)
        if o + 13 > len(d) or (n and d[o:o + 4] != b"AZ10"): continue
        r.append((e, d[e + 4:e + 36].split(b"\0")[0].decode("latin1"), o, n))
    if len(r) < ITENS // 2: raise Erro("theme.bin com formato diferente do conhecido")
    return r


def icones_extrair(sis, pasta, filtro=""):
    from PIL import Image
    d = open(os.path.join(sis, "apps", "theme.bin"), "rb").read(); os.makedirs(pasta, exist_ok=True); k = 0
    for e, nome, o, n in itens(d):
        if filtro not in nome or not n: continue
        try: raw = az10.abrir(d, o); w, h, p = bmp(raw)
        except SystemExit: continue
        Image.frombuffer("RGBA", (w, abs(h)), raw[p:p + w * abs(h) * 4], "raw", "BGRA", w * 4, -1 if h > 0 else 1).save(os.path.join(pasta, nome + ".png")); k += 1
    print(k, "imagens em", pasta)


def icones_trocar(sis, sai, pasta):
    from PIL import Image
    d = bytearray(open(os.path.join(sis, "apps", "theme.bin"), "rb").read()); T = itens(d); ini = sorted({t[2] for t in T})
    alvo = [t for t in T if t[3] and os.path.isfile(os.path.join(pasta, t[1] + ".png"))]
    fora = {f[:-4] for f in os.listdir(pasta) if f.endswith(".png")} - {t[1] for t in alvo}
    if fora: raise Erro(f"PNGs sem item correspondente: {sorted(fora)[:5]}")
    def um(t):
        raw = az10.abrir(d, t[2]); novo = por_imagem(raw, Image.open(os.path.join(pasta, t[1] + ".png")).convert("RGBA"))
        return None if novo == raw else az10.fechar(novo, bytes(d[t[2]:t[2] + 13]))
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(um, alvo))
    k = 0
    for t, r in zip(alvo, R):
        if r is None: continue
        cabe = min([x for x in ini if x > t[2]] + [len(d)]) - t[2]
        if len(r) > cabe: raise Erro(f"{t[1]}: {len(r)} bytes, so cabem {cabe}; simplifique a imagem")
        d[t[2]:t[2] + cabe] = r.ljust(cabe, b"\0"); struct.pack_into("<I", d, t[0] + 60, len(r)); k += 1
    open(os.path.join(sai, "theme.bin"), "wb").write(d); print(k, "icones trocados de", len(alvo), "PNGs")


def abertura(sis, sai, video):
    ff = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if not ff: raise Erro("instale o ffmpeg ou indique o programa na variavel FFMPEG")
    lim = os.path.getsize(os.path.join(sis, "system", "logo", "logo.mp4")); tmp = os.path.join(sai, "abertura_tmp.mp4"); dest = os.path.join(sai, "logo.mp4")
    for taxa in (2100, 1700, 1300, 900):
        r = subprocess.run([ff, "-hide_banner", "-y", "-i", video, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-filter_complex",
                            "[0:v]scale=852:480:force_original_aspect_ratio=decrease,pad=852:480:-1:-1,setsar=1,fps=25[v]",
                            "-map", "0:a:0" if tem_som(ff, video) else "1:a", "-map", "[v]", "-c:v", "libx264", "-profile:v", "high", "-level", "3.0", "-preset", "veryslow",
                            "-pix_fmt", "yuv420p", "-b:v", f"{taxa}k", "-maxrate", "4000k", "-bufsize", "2500k", "-g", "50", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k",
                            "-t", "2.2", "-brand", "isom", "-movflags", "+faststart", tmp], capture_output=True, text=True, errors="replace")
        if r.returncode: raise Erro("ffmpeg falhou: " + r.stderr[-600:])
        v = open(tmp, "rb").read(); os.remove(tmp); falta = lim - len(v)
        if falta == 0 or falta >= 8:
            if falta: v += struct.pack(">I4s", falta, b"free") + bytes(falta - 8)      # bloco "free": o tocador ignora
            open(dest, "wb").write(v); print("logo.mp4 pronto:", lim - falta, "de", lim, "bytes"); return
    raise Erro("o video nao coube nem com qualidade menor")


def tem_som(ff, video):
    return "Audio:" in subprocess.run([ff, "-hide_banner", "-i", video], capture_output=True, text=True, errors="replace").stderr


if __name__ == "__main__":
    a = sys.argv[1:]; f = {"fundo": fundo, "icones-extrair": icones_extrair, "icones-trocar": icones_trocar, "abertura": abertura}.get(a[0] if a else "")
    if not f or len(a) not in ((3, 4) if a[0] == "icones-extrair" else (4,)): raise SystemExit(__doc__)
    if a[0] != "icones-extrair": os.makedirs(a[2], exist_ok=True)
    f(*a[1:])
