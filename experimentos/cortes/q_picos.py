import json, numpy as np, parselmouth, soundfile as sf
casos = json.load(open("/tmp/q-casos.json"))
def med(z):
    snd = parselmouth.Sound(z.astype(np.float64), 24000)
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=45, pitch_ceiling=500, voicing_threshold=0.35); f = p.selected_array["frequency"]
    vz = np.nonzero(f > 0)[0]; base = np.percentile(f[f > 0], 10); st = lambda v: 12*np.log2(v/base)
    u = vz[-1]; fin = f[max(0, u-45):u+1]; fin = fin[fin > 0]; ant = f[:max(0, u-45)]; ant = ant[ant > 0]
    pa = st(np.max(ant)) if len(ant) else np.nan; pf = st(np.max(fin))
    h = snd.to_harmonicity_cc(time_step=0.01, minimum_pitch=50).values[0]; h = h[h > -100]
    return pa, pf, np.mean(h)
for nome in casos:
    w, _ = sf.read(f"/tmp/q-{nome}-antes.wav"); y, _ = sf.read(f"/tmp/q-{nome}-ts.wav")
    a = med(w); b = med(y)
    print(f"{nome:10s} original: começo {a[0]:+5.1f} final {a[1]:+5.1f} (dif {a[1]-a[0]:+5.1f}) HNR {a[2]:4.1f} | novo: começo {b[0]:+5.1f} final {b[1]:+5.1f} (dif {b[1]-b[0]:+5.1f}) HNR {b[2]:4.1f}")
print("saltos de tom > 4 st entre quadros vizinhos de 10 ms (indício de falha audível):")
for nome in casos:
    for tag in ["antes", "ts"]:
        w, _ = sf.read(f"/tmp/q-{nome}-{tag}.wav")
        snd = parselmouth.Sound(w.astype(np.float64), 24000); p = snd.to_pitch_ac(time_step=0.01, pitch_floor=45, pitch_ceiling=500, voicing_threshold=0.35)
        f = p.selected_array["frequency"]; j = [abs(12*np.log2(f[i+1]/f[i])) for i in range(len(f)-1) if f[i] > 0 and f[i+1] > 0]
        print(f"  {nome:10s} {tag:5s} {sum(1 for v in j if v > 4):3d} de {len(j)}")
