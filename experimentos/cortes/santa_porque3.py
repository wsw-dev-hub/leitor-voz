import sys; sys.path.insert(0, "/home/claude/cortes")
import santa_personas as sp_
from santa_personas import S, vogais, idx, CTX
import numpy as np, exp
c = len([x for x in CTX if x in exp.VOCAB])
CASOS = {"em_santa 0,25 (Conversa)": ("em_santa", 0.25, 1.15, 0.99), "em_santa 0,35 (Dramática)": ("em_santa", 0.35, 1.15, 0.99), "em_santa 0,45 (Locução)": ("em_santa", 0.45, 1.15, 0.99), "em_santa 0,5 (Lúdica)": ("em_santa", 0.5, 1.15, 0.99), "am_michael 0,4 (Didática)": ("am_michael", 0.4, 1.15, 0.99)}
FR = [("nˌɐ̃ʊ̃ sˈA por {}", "por "), ("eʊ kˈɛɾʊ sabˈeɾ ʊ por{}", "por"), ("niŋɡˈAŋ sˈabi por {}", "por ")]
for nome, P in CASOS.items():
    lin = []
    for vn, v, pt in [("ˑ+ˑ", "kˈeˑ", ".ˑ"), ("˸+˸", "kˈe˸", ".˸")]:
        ds = []
        for f, pre in FR:
            ps = f.format(v) + pt; i0, i1 = idx(ps, pre + v); w, sp, _ = S(CTX + ps, P); vv = vogais(w, sp, i0 + c, i1 + c); ds.append(vv[1]["db"] - vv[0]["db"])
        # ligada.: "a" final − "ga"
        for vl, ptl in [("lˌiɡˈadaˑ", ".ˑ"), ("lˌiɡˈada˸", ".˸")][:1] if vn == "ˑ+ˑ" else [("lˌiɡˈada˸", ".˸")]:
            ps = "a lˈuɪz estˌa " + vl + ptl; i0, i1 = idx(ps, vl); w, sp, _ = S(CTX + ps, P); vv = vogais(w, sp, i0 + c, i1 + c)
            lg = vv[-1]["db"] - vv[-2]["db"]
        lin.append(f"{vn}: quê−por " + " ".join(f"{d:+5.1f}" for d in ds) + f" | ligada a−ga {lg:+5.1f}")
    print(f"{nome:28s} " + "   ".join(lin))
