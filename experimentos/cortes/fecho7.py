import sys, json; sys.path.insert(0, "/home/claude/cortes")
import tamanho, numpy as np, parselmouth
SR = 24000
P = ("am_michael", 0.4, 1.15, 0.99)
d = json.load(open("/tmp/corpus.json"))["trechos"]
vistos = set()
for t in d:
    ps = t["fon"].split(" | ")[-1]
    if "?" in ps or "!" in ps[-3:] or ps in vistos: continue
    vistos.add(ps)
    w, sp, n = tamanho.sint(ps, None, *P)
    p = parselmouth.Sound(w, SR).to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=400); f = p.selected_array["frequency"]
    idx = np.nonzero(f > 0)[0]
    if len(idx) < 10: continue
    M = np.median(f[idx]); last = idx[-1]; fim = np.median(f[[i for i in idx if i > last - 6]])
    print(f"{12*np.log2(fim/M):+6.1f} | {ps[-60:]}", flush=True)
