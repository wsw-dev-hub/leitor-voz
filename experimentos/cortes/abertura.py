import sys; sys.path.insert(0, "/home/claude/cortes")
from estilo import sintetiza, ESTILOS, exp
from timbre_vogal import envelope
import numpy as np
PRE = "ˈeli dʒˈisi "; POS = " aɡˈɔɾæ."
NP = len([c for c in PRE if c in exp.VOCAB])
REFS = {"ó": [("nˈɔvæ", "ɔ"), ("pˈɔɾtæ", "ɔ"), ("fˈɔɾæ", "ɔ")], "ô": [("bˈokæ", "o"), ("tˈodʊ", "o"), ("nˈovʊ", "o")], "i": [("vˈidæ", "i"), ("fˈinʊ", "i"), ("lˈivɾʊ", "i")]}
def trecho(ps, a, b, est, parte=(0, 1), fat=None):
    w, s = sintetiza(PRE + ps + POS, fat={NP + i: v for i, v in (fat or {}).items()}, **est)
    i0 = s[NP + a][1]; i1 = s[NP + b][2]
    if a > 0 and s[NP + a - 1][0] in "ˈˌ": i0 = s[NP + a - 1][1]
    L = i1 - i0; return envelope(w[i0 + int(L * parte[0]): i0 + int(L * parte[1])]), L / 24
_R = {}
def refs(nome):
    if nome not in _R:
        est = ESTILOS[nome]
        _R[nome] = {k: np.mean([trecho(p, p.index(c), p.index(c), est)[0] for p, c in v], axis=0) for k, v in REFS.items()}
    return _R[nome]
def dist(e, r): return float(np.sqrt(((e - r) ** 2).mean()))
def medir(ps, a, b, nome, fat=None):
    """abertura do início (+ = ó, − = ô) e quanto o fim se aproxima de i (+ = i)"""
    R = refs(nome); est = ESTILOS[nome]
    e0, L = trecho(ps, a, b, est, (0, 0.45), fat); e1, _ = trecho(ps, a, b, est, (0.6, 1), fat)
    dó, dô = dist(e0, R["ó"]), dist(e0, R["ô"]); di, dó1 = dist(e1, R["i"]), dist(e1, R["ó"])
    return (dô - dó) / (dô + dó), (dó1 - di) / (dó1 + di), L
