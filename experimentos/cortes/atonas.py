import sys; sys.path.insert(0, "/home/claude/cortes"); sys.argv = ["x"]
from duracoes import duracoes
import numpy as np
V = set("aeiouɐɛɔæyʊɪAIOWYQ")
def silabas(ps):
    res = []
    for voz, k in (("pm_santa", 1.3), ("pm_santa", 1.0), ("pm_alex", 1.0)):
        d = duracoes(ps, voz, 0.9, k); out = []; marca = None; extra = 0
        for c, v in d:
            if c in "ˈˌ": marca = c; extra = v; continue
            if c in V: out.append(("T" if marca == "ˈ" else "s" if marca == "ˌ" else "a", v + extra)); marca = None; extra = 0
            elif c == "̃" and out: out[-1] = (out[-1][0], out[-1][1] + v)
        res.append(out)
    n = min(len(r) for r in res); return [(res[0][i][0], np.mean([r[i][1] for r in res])) for i in range(n)]
CARRIER = "ˈeli dʒˈisi {} aɡˈɔɾæ."
def relat(ps):
    sil = silabas(CARRIER.format(ps))[4:-3]
    i = [k for k, (t, _) in enumerate(sil) if t == "T"][0]; T = sil[i][1]
    pre = [v / T for t, v in sil[:i]]
    return T, pre, sil
if __name__ == "__main__":
    for nome, ps in [(n, p) for n, p in (l.split("=") for l in sys.stdin.read().strip().split("\n"))]:
        T, pre, sil = relat(ps)
        print(f"{nome:30s} tônica {T:4.0f} ms  pretônicas/tônica: " + " ".join(f"{r:.2f}" for r in pre) + f"   (média {np.mean(pre):.2f}, mín {min(pre):.2f})")
