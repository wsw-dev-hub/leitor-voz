import sys, numpy as np, soundfile as sf, parselmouth
x, sr = sf.read(sys.argv[1]); x = x if x.ndim == 1 else x.mean(1); n = int(sys.argv[2]); dur = float(sys.argv[3])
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
a, b = seg[n]; y = x[a*h:(b+1)*h]
snd = parselmouth.Sound(y.astype(np.float64), sr); p = snd.to_pitch_ac(time_step=0.01, pitch_floor=45, pitch_ceiling=450, voicing_threshold=0.35)
f = p.selected_array["frequency"]; M = np.median(f[f > 0])
t0 = len(y)/sr - dur
print(" ".join(f"{t:.2f}:{(12*np.log2(p.get_value_at_time(t)/M)):+.0f}" if (p.get_value_at_time(t) or 0) > 0 else f"{t:.2f}:·" for t in np.arange(t0, len(y)/sr, 0.03)))
