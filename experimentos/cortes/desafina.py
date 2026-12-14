import sys, json; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, tamanho, tipos
SR = 24000
P = ("am_michael", 0.4, 1.15, 0.99)
d = json.load(open("/home/claude/desafina/fonemas.json"))
def trilha(y):
    p = parselmouth.Sound(y.astype(np.float64), SR).to_pitch_ac(time_step=0.005, pitch_floor=50, pitch_ceiling=400)
    return p.xs(), p.selected_array["frequency"]
def instab(f):
    # saltos de tom entre quadros vizinhos com voz (5 ms): > 1 semitom e > 3 semitons (oitava/estalo)
    a = [(x, y) for x, y in zip(f[:-1], f[1:]) if x > 0 and y > 0]
    j = [abs(12*np.log2(y/x)) for x, y in a]
    # tremor: desvio do tom em relação à curva suavizada (25 ms)
    v = np.array([x for x in f if x > 0]); st = 12*np.log2(v/100)
    from scipy.ndimage import uniform_filter1d
    tr = np.std(st - uniform_filter1d(st, 9)) if len(st) > 10 else np.nan
    return sum(1 for x in j if x > 1), sum(1 for x in j if x > 3), tr
x, _ = sf.read("/home/claude/desafina/app.wav"); seg = tipos.segmentos(x)
print(f"{'':62s} {'modelo puro':>24s} | {'app':>24s}")
for (a, b), it in zip(seg, d):
    y = x[a:b]; _, fa = trilha(y)
    w, sp, n = tamanho.sint(it["ps"], None, *P); g = tipos.segmentos(w, gap=0.3); _, fm = trilha(w[g[0][0]:g[-1][1]])
    m = instab(fm); ap = instab(fa)
    print(f"{it['f'][:60]:60s} n{n:3d} saltos>1st {m[0]:3d} >3st {m[1]:2d} tremor {m[2]:.2f} | saltos>1st {ap[0]:3d} >3st {ap[1]:2d} tremor {ap[2]:.2f}")
