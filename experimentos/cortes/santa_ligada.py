import sys; sys.path.insert(0, "/home/claude/cortes")
from ligada4 import final
import numpy as np, re
novas = [p for p in open("/home/claude/ligada/fonemas.txt").read().split("\n") if p.endswith(".˸")]
for doa in ["am_michael", "em_santa"]:
    for nome, f in [("aˑ.ˑ (aplicado)", lambda p: re.sub(r"a\.˸$", "aˑ.ˑ", p)), ("a˸.˸", lambda p: re.sub(r"a\.˸$", "a˸.˸", p))]:
        ds = []
        for p in novas:
            q = f(p); alvo = re.sub(r"[.˸ˑ]+$", "", q).split(" ")[-1]; ds.append(final(q, alvo, doa)[0])
        print(f"{doa:11s} {nome:16s} vogal final: mediana {np.median(ds):4.0f} ms, mínimo {min(ds):3.0f} | " + " ".join(f"{d:.0f}" for d in ds))
