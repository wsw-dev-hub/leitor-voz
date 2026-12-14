import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np
from porsom import sintetiza, SR
from exp import VOCAB
# palavras: (atual, sem o acento em "to")
P = [("ˌWtˌodomˈĩnjʊ.", "ˌWtodomˈĩnjʊ."), ("ˌWtˌokoŋtrˈoli.", "ˌWtokoŋtrˈoli."), ("ˌWtˌomoʧˈivʊ.", "ˌWtomoʧˈivʊ."),
     ("ˌWtˌonomˈiæ.", "ˌWtonomˈiæ."), ("ˌWtˌoɾidˈaʤi.", "ˌWtoɾidˈaʤi."), ("ˌWtˌoʤidˈatæ.", "ˌWtoʤidˈatæ."), ("ˌWtomˈaʧikʊ.", None)]
def silabas(ps):
    w, sp = sintetiza(ps, k=1.3, vel=0.9)
    # som real ~1 token antes do span: vogal V medida no span do token anterior a ela (acento ou consoante)
    toks = [c for c, _, _ in sp]; d = [(b - a) / SR * 1000 for _, a, b in sp]
    # duração da sílaba = soma dos tokens desde a consoante até antes da próxima consoante de ataque
    out = []; cur = ""; ms = 0
    V = set("aeiouɐɛɔæyʊɪWAIOYĩõ̃")
    for i, c in enumerate(toks):
        if c in ".": continue
        if c not in V and c not in "ˈˌ" and cur and any(x in V for x in cur): out.append((cur, ms)); cur = ""; ms = 0
        cur += c; ms += d[i]
    out.append((cur, ms))
    return out
for a, b in P:
    for ps in (a, b):
        if not ps: continue
        s = silabas(ps); ton = [m for c, m in s if "ˈ" in c][0]
        print(f"{ps:18s} " + "  ".join(f"{c}:{m:.0f}({m/ton:.2f})" for c, m in s))
    print()
