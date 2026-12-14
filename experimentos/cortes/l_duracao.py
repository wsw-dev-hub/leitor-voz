import sys; sys.path.insert(0, "/tmp/tts-lab")
import numpy as np
from exp import sintetiza, SR
n = 480; h = 120; f = np.fft.rfftfreq(n, 1/SR); w = np.hanning(n)
def perfil(x):
    P = np.array([np.abs(np.fft.rfft(x[i:i+n] * w))**2 for i in range(0, len(x)-n, h)])
    E = P.sum(1); b = lambda a, z: P[:, (f >= a) & (f < z)].sum(1)
    r = 10 * np.log10(b(2000, 4000) / (b(200, 1000) + 1e-12) + 1e-12)
    vivo = E > E.max() * 10**(-30/10)
    return r, vivo
def lateral_ms(x, lim):
    r, vivo = perfil(x); on = vivo & (r < lim)
    best = cur = 0
    for v in on:
        cur = cur + 1 if v else 0; best = max(best, cur)
    return best * h / SR * 1000
# calibração: razão 2–4k/200–1k nas vogais e no l
if __name__ == "__main__":
    for nome, ps in [("aaa", "ˈaaa."), ("ala", "ˈalæ."), ("ana (n)", "ˈanæ."), ("ada (d)", "ˈadæ.")]:
        x = sintetiza(ps, "pm_santa", 0.9, 1.3); r, vivo = perfil(x)
        print(nome, np.round(np.percentile(r[vivo], [10, 50, 90]), 1))
