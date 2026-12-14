import sys, json; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, soundfile as sf
from psola import regiao
from psola_praat import entonar_praat, hnr, vozeado
SR = 24000
casos = json.load(open("/tmp/q-casos.json"))
for nome, c in casos.items():
    w, _ = sf.read(f"/tmp/q-{nome}-antes.wav"); w = w.astype(np.float32)
    y, _ = sf.read(f"/tmp/q-{nome}-ts.wav"); y = y.astype(np.float32)
    sp = [(t, a, 0) for t, a in zip(c["tokens"], c["inicio"])]
    sp = [(t, a, (sp[i+1][1] if i + 1 < len(sp) else len(w))) for i, (t, a, _) in enumerate(sp)]
    tA, tP = regiao(sp, c["tokens"])
    z, M, tE = entonar_praat(w, tA, tP)
    a0 = int(tA - 0.05*SR)
    snd = parselmouth.Sound(w.astype(np.float64), SR); p = snd.to_pitch_ac(time_step=0.005, pitch_floor=45, pitch_ceiling=450, voicing_threshold=0.35); f = p.selected_array["frequency"]; M = np.median(f[f > 0])
    for tag, q in (("antes", w), ("app", y), ("praat", z)):
        snd = parselmouth.Sound(q.astype(np.float64), SR); p = snd.to_pitch_ac(time_step=0.005, pitch_floor=45, pitch_ceiling=450, voicing_threshold=0.35)
        cc = []
        for t in np.arange(tA/SR - 0.1, min(len(q)/SR, tA/SR + 0.7), 0.04):
            v = p.get_value_at_time(t); cc.append(f"{12*np.log2(v/M):+.0f}" if v == v and v > 0 else "·")
        # diferença fora da região (deve ser zero no app)
        fora = np.max(np.abs(q[:max(0, int(tA - 0.03*SR))] - w[:max(0, int(tA - 0.03*SR))])) if tag == "app" else 0
        print(f"{nome:9s} {tag:5s} HNR {hnr(q, a0, len(q)):4.1f} dB voz {vozeado(q, a0, len(q)):3d} ms {'fora=%.1e' % fora if tag == 'app' else '            '} | {' '.join(cc)}")
    print()
