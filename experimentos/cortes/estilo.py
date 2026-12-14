# Síntese com o mesmo vetor de estilo do app (doador + tom), velocidade por som e durações.
import sys; sys.path.insert(0, "/home/claude/cortes")
from porsom import S, exp, REF
import numpy as np
def sintetiza(ps, voz="pm_santa", vel=0.9, tom=1.0, doador=None, peso=0.0, fat=None):
    toks = [c for c in ps if c in exp.VOCAB]; ids = [exp.VOCAB[c] for c in toks]; n = min(len(ids), 509)
    s = exp.VOZES[voz][n].copy()
    if doador and peso > 0: s[128:] = (1 - peso) * s[128:] + peso * exp.VOZES[doador][n][128:]
    if tom != 1:
        m = np.mean([exp.VOZES[r][n] for r in REF], axis=0); s[128:] = m[128:] + tom * (s[128:] - m[128:])
    v = np.full(n + 2, vel, np.float32)
    for i, f in (fat or {}).items(): v[i + 1] = vel / f
    w, d = S.run(None, {"input_ids": np.array([[0, *ids, 0]], np.int64), "style": s[None].astype(np.float32), "speed": v})
    w = w.ravel(); d = d.ravel().astype(int); ini = np.concatenate([[0], np.cumsum(d)]) * 600
    return w, [(c, int(ini[i + 1]), int(ini[i + 2])) for i, c in enumerate(toks)]
ESTILOS = {
    "laboratório (Santa madura)": dict(vel=0.9, tom=1.3, doador="am_michael", peso=0.15),
    "Professor de dança": dict(vel=0.99, tom=1.15, doador="am_puck", peso=0.4),
    "Contadora de histórias": dict(vel=0.81, tom=1.3, doador="am_michael", peso=0.15),
    "Locutor de rádio": dict(vel=0.99, tom=1.15, doador="am_fenrir", peso=0.45),
}
