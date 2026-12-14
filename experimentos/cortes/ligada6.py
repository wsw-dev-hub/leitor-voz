import sys; sys.path.insert(0, "/home/claude/cortes")
from ligada4 import final
import numpy as np, re
novas = open("/home/claude/ligada/fonemas.txt").read().split("\n")
def antiga(p): return re.sub(r"([dt])a([.]?)$", r"\1æ\2", p.replace(".\u02F8", "."))
print(f"{'':28s}{'antes (Puck, æ)':>22s}{'Michael, æ':>22s}{'depois (Michael, a)':>24s}")
dA, dN = [], []
for p in novas:
    alvo = p.rstrip(".˸").split(" ")[-1]
    r = [final(antiga(p), antiga(alvo), "am_puck"), final(antiga(p), antiga(alvo), "am_michael"), final(p, alvo, "am_michael")]
    if antiga(p) != p: dA.append(r[0][0]); dN.append(r[2][0])
    print(f"{p[:28]:28s}" + "".join(f"   {d:4.0f}ms F1 {f:4.0f}      " for d, f in r))
print("média da vogal final nas -da/-ta: antes", np.mean(dA), "ms, depois", np.mean(dN), "ms")
