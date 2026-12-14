import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth
from porsom import sintetiza, SR
from exp import VOCAB
def f1(ps, fat=None, alvo=1):
    """F1/F2 da vogal da sílaba 'alvo' (1ª vogal depois de ʃ): ela soa no span do símbolo anterior (ʃ) até o meio do seu"""
    w, sp = sintetiza(ps, k=1.3, vel=0.9, fat=fat)
    toks = [c for c, _, _ in sp]
    i = next(k for k in range(1, len(toks)) if toks[k - 1] in "ʃˈˌ" and toks[k] in "eɛiɪy" and "ʃ" in toks[max(0, k - 2):k])
    a = sp[i - 1][1]; b = sp[i][1] + (sp[i][2] - sp[i][1]) // 2
    snd = parselmouth.Sound(w.astype(np.float64), SR); fo = snd.to_formant_burg(time_step=0.0025, max_number_of_formants=5, maximum_formant=5500)
    p = snd.to_pitch(time_step=0.0025, pitch_floor=70)
    ts = [t for t in np.linspace(a / SR, b / SR, 25) if (p.get_value_at_time(t) or 0) > 0]
    if len(ts) < 4: return np.nan, np.nan
    ts = ts[len(ts) // 4: 3 * len(ts) // 4 + 1]
    return np.nanmedian([fo.get_value_at_time(1, t) for t in ts]), np.nanmedian([fo.get_value_at_time(2, t) for t in ts])
CTX = ["ˌeli {}.", "ˌeli {}?", "kˈɐ̃ŋdʊ ˌeli {}, tˈudʊ mˈudow."]
VAR = [("ʃeɡˈow", None, "app: chegou"), ("ʃɛɡˈow", None, "chégou (é)"), ("ʃiɡˈow", None, "chigou (i)"), ("ʃɪɡˈow", None, "ʃɪ"),
       ("ʃeɪɡˈow", {"ɪ": 0.33}, "e + ɪ extracurto"), ("ʃeɪɡˈow", {"ɪ": 0.5}, "e + ɪ ×0,5"), ("ʃˈeɡʊ", None, "chego (ê tônico, ref)"), ("ʃˈɛɡæ", None, "chega/é (é tônico, ref)")]
print(f"{'':26s}" + "".join(f"{c[:16]:>18s}" for c in ["Ele chegou.", "Ele chegou?", "Quando ele chegou,"]) + "   média F1")
for ps, fat, nome in VAR:
    r = []
    for c in CTX:
        q = c.format(ps)
        fa = None
        if fat:
            # posição do ɪ (entre os símbolos do vocabulário)
            pos = [k for k, ch in enumerate([x for x in q if x in VOCAB]) if ch == "ɪ"]
            fa = {pos[0]: fat["ɪ"]}
        r.append(f1(q, fa))
    print(f"{nome:26s}" + "".join(f"{a:8.0f}/{b:<8.0f}  " for a, b in r) + f"  {np.nanmean([a for a, _ in r]):5.0f}")
