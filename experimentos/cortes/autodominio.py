import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth
from porsom import sintetiza, SR
def vogais(ps, alvo):
    """F1/F2 de cada vogal-alvo; o som chega ~1 token antes: mede no span do token anterior à vogal"""
    w, sp = sintetiza(ps, k=1.3, vel=0.9)
    snd = parselmouth.Sound(w.astype(np.float64), SR); fo = snd.to_formant_burg(max_number_of_formants=5, maximum_formant=5000)
    out = []
    for i, (c, a, b) in enumerate(sp):
        if c in alvo and i > 0:
            a0, b0 = sp[i-1][1], sp[i-1][2]
            if b0 - a0 < 240: a0, b0 = sp[i][1], sp[i][2]
            ts = np.linspace(a0/SR + 0.3*(b0-a0)/SR, a0/SR + 0.7*(b0-a0)/SR, 5)
            f1 = np.nanmedian([fo.get_value_at_time(1, t) for t in ts]); f2 = np.nanmedian([fo.get_value_at_time(2, t) for t in ts])
            out.append(f"{c}{i}:{f1:.0f}/{f2:.0f}")
    return " ".join(out)
for ps, alvo in [("ˌWtˌodomˈĩnjʊ.", "o"), ("ˌWtodomˈĩnjʊ.", "o"), ("ˌWtodˌomˈĩnjʊ.", "o"), ("ˌWtudumˈĩnjʊ.", "u"),
                 ("tˈodʊ.", "o"), ("kˈɔʁdæ.", "ɔ"), ("tˈudʊ.", "u"), ("ˌawtodomˈĩnjʊ.", "o"), ("domˈĩnjʊ.", "o"), ("ˌawtokoŋtrˈoli.", "o")]:
    print(f"{ps:20s} {vogais(ps, alvo)}")
