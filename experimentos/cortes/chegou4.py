import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth
from porsom import sintetiza, SR
FR = ["ˌeli ʃeɡˈ{V}.", "ˌeli ʃeɡˈ{V}?", "ˌelæ ʒˈa ʃeɡˈ{V}?", "ʊ ˈõnibʊs ʃeɡˈ{V} ˈsedʊ.", "kˈɐ̃ŋdʊ ˌeli ʃeɡˈ{V}, tˈudʊ mˈudow."]
VAR = [("ow", "chegou (app)"), ("o", "chegô"), ("ou", "chegôu (u cheio)"), ("oʊ", "chegôʊ"), ("ɔw", "chegóu (aberto)"), ("ɔ", "chegó (aberto)")]
def f1_tonica(ps):
    w, sp = sintetiza(ps, k=1.3, vel=0.9)
    toks = [c for c, _, _ in sp]
    k = [i for i in range(len(toks)-1) if toks[i] == "ˈ" and toks[i-1] == "ɡ"][-1]
    a, b = sp[k][1], sp[k][2]  # a vogal tônica soa durante o sinal de acento
    if b - a < 480: b = sp[k+1][2]
    snd = parselmouth.Sound(w.astype(np.float64), SR); fo = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5500)
    ts = np.linspace(a/SR + 0.25*(b-a)/SR, a/SR + 0.75*(b-a)/SR, 9)
    return np.nanmedian([fo.get_value_at_time(1, t) for t in ts]), np.nanmedian([fo.get_value_at_time(2, t) for t in ts])
print(f"{'':20s}" + "".join(f"{f[:14]:>16s}" for f in ["Ele chegou.", "Ele chegou?", "Ela já chegou?", "O ônibus chegou", "Quando ele chegou,"]) + "   mediana F1")
for v, nome in VAR:
    r = [f1_tonica(f.replace("{V}", v)) for f in FR]
    print(f"{nome:20s}" + "".join(f"{a:7.0f}/{b:<7.0f} " for a, b in r) + f"  {np.median([a for a, _ in r]):5.0f}")
