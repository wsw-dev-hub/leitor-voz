import sys; sys.path.insert(0, "/home/claude/cortes")
from porsom import sintetiza, exp
from timbre_vogal import envelope, REFS, pos_de
import numpy as np
COMBOS = (("pm_santa", 1.3), ("pm_santa", 1.0), ("pm_alex", 1.0))
PRE = "ˈeli dʒˈisi "; POS = " aɡˈɔɾæ."
NPRE = len([c for c in PRE if c in exp.VOCAB])
def env(ps, pos, combo, fat=None, ate=None):
    """envelope do som em ps[pos] (com a marca de acento antes e, se 'ate', até ps[ate] inclusive)"""
    k0 = NPRE + pos; f = {NPRE + i: v for i, v in (fat or {}).items()}
    w, segs = sintetiza(PRE + ps + POS, combo[0], 0.9, combo[1], f)
    c, a, b = segs[k0]
    if segs[k0 - 1][0] in "ˈˌ": a = segs[k0 - 1][1]
    j = k0 + 1
    while j < len(segs) and (segs[j][0] in (c, "ː", "̃") or (ate is not None and j <= NPRE + ate)): b = segs[j][2]; j += 1
    return envelope(w[a:b]), segs
_R = {}
def refs(combo):
    if combo not in _R:
        _R[combo] = {k: np.mean([env(r[0], pos_de(r[0], r[1], r[2] if len(r) > 2 else 0), combo)[0] for r in v], axis=0) for k, v in REFS.items()}
    return _R[combo]
def medir(ps, pos, fat=None, ate=None):
    d = {k: [] for k in REFS}; durs = []
    for combo in COMBOS:
        e, segs = env(ps, pos, combo, fat, ate); R = refs(combo)
        for k in R: d[k].append(np.sqrt(((e - R[k]) ** 2).mean()))
        durs.append([(b - a) / 24 for _, a, b in segs][NPRE:NPRE + len(ps)])
    d = {k: float(np.mean(v)) for k, v in d.items()}
    return (d["é"] - d["i"]) / (d["é"] + d["i"]), min(d.values()), np.mean(durs, axis=0)
