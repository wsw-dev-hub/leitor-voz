import sys; sys.path.insert(0, "/home/claude/cortes")
from estilo import sintetiza, ESTILOS, exp
import numpy as np, librosa
from scipy.signal import freqz, find_peaks
CARR = [("ˈeli dʒˈisi ", " aɡˈɔɾæ."), ("ʊ ˈomeɪŋ ˈɛɾæ ", " i kˈalmʊ."), ("ˈɛlæ fˈikʊ ", " dʒˈɛpʊjs.")]
def f1(y, sr=24000):
    y = librosa.resample(y, orig_sr=sr, target_sr=8000); n = 200; F = []
    for i in range(0, max(1, len(y) - n + 1), 40):
        s = y[i:i + n]
        if len(s) < n or np.sqrt((s ** 2).mean()) < 1e-4: continue
        s = s * np.hamming(n); s = np.append(s[0], s[1:] - 0.5 * s[:-1]); a = librosa.lpc(s, order=10)
        w, h = freqz(1, a, worN=512, fs=8000); m = 20 * np.log10(np.abs(h) + 1e-9)
        pk, _ = find_peaks(m); pk = [p for p in pk if 250 <= w[p] <= 950]
        if pk: F.append(w[max(pk, key=lambda p: m[p])])
    return np.median(F) if F else np.nan
def medir(ps, fat=None, ms=50):
    """F1 nos primeiros 'ms' ms da vogal tônica (token depois de ˈ), média de carregadores × estilos"""
    a = ps.index("ˈ") + 1; out = {}
    for nome, est in ESTILOS.items():
        v = []
        for pre, pos in CARR:
            npre = len([c for c in pre if c in exp.VOCAB])
            w, s = sintetiza(pre + ps + pos, fat={npre + a + i: x for i, x in (fat or {}).items()}, **est)
            i0 = s[npre + a][1]; v.append(f1(w[i0:i0 + int(ms * 24)]))
        out[nome] = float(np.nanmean(v))
    return out
