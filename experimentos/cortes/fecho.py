import sys, json; sys.path.insert(0, "/home/claude/cortes")
import tamanho, numpy as np, parselmouth, exp
SR = 24000
VOG = set("aeiouɐɛɔæyʊɪAIOWYQɑ")
P = ("am_michael", 0.4, 1.15, 0.99)
def tonica_final(ps):
    w, sp, n = tamanho.sint(ps, None, *P); toks = [c for c, _, _ in sp]
    k = max(i for i, c in enumerate(toks) if c == "ˈ")
    a = sp[k][1]; j = k + 1
    while j < len(toks) and toks[j] in VOG: j += 1
    b = sp[j][1] if j < len(sp) else sp[-1][2]
    # sílaba anterior (pré-tônica)
    pv = k - 1
    while pv > 0 and toks[pv] not in VOG: pv -= 1
    a0, b0 = sp[pv-1][1], sp[pv][2]
    snd = parselmouth.Sound(w.astype(np.float64), SR); p = snd.to_pitch_ac(time_step=0.005, pitch_floor=40, pitch_ceiling=400)
    f = p.selected_array["frequency"]; t = p.xs()
    M = np.median(f[f > 0])
    def md(x0, x1):
        v = [fv for tv, fv in zip(t, f) if x0/SR <= tv < x1/SR and fv > 0]; return np.median(v) if v else np.nan
    ton = md(a, b); pre = md(a0, b0); pos = md(b, len(w))
    return 12*np.log2(pre/M), 12*np.log2(ton/M), 12*np.log2(pos/M) if pos == pos else np.nan
fr = json.load(open("/home/claude/epicteto/frases.json"))
for f in fr:
    a, b, c = tonica_final(f["ps"])
    print(f"pré-tônica {a:+5.1f} | tônica final {b:+5.1f} | depois {c:+5.1f} st da mediana | {f['f'][:60]}")
