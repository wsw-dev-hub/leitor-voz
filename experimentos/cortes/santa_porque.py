import sys; sys.path.insert(0, "/home/claude/cortes")
from santa_personas import S, vogais, idx, PERS, CTX
import numpy as np, exp
FR = ["por {}?", "nˌɐ̃ʊ̃ sˈA por {}.", "eʊ kˈɛɾʊ sabˈeɾ ʊ por{}.", "por {}!"]
VAR = [("atual kˈe", "kˈe", ""), ("aplicado kˈeˑ+ˑ", "kˈeˑ", "ˑ"), ("kˈe˸+ˑ", "kˈe˸", "ˑ"), ("kˈeˑ+˸", "kˈeˑ", "˸"), ("kˈe˸+˸", "kˈe˸", "˸")]
c = len([x for x in CTX if x in exp.VOCAB])
for nome, P in PERS.items():
    print(nome)
    for vn, v, pt in VAR:
        ds = []
        for f in FR:
            ps = f.format(v) + pt; base = "por" + (" " if "por {}" in f else "") + v
            i0, i1 = idx(ps, base); w, sp, _ = S(CTX + ps, P); vv = vogais(w, sp, i0 + c, i1 + c); ds.append(vv[1]["db"] - vv[0]["db"])
        print(f"   {vn:18s} quê − por: " + " ".join(f"{d:+5.1f}" for d in ds) + f"  | média {np.mean(ds):+5.1f} dB")
