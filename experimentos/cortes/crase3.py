import sys; sys.path.insert(0, "/home/claude/cortes")
from tamanho import sint
import numpy as np, parselmouth
SR = 24000
A = open("/home/claude/crase/fon-antes.txt").read().split("\n"); D = open("/home/claude/crase/fon-depois.txt").read().split("\n")
frs = [l.strip() for l in open("/home/claude/crase/frases.txt")]
def regiao(ps):
    w, sp, n = sint(ps); toks = [c for c, _, _ in sp]
    pal = []; cur = []
    for i, c in enumerate(toks):
        if c == " ": pal.append(cur); cur = []
        else: cur.append(i)
    pal.append(cur)
    k = next(j for j in range(1, len(pal)) if any(toks[i] == "a" for i in pal[j][:2]) and toks[pal[j][-1]] in "aːz" and len(pal[j]) <= 4 or (toks[pal[j][0]] in "ˌa" and "k" in [toks[i] for i in pal[j]] and len(pal[j]) > 4))
    ant = pal[k-1]; ult = [i for i in ant if toks[i] not in "ˈˌaeiouæyʊɪɐ"][-1]   # última consoante da palavra antes do à
    a, b = sp[ult-1][1], sp[pal[k+1][0]][1] if k + 1 < len(pal) else sp[-1][2]
    snd = parselmouth.Sound(w, SR); p = snd.to_pitch_ac(time_step=0.005, pitch_floor=50, pitch_ceiling=400)
    fo = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    ii = aa = 0
    for t in np.arange(a/SR, b/SR, 0.005):
        if (p.get_value_at_time(t) or 0) > 0:
            f1, f2 = fo.get_value_at_time(1, t), fo.get_value_at_time(2, t)
            if f1 < 400 and f2 > 1700: ii += 5
            if f1 > 480 and f2 < 1650: aa += 5
    return ii, aa
for fr, a, d in zip(frs, A, D):
    if a == d: print(f"{fr:56s} (sem mudança)"); continue
    r0, r1 = regiao(a), regiao(d)
    print(f"{fr:56s} som de i {r0[0]:3d} → {r1[0]:3d} ms | som de a {r0[1]:3d} → {r1[1]:3d} ms")
