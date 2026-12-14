import sys; sys.path.insert(0, "/tmp/tts-lab")
import numpy as np
from exp import sintetiza, SR
j = SR // 200  # 5 ms
def regiao_l(x):
    """trecho entre a vogal tônica e a seguinte em que a energia cai: o l. Retorna (ms, centróide 300–3500 Hz)."""
    e = np.array([np.sqrt((x[i:i+j]**2).mean()) for i in range(0, len(x)-j, j)])
    k = int(np.argmax(e)); m = k
    while m < len(e) - 1 and e[m+1] > e[k] * 0.5: m += 1   # fim da vogal tônica
    a = m; b = a
    while b < len(e) - 1 and e[b+1] < e[k] * 0.5: b += 1    # vale (o l)
    n = 256; f = np.fft.rfftfreq(n, 1/SR); seg = x[a*j:(b+1)*j]; seg = np.pad(seg, (0, max(0, n + 1 - len(seg))))
    P = np.mean([np.abs(np.fft.rfft(seg[i:i+n] * np.hanning(n)))**2 for i in range(0, max(1, len(seg)-n), 64)], axis=0)
    sel = (f > 300) & (f < 3500); c = (f[sel] * P[sel]).sum() / P[sel].sum()
    return (b - a) * 5, c
CASOS = [("deles  l", "dˈelys."), ("deles  lʲ", "dˈelʲys."), ("naquele l", "nˌakˈely."), ("naquele lʲ", "nˌakˈelʲy."),
         ("ele (só l)", "ˈely."), ("ele lʲ", "ˈelʲy."), ("bela (l antes de a)", "bˈɛlæ.")]
for nome, ps in CASOS:
    r = np.array([regiao_l(sintetiza(ps, v, 0.9, k)) for v, k in (("pm_santa", 1.3), ("pm_santa", 1.0), ("pm_alex", 1.0))])
    print(f"{nome:22s} l: {r[:,0].mean():4.0f} ms   centróide {r[:,1].mean():5.0f} Hz")
