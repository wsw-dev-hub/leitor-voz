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
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=45, pitch_ceiling=500, voicing_threshold=0.35); f = p.selected_array["frequency"]
    vz = np.nonzero(f > 0)[0]
    if len(vz) < 10: continue
    base = np.percentile(f[f > 0], 10)  # piso da voz na frase
    st = lambda v: 12*np.log2(v/base)
    u = vz[-1]; fin = f[max(0, u-45):u+1]; fin = fin[fin > 0]
    antes = f[:max(0, u-45)]; antes = antes[antes > 0]
    pa = st(np.percentile(antes, 95)) if len(antes) else float("nan"); pf = st(np.percentile(fin, 90)); ff = st(np.mean(f[vz[-5:]]))
    print(f"  {r:34s} pico do começo {pa:+5.1f} | pico final {pf:+5.1f} | fim {ff:+5.1f}  (st acima do piso)  final−começo {pf-pa:+5.1f}")
