import sys, json; sys.path.insert(0, "/home/claude/cortes")
import numpy as np
from tamanho import medir
d = json.load(open("/home/claude/tamanho/fonemas.json"))
CTX = {"ponto": "ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ. ", "virgula": "ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ, "}
W = ["mesmo", "você", "verdade", "autodomínio", "chegou", "sempre"]
def it(w, m): return next(x for x in d if x["w"] == w and x["molde"] == m and x["sot"] == "neutro")
res = {}
for w in W:
    ref = medir(it(w, 2))
    linhas = [("média (referência)", ref)]
    for m in (0, 1):
        x = it(w, m); linhas.append((f"molde {m} atual", medir(x)))
        for nome, c in CTX.items():
            ps = c + (x["ps"] if nome == "ponto" else x["ps"][0].lower() + x["ps"][1:])
            linhas.append((f"molde {m} + contexto {nome}", medir({"ps": ps, "k": x["k"] + 6})))
    res[w] = linhas
    print(w)
    for nome, r in linhas: print(f"   {nome:28s} F1 {r['F1']:4.0f} F2 {r['F2']:5.0f} | tom da tônica {r['prom']:+5.1f} st | palavra {r['dur']:4.0f} ms | parte da tônica {r['parte']:.2f}")
