import sys; sys.path.insert(0, "/home/claude/cortes")
from santa_personas import S, idx, PERS, CTX, analise
import numpy as np, exp
FR = ["nˌɐ̃ʊ̃ sˈA por {}.", "por {}?"]
c = len([x for x in CTX if x in exp.VOCAB])
for nome, P in PERS.items():
    for vn, v, pt in [("kˈeˑ+ˑ", "kˈeˑ", "ˑ"), ("kˈe˸+˸", "kˈe˸", "˸")]:
        ds = []
        for f in FR:
            ps = CTX + f.format(v) + pt; w, sp, _ = S(ps, P); toks = [t for t, _, _ in sp]
            k = len(toks) - 1 - toks[::-1].index("k")   # k do quê
            p, fo = analise(w); a = sp[k][1]
            ts = [t for t in np.arange(a/24000, len(w)/24000, 0.005) if (p.get_value_at_time(t) or 0) > 0]
            # duração com voz contínua a partir do k
            dur = 0; prev = None
            for t in ts:
                if prev is not None and t - prev > 0.03: break
                dur += 5; prev = t
            ds.append(dur)
        print(f"{nome:24s} {vn:8s} vogal do quê com voz: " + " | ".join(f"{d} ms" for d in ds))
