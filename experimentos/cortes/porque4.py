import sys; sys.path.insert(0, "/home/claude/cortes")
from porque3 import sil, CTX
from tamanho import sint
import numpy as np, exp, re
def medir(ps, curta=True):
    toks = [c for c in ps if c in exp.VOCAB]; s = "".join(toks)
    m = re.search(r"po[ɾr]? ?k[ˈˌ]e", s); i0, i1 = m.start(), m.end()
    w, sp, _ = sint(ps); r = sil(w, sp, i0, i1)
    # duração do som do "quê" (do k adiantado até o fim)
    k = s.index("k", i0); dur = (sp[min(k+3, len(sp)-1)][2] - sp[k-1][1]) / 24000 * 1000
    c = len([x for x in CTX if x in exp.VOCAB]); w2, sp2, _ = sint(CTX + ps); r2 = sil(w2, sp2, i0 + c, i1 + c)
    return 12*np.log2(r[1]["f0"]/r[0]["f0"]), r2[1]["db"]-r2[0]["db"], dur
FR = ["por {}?", "nˌɐ̃ʊ̃ sˈA por {}.", "eʊ kˈɛɾʊ sabˈeɾ ʊ por{}.", "por {}!"]
for nome, v, pont in [("atual", "kˈe", ""), ("e +50%", "kˈeˑ", ""), ("e +50% e pontuação +50%", "kˈeˑ", "ˑ"), ("e ×2", "kˈe˸", ""), ("e +50% e pontuação ×2", "kˈeˑ", "˸")]:
    out = []
    for f in FR:
        ps = f.format(v) + pont; t, d, du = medir(ps); out.append(f"{t:+5.1f} st {d:+5.1f} dB {du:4.0f} ms")
    print(f"{nome:28s} " + " | ".join(out))
