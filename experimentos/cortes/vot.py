# VOT: tempo entre a soltura (estouro) de uma oclusiva e o início da vibração da vogal.
import numpy as np
from scipy.signal import butter, sosfiltfilt
SR = 24000
_hp = butter(4, 2000, "highpass", fs=SR, output="sos")
def vot(w, a, b):
    """w: áudio; a..b: trecho que começa no fechamento da oclusiva e vai até o meio da vogal.
    Devolve (vot_ms, ruído_db): ruído = energia acima de 2 kHz entre o estouro e a voz, relativa à vogal."""
    x = w[a:b].astype(np.float64); hp = sosfiltfilt(_hp, x)
    n, h = int(0.005 * SR), int(0.001 * SR)
    fr = range(0, len(x) - n, h)
    e_hp = np.array([np.sqrt((hp[i:i + n] ** 2).mean()) for i in fr])
    voz = []
    for i in fr:
        s = x[i:i + 2 * n] if i + 2 * n <= len(x) else x[i:]
        s = s - s.mean(); r = np.correlate(s, s, "full")[len(s) - 1:]
        lo, hi = SR // 400, SR // 70
        v = (r[lo:hi].max() / r[0]) if r[0] > 0 and len(r) > hi else 0
        voz.append(v > 0.6 and np.sqrt((s ** 2).mean()) > 0.02 * np.abs(x).max())
    voz = np.array(voz)
    pico = e_hp.max(); fecho = np.argmin(e_hp[: max(1, len(e_hp) // 2)])
    est = fecho + int(np.argmax(e_hp[fecho:] > 0.3 * pico))
    vi = est + int(np.argmax(voz[est:])) if voz[est:].any() else len(voz) - 1
    vogal = e_hp[vi: vi + 30].mean() if vi < len(e_hp) else 1e-9
    ruido = 20 * np.log10((e_hp[est:vi].mean() + 1e-12) / (vogal + 1e-12)) if vi > est else -99
    return (vi - est), ruido
