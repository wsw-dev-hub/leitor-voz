import sys, json; sys.path.insert(0, "/home/claude/cortes")
import tamanho, numpy as np, parselmouth
SR = 24000
P = ("am_michael", 0.4, 1.15, 0.99)
d = json.load(open("/tmp/corpus.json"))["trechos"]
for t in d:
    ps = t["fon"].split(" | ")[-1]
    if "?" in ps or "!" in ps[-3:]: continue
    w, sp, n = tamanho.sint(ps, None, *P)
    p = parselmouth.Sound(w.astype(np.float64), SR).to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=400)
    f = p.selected_array["frequency"]; v = np.nonzero(f > 0)[0]
    if len(v) < 10: continue
    M = np.median(f[v]); last = v[-1]; janela = [f[i] for i in v if i > last - 40]
    print(f"{12*np.log2(min(janela)/M):+6.1f} | {ps[-55:]}", flush=True)
