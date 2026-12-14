import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth
from porsom import sintetiza, SR
def f1f2(ps, tok_ini):
    w, sp = sintetiza(ps, k=1.3, vel=0.9)
    toks = [c for c, _, _ in sp]
    i = [k for k in range(len(toks)-2) if toks[k] == "v" and toks[k+1] in "eɛ"][-1]
    j = i + 3
    a = sp[i][1]; b = sp[min(j+1, len(sp)-1)][2]  # do v até o fim (o som chega ~1 token antes; pega e + ʊ)
    snd = parselmouth.Sound(w[a:b].astype(np.float64), SR)
    fo = snd.to_formant_burg(max_number_of_formants=5, maximum_formant=5500); pit = snd.to_pitch()
    F1 = []; F2 = []
    for t in np.arange(0.02, snd.duration - 0.02, 0.005):
        if pit.get_value_at_time(t) > 0:
            F1.append(fo.get_value_at_time(1, t)); F2.append(fo.get_value_at_time(2, t))
    F1 = np.array(F1); F2 = np.array(F2)
    n = max(1, len(F1)//3)  # primeiro terço vozeado = a vogal e/ɛ (depois vem o ʊ)
    return np.nanmedian(F1[:n]), np.nanmedian(F2[:n])
for base in ["ˌWtomˈɔv{E}ʊ.", "ʊ ˌWtomˈɔv{E}ʊ pˈaɾʊ.", "posˈiv{E}ʊ.", "nˈiv{E}ʊ."]:
    r = [f1f2(base.replace("{E}", e), "v") for e in ("ɛ", "e")]
    print(f"{base:28s} ɛ: F1 {r[0][0]:.0f} F2 {r[0][1]:.0f} | e: F1 {r[1][0]:.0f} F2 {r[1][1]:.0f}")
