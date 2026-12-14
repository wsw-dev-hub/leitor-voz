import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth
import porsom
from porsom import SR, exp, REF, S, Q
def sint(ps, n_estilo, vel=0.9, k=1.3):
    toks = [c for c in ps if c in exp.VOCAB]; ids = [exp.VOCAB[c] for c in toks]; n = min(len(ids), 509)
    ne = n if n_estilo is None else min(n, n_estilo)
    s = exp.VOZES["pm_santa"][ne].copy()
    m = np.mean([exp.VOZES[r][ne] for r in REF], axis=0); s[128:] = m[128:] + k * (s[128:] - m[128:])
    v = np.full(n + 2, vel, np.float32)
    w, d = S.run(None, {"input_ids": np.array([[0, *ids, 0]], np.int64), "style": s[None].astype(np.float32), "speed": v})
    return w.ravel(), n
FR = open("/tmp/longas-q.txt").read().strip().split("\n")
for ps, nome in zip(FR, ["chuva…jantar?", "praça…guarda?", "praça…guarda. (afirmação)"]):
    for ne in [None, 120, 80, 50, 30]:
        w, n = sint(ps, ne)
        snd = parselmouth.Sound(w.astype(np.float64), SR); p = snd.to_pitch_ac(time_step=0.01, pitch_floor=45, pitch_ceiling=450, voicing_threshold=0.35)
        f = p.selected_array["frequency"]; M = np.median(f[f > 0]); hnr = snd.to_harmonicity_cc(time_step=0.01, minimum_pitch=50).values[0]
        vz = np.nonzero(f > 0)[0]; ultimo = vz[-1]
        # última palavra: últimos 600 ms com voz até o fim
        janela = f[max(0, ultimo - 60):ultimo + 1]; fr_v = np.mean(janela > 0)
        fim = 12*np.log2(np.mean(f[vz[-6:]])/M)
        h = hnr[max(0, ultimo - 40):ultimo + 1]; h = h[h > -100]
        print(f"{nome:26s} estilo n={ne or n:3d} ({n} sons) | voz nos últimos 600 ms {fr_v*100:3.0f}% | HNR fim {np.mean(h) if len(h) else float('nan'):4.1f} dB | fim {fim:+.1f} st | duração {len(w)/SR:.2f}s")
    print()
