import sys; sys.path.insert(0, "/home/claude/cortes")
from ligada4 import final
import numpy as np, re
novas = [p for p in open("/home/claude/ligada/fonemas.txt").read().split("\n") if p.endswith(".\u02F8")]
VAR = {"aˑ.": lambda p: re.sub(r"a\.\u02F8$", "aˑ.", p), "aˑ.˸": lambda p: re.sub(r"a\.\u02F8$", "aˑ.\u02F8", p),
       "aˑ.ˑ": lambda p: re.sub(r"a\.\u02F8$", "aˑ.ˑ", p), "a˸.": lambda p: re.sub(r"a\.\u02F8$", "a\u02F8.", p)}
for nome, f in VAR.items():
    ds, fs = [], []
    for p in novas:
        q = f(p); alvo = re.sub(r"[.\u02F8ˑ]+$", "", q).split(" ")[-1]
        d, F1 = final(q, alvo, "am_michael"); ds.append(d); fs.append(F1)
    print(f"{nome:18s} vogal final: média {np.mean(ds):4.0f} ms, mínimo {min(ds):3.0f} ms | F1 {np.nanmean(fs):4.0f} | " + " ".join(f"{d:.0f}" for d in ds))
