import sys, numpy as np, soundfile as sf, parselmouth
x, sr = sf.read(sys.argv[1]); x = x if x.ndim == 1 else x.mean(1)
rot = sys.argv[2].split("|")
h = int(sr*0.01); e = np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0, len(x)-h, h)])
fala = e > e.max()*10**(-45/20); seg = []; ini = None; sil = 0
for i, f in enumerate(fala):
    if f:
        if ini is None: ini = i
        sil = 0; fim = i
    elif ini is not None:
        sil += 1
        if sil > 20: seg.append((ini, fim)); ini = None
if ini is not None: seg.append((ini, fim))
for (a, b), r in zip(seg, rot):
    y = x[a*h:(b+1)*h]; snd = parselmouth.Sound(y.astype(np.float64), sr)
    p = snd.to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=400)
    f = p.selected_array["frequency"]; v = f[f > 0]
    med = np.median(v)
    # últimos 900 ms em semitons relativos à mediana da frase, de 50 em 50 ms
    t0 = max(0, len(f) - 90); cur = []
    for k in range(t0, len(f), 5):
        q = f[k:k+5]; q = q[q > 0]
        cur.append(f"{12*np.log2(np.mean(q)/med):+.0f}" if len(q) else " ·")
    vv = f[t0:][f[t0:] > 0]
    fim_st = 12*np.log2(np.mean(vv[-8:])/med) if len(vv) > 8 else np.nan
    pico = 12*np.log2(np.max(vv)/med) if len(vv) else np.nan
    print(f"{r:30s} mediana {med:3.0f} Hz | fim {fim_st:+5.1f} st | pico fim {pico:+5.1f} st | {' '.join(cur)}")
