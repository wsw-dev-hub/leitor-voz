import sys; sys.path.insert(0, "/tmp/tts-lab"); sys.path.insert(0, "/home/claude/referencia")
import numpy as np
from scipy.signal import lfilter
from exp import sintetiza, SR
from proto import pico, prateleira
def frics(x, sr=SR):
    """Trechos de fricção: energia acima de 3 kHz domina."""
    n = 512; h = 128; F = np.abs(np.array([np.fft.rfft(x[i:i+n] * np.hanning(n)) for i in range(0, len(x)-n, h)]))**2
    f = np.fft.rfftfreq(n, 1/sr); alto = F[:, f > 3000].sum(1); baixo = F[:, (f > 80) & (f < 1500)].sum(1)
    tot = F.sum(1); ativo = (alto > 2 * baixo) & (tot > tot.max() * 1e-3)
    segs = []; i = 0
    while i < len(ativo):
        if ativo[i]:
            k = i
            while k < len(ativo) and ativo[k]: k += 1
            if k - i >= 3: segs.append(F[i:k].mean(0))
            i = k
        else: i += 1
    return f, segs
def descr(f, S):
    sel = f > 1000; c = (f[sel] * S[sel]).sum() / S[sel].sum(); pk = f[sel][np.argmax(S[sel])]
    return c, pk
def timbre(x, n=0.6):
    b, a = prateleira(2000, -9 * n, SR); x = lfilter(b, a, x); b, a = pico(260, 4 * n, 0.8, SR); return lfilter(b, a, x)
CASOS = [("processo  (s)", "prˌosˈɛsʊ."), ("processo com ch (ʃ)", "prˌoʃˈɛʃʊ."), ("sapo (s inicial)", "sˈapʊ."), ("chato (ʃ)", "ʃˈatʊ."), ("passa", "pˈasæ."), ("cesta", "sˈestæ."), ("acho (ʃ)", "ˈaʃʊ.")]
print(f'{"":22s}{"voz crua: centro/pico Hz":>28s}{"com timbre encorpado 0,6":>28s}')
for nome, ps in CASOS:
    out = []
    for proc in (lambda x: x, timbre):
        r = []
        for v, k in (("pm_santa", 1.3), ("pm_santa", 1.0), ("pm_alex", 1.0)):
            f, segs = frics(proc(sintetiza(ps, v, 0.9, k)))
            r += [descr(f, s) for s in segs]
        r = np.array(r); out.append(f"{np.median(r[:,0]):10.0f} / {np.median(r[:,1]):6.0f}")
    print(f"{nome:22s}{out[0]:>28s}{out[1]:>28s}")
