import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth
from porsom import sintetiza, SR
FR = ["ˌeli ʃeɡˈ{V}.", "ˌeli ʃeɡˈ{V}?", "ˌelæ ʒˈa ʃeɡˈ{V}?", "ʊ ˈõnibʊs ʃeɡˈ{V} ˈsedʊ.", "kˈɐ̃ŋdʊ ˌeli ʃeɡˈ{V}, tˈudʊ mˈudow."]
VAR = [("ow", "chegou (app)"), ("O", "O (go inglês)"), ("ʊw", "ʊw"), ("o\u02d7w\u02d1", "o½ w×1,5"), ("oʊ\u02d1", "oʊ×1,5"), ("ʊ", "ʊ"), ("ɔw", "chegóu (aberto)")]
FAT = {"\u02d7": 0.5, "\u02d1": 1.5}
def f1_tonica(ps):
    from exp import VOCAB
    fat = {}; limpo = ""; n = 0
    for c in ps:
        if c in FAT: fat[n - 1] = FAT[c]; continue
        limpo += c
        if c in VOCAB: n += 1
    w, sp = sintetiza(limpo, k=1.3, vel=0.9, fat=fat or None)
    toks = [c for c, _, _ in sp]
    k = [i for i in range(len(toks)-1) if toks[i] == "ˈ" and toks[i-1] == "ɡ"][-1]
    b2 = sp[min(k+2, len(sp)-1)][2]
    a, b = sp[k][1], sp[k][2]  # a vogal tônica soa durante o sinal de acento
    b = b2  # vogal + glide (o som de cada símbolo chega um pouco antes)
    snd = parselmouth.Sound(w.astype(np.float64), SR); fo = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5500)
    ts = np.linspace(a/SR + 0.25*(b-a)/SR, a/SR + 0.75*(b-a)/SR, 9)
    return np.nanmedian([fo.get_value_at_time(1, t) for t in ts]), np.nanmedian([fo.get_value_at_time(2, t) for t in ts])
print(f"{'':20s}" + "".join(f"{f[:14]:>16s}" for f in ["Ele chegou.", "Ele chegou?", "Ela já chegou?", "O ônibus chegou", "Quando ele chegou,"]) + "   mediana F1")
for v, nome in VAR:
    r = [f1_tonica(f.replace("{V}", v)) for f in FR]
    print(f"{nome:20s}" + "".join(f"{a:7.0f}/{b:<7.0f} " for a, b in r) + f"  {np.median([a for a, _ in r]):5.0f}")
