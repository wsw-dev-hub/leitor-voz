import sys, json; sys.path.insert(0, "/home/claude/cortes")
from tamanho import sint, medir
import numpy as np, exp, tipos
d = json.load(open("/home/claude/tamanho/fonemas.json"))
DEPOIS = " ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ."
def it(w, m): return next(x for x in d if x["w"] == w and x["molde"] == m and x["sot"] == "neutro")
for w in ["mesmo", "você", "verdade", "autodomínio", "chegou", "sempre"]:
    ref = medir(it(w, 2)); out = [f"{w:12s} média F1 {ref['F1']:4.0f} tom {ref['prom']:+5.1f}"]
    for m in (0, 1):
        x = it(w, m); a = medir(x); b = medir({"ps": x["ps"] + DEPOIS, "k": x["k"]})
        out.append(f"m{m}: atual F1 {a['F1']:4.0f} tom {a['prom']:+5.1f} → contexto depois F1 {b['F1']:4.0f} tom {b['prom']:+5.1f}")
    print(" | ".join(out))
