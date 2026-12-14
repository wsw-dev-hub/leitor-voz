import sys; sys.path.insert(0, "/home/claude/cortes")
from estilo import sintetiza, ESTILOS, exp
import numpy as np, parselmouth
CARR = [("ʊ ˈomeɪŋ ˈɛɾæ ", " i kˈalmʊ."), ("ˈeli dʒˈisi ", " aɡˈɔɾæ."), ("ʊ fˌilˈɔzofʊ ", " ˌAŋsinˈavæ.")]
def f1_trecho(w, a, b, sr=24000):
    c = (a + b) // 2; h = max((b - a) // 2, int(0.035 * sr))
    x = w[max(0, c - h): c + h].astype(np.float64)
    s = parselmouth.Sound(x, sampling_frequency=sr)
    f = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000, window_length=0.025)
    p = s.to_pitch(time_step=0.005, pitch_floor=75, pitch_ceiling=300)
    meio = (b - a) / 2 / sr; t0 = h / sr - meio * 0.6; t1 = h / sr + meio * 0.6
    v = [(f.get_value_at_time(1, t), f.get_value_at_time(2, t)) for t in np.arange(t0, t1, 0.005) if p.get_value_at_time(t) == p.get_value_at_time(t)]
    v = [x for x in v if x[0] == x[0]]
    return (np.median([x[0] for x in v]), np.median([x[1] for x in v])) if v else (np.nan, np.nan)
def vogal(ps, k_char, occ=0, estilos=("laboratório (Santa madura)", "Professor de dança"), fat=None):
    toks = [c for c in ps if c in exp.VOCAB]; k = [i for i, c in enumerate(toks) if c == k_char][occ]
    j = k
    while j + 1 < len(toks) and toks[j + 1] in "̃ɪ": j += 1   # inclui til e semivogal curta
    R = []
    for nome in estilos:
        for pre, pos in CARR:
            npre = len([c for c in pre if c in exp.VOCAB])
            w, s = sintetiza(pre + ps + pos, fat={npre + i: v for i, v in (fat or {}).items()}, **ESTILOS[nome])
            # o som de cada entrada sai ~1 entrada antes (visto no Praat): a vogal marcada com ˈ/ˌ
            # aparece durante a própria marca; sem marca, durante a consoante anterior
            R.append(f1_trecho(w, s[npre + k - 1][1] - 240, s[npre + k][1] + 240))
    r = np.array(R); return np.nanmean(r[:, 0]), np.nanmean(r[:, 1])
