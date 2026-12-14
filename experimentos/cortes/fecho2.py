import sys, json; sys.path.insert(0, "/home/claude/cortes")
import tamanho, numpy as np, parselmouth, exp
SR = 24000
VOG = set("aeiouɐɛɔæyʊɪAIOWYQɑ")
P = ("am_michael", 0.4, 1.15, 0.99)
d = json.load(open("/tmp/corpus.json"))["trechos"]
res = []
for t in d:
    ps = t["fon"].split(" | ")[-1]
    if not ps.endswith((".", ".ˑ", ".˸")) and not ps[-1].isalpha(): continue
    if "?" in ps or "!" in ps[-3:]: continue
    w, sp, n = tamanho.sint(ps, None, *P); toks = [c for c, _, _ in sp]
    ks = [i for i, c in enumerate(toks) if c == "ˈ"]
    if not ks: continue
    k = ks[-1]; j = k + 1
    while j < len(toks) and (toks[j] in VOG or toks[j] == "̃"): j += 1
    p = parselmouth.Sound(w.astype(np.float64), SR).to_pitch_ac(time_step=0.005, pitch_floor=40, pitch_ceiling=400)
    f = p.selected_array["frequency"]; tt = p.xs(); M = np.median(f[f > 0])
    def win(a, b, q=50):
        v = [x for x, y in zip(f, tt) if a <= y*SR < b and x > 0]; return 12*np.log2(np.percentile(v, q)/M) if v else np.nan
    A = win(sp[k][1], sp[j][1] if j < len(sp) else len(w))          # ˈ até o fim da vogal
    B = win(sp[k-1][1], sp[k+1][1] if k + 1 < len(sp) else len(w))  # consoante antes + ˈ
    C = win(sp[k-1][1], sp[j][1] if j < len(sp) else len(w), 75)
    res.append((A, B, C, ps[-50:]))
    print(f"{A:+6.1f} {B:+6.1f} {C:+6.1f} | {ps[-50:]}", flush=True)
json.dump(res, open("/tmp/fecho2.json", "w"))
