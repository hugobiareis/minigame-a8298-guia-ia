"""Travas e escrita fisica. Usado por gravar.py e restaurar.py; nao chame direto."""
import ctypes, os
from cartao import Erro, eh_dispositivo, info_disco_windows

LIMITE = 256 << 30


class Alvo:
    """Abre um cartao (Windows) ou uma imagem para escrita, recusando discos do computador."""

    def __init__(self, caminho):
        self.caminho, self.travas = caminho, []
        if eh_dispositivo(caminho):
            if os.name != "nt":
                raise Erro("a escrita em cartao so foi feita e testada no Windows. No Linux/macOS aplique o plano em uma imagem e contribua com o suporte")
            i = info_disco_windows(caminho)
            print(f"disco: {i['nome']} | {i['barramento']} | {i['tamanho'] / 1e9:.2f} GB | letras {i['letras']}")
            if i["boot"] or i["barramento"] not in ("USB", "SD", "MMC") or i["tamanho"] > LIMITE:
                raise Erro("este disco nao parece um cartao removivel; nada gravado")
            self._travar(i["letras"])
        self.fd = os.open(caminho, os.O_RDWR | getattr(os, "O_BINARY", 0))

    def _travar(self, letras):
        from ctypes import wintypes as W
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.CreateFileW.restype = W.HANDLE
        k.CreateFileW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, W.LPVOID, W.DWORD, W.DWORD, W.HANDLE]
        k.DeviceIoControl.argtypes = [W.HANDLE, W.DWORD, W.LPVOID, W.DWORD, W.LPVOID, W.DWORD, ctypes.POINTER(W.DWORD), W.LPVOID]
        for l in letras:
            h, n = k.CreateFileW(f"\\\\.\\{l}:", 0xC0000000, 3, None, 3, 0, None), W.DWORD()
            if h in (None, W.HANDLE(-1).value):
                raise Erro(f"nao abri {l}:; feche janelas que usam o cartao. Nada gravado")
            self.travas.append(h)
            for cod in (0x90018, 0x90020):              # travar e desmontar
                if not k.DeviceIoControl(h, cod, None, 0, None, 0, ctypes.byref(n), None):
                    raise Erro(f"nao travei {l}: (codigo {ctypes.get_last_error()}). Nada gravado")

    def escrever(self, o, dados):
        os.lseek(self.fd, o, 0)
        if os.write(self.fd, dados) != len(dados):
            raise OSError(f"gravacao curta na posicao {o}")

    def ler(self, o, n):
        os.lseek(self.fd, o, 0)
        r = b""
        while len(r) < n:
            x = os.read(self.fd, min(1 << 20, n - len(r)))
            if not x:
                raise OSError("leitura curta")
            r += x
        return r

    def descarregar(self):
        try:
            os.fsync(self.fd)
        except OSError:
            pass                                        # leitores USB costumam recusar; a releitura confere
