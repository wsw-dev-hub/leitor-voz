import sys; sys.path.insert(0, "/tmp/tts-lab")
import numpy as np, librosa
from exp import sintetiza, SR, VOCAB
def f1f2(y, sr):
    y = librosa.resample(y, orig_sr=sr, target_sr=10000); y = y * np.hanning(len(y))
    a = librosa.lpc(np.append(y[0], y[1:] - 0.63 * y[:-1]), order=12)
    r = [z for z in np.roots(a) if np.imag(z) > 0]
    f = sorted(np.angle(r) * 10000 / (2 * np.pi)); f = [v for v in f if v > 200]
    return f[0], f[1]
def tonica(x, frac=(0.25, 0.6)):
    """F1/F2 da vogal mais forte (a tônica), no miolo dela."""
    j = SR // 100; e = np.array([np.sqrt((x[i:i+j]**2).mean()) for i in range(0, len(x)-j, j)])
    k = int(np.argmax(e)); lim = e[k] * 0.5
    a = k; b = k
    while a > 0 and e[a-1] > lim: a -= 1
    while b < len(e)-1 and e[b+1] > lim: b += 1
    ini = (a + int((b-a) * frac[0])) * j; fim = (a + int((b-a) * frac[1]) + 1) * j
    vals = [f1f2(x[s:s+int(0.03*SR)], SR) for s in range(ini, max(ini+1, fim - int(0.03*SR)), int(0.01*SR))]
    return np.median([v[0] for v in vals]), np.median([v[1] for v in vals]), (b - a) * 10
CASOS = [("selo (ê)", "sˈelʊ"), ("gelo (ê)", "ʒˈelʊ"), ("belo (é)", "bˈɛlʊ"), ("cela (é)", "sˈɛlæ"),
         ("zelo atual", "zˈɛlʊ"), ("zelo corrigido", "zˈelʊ")]
print(f'{"":16s} {"F1 Hz":>6s} {"F2 Hz":>6s} {"tônica ms":>9s}')
for nome, ps in CASOS:
    r = np.array([tonica(sintetiza(f"ˈeʊ vˈi {ps} ˌaki.", "pm_santa", 0.9, 1.3)[int(0.35*SR):]) for _ in range(1)])[0]
    print(f"{nome:16s} {r[0]:6.0f} {r[1]:6.0f} {r[2]:9.0f}")
