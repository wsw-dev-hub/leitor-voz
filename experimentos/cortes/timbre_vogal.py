import sys; sys.path.insert(0, "/home/claude/cortes")
from segmentos import sintetiza, SR
from pretonica import PRE, POS, COMBOS
import numpy as np, librosa, exp
from scipy.signal import freqz
def envelope(y):
    y = librosa.resample(y, orig_sr=SR, target_sr=8000); n = 200; E = []
    for i in range(0, max(1, len(y) - n), 40):
        s = y[i:i+n]
        if len(s) < n or np.sqrt((s**2).mean()) < 1e-4: continue
        s = s * np.hamming(n); s = np.append(s[0], s[1:] - 0.7 * s[:-1]); a = librosa.lpc(s, order=12)
        _, h = freqz(1, a, worN=128, fs=8000); m = 20 * np.log10(np.abs(h) + 1e-9); E.append(m - m.mean())
    return np.mean(E, axis=0)
def env_som(ps, pos, combo):
    toks_pre = [c for c in PRE if c in exp.VOCAB]
    k0 = len(toks_pre) + len([c for c in ps[:pos] if c in exp.VOCAB])
    w, segs = sintetiza(PRE + ps + POS, combo[0], 0.9, combo[1])
    c, a, b = segs[k0]; j = k0 + 1
    if k0 > 0 and segs[k0-1][0] in "ˈˌ": a = segs[k0-1][1]
    while j < len(segs) and segs[j][0] in (c, "ː", "̃"): b = segs[j][2]; j += 1
    return envelope(w[a:b])
def pos_de(ps, ch, occ=0): return [i for i, c in enumerate(ps) if c == ch][occ]
REFS = {"i": [("vˈidæ", "i"), ("vizˈitæ", "i", 1), ("fˈinʊ", "i")],
        "ê": [("mˈedʊ", "e"), ("dˈedʊ", "e"), ("sˈelʊ", "e")],
        "é": [("fˈɛstæ", "ɛ"), ("bˈɛlʊ", "ɛ"), ("sˈɛtʊ", "ɛ")]}
_cache = {}
def refs(combo):
    if combo in _cache: return _cache[combo]
    _cache[combo] = _r(combo); return _cache[combo]
def _r(combo):
    return {k: np.mean([env_som(r[0], pos_de(r[0], r[1], r[2] if len(r) > 2 else 0), combo) for r in v], axis=0) for k, v in REFS.items()}
def classificar(ps, ch, occ=0):
    d = {k: [] for k in REFS}
    for combo in COMBOS:
        R = refs(combo); e = env_som(ps, pos_de(ps, ch, occ), combo)
        for k in R: d[k].append(np.sqrt(((e - R[k])**2).mean()))
    return {k: round(float(np.mean(v)), 2) for k, v in d.items()}
