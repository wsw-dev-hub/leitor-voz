import sys; sys.path.insert(0, "/home/claude/cortes")
from segmentos import sintetiza, formantes, SR
import numpy as np, exp
PRE = "ˈeli dʒˈisi "; POS = " aɡˈɔɾæ."
COMBOS = (("pm_santa", 1.3), ("pm_santa", 1.0), ("pm_alex", 1.0))
def medir(ps, pos, vel=0.9):
    """F1/F2/duração do som na posição 'pos' (índice do caractere em ps), dentro de uma frase-veículo.
    Se o som seguinte for a mesma vogal, 'ː' ou til, o trecho vai junto."""
    toks_pre = [c for c in PRE if c in exp.VOCAB]
    toks = [c for c in ps if c in exp.VOCAB]
    k0 = len(toks_pre) + len([c for c in ps[:pos] if c in exp.VOCAB])
    out = []
    for voz, kk in COMBOS:
        w, segs = sintetiza(PRE + ps + POS, voz, vel, kk)
        c, a, b = segs[k0]; j = k0 + 1
        if k0 > 0 and segs[k0-1][0] in "ˈˌ": a = segs[k0-1][1]
        while j < len(segs) and segs[j][0] in (c, "ː", "̃"): b = segs[j][2]; j += 1
        f1, f2 = formantes(w[a:b]); out.append((f1, f2, (b - a) / SR * 1000))
    return np.nanmean(np.array(out), axis=0)
