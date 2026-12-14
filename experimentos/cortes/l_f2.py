import sys; sys.path.insert(0, "/tmp/tts-lab")
import numpy as np, librosa
from exp import sintetiza, SR
def trilha_f2(x):
    y = librosa.resample(x, orig_sr=SR, target_sr=10000); sr = 10000; n = 250; h = 50
    e = np.array([np.sqrt((y[i:i+n]**2).mean()) for i in range(0, len(y)-n, h)])
    F2 = []
    for k, i in enumerate(range(0, len(y)-n, h)):
        if e[k] < e.max() * 0.1: F2.append(np.nan); continue
        s = y[i:i+n] * np.hamming(n); s = np.append(s[0], s[1:] - 0.7 * s[:-1])
        a = librosa.lpc(s, order=12); r = [z for z in np.roots(a) if np.imag(z) > 0 and abs(z) > 0.85]
        fs = sorted(np.angle(r) * sr / (2*np.pi)); fs = [v for v in fs if v > 250]
        F2.append(fs[1] if len(fs) > 1 else np.nan)
    return np.array(F2), e
def vale_f2(ps):
    """F2 mínimo na região central do trecho vozeado (onde está a consoante)."""
    out = []
    for v, k in (("pm_santa", 1.3), ("pm_santa", 1.0), ("pm_alex", 1.0)):
        F2, e = trilha_f2(sintetiza(ps, v, 0.9, k))
        idx = np.where(~np.isnan(F2))[0]; a, b = idx[0], idx[-1]
        meio = F2[a + (b-a)//4: b - (b-a)//4]
        out.append((np.nanmin(meio), np.nanmedian(F2[idx])))
    return np.array(out).mean(0)
if __name__ == "__main__":
    for nome, ps in [("ala", "ˈalæ."), ("ana", "ˈanæ."), ("ada", "ˈadæ."), ("ele", "ˈeli."), ("ene", "ˈeni."),
                     ("bela", "bˈɛlæ."), ("bena", "bˈɛnæ."), ("aula", "ˈWlæ."), ("auna", "ˈWnæ."), ("filho lj", "fˈiljʊ."), ("filho ʎ", "fˈiʎʊ.")]:
        mn, md = vale_f2(ps); print(f"{nome:10s} F2 no vale {mn:5.0f} Hz   (mediana da palavra {md:5.0f})")
