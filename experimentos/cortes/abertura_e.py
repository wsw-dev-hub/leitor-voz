import sys; sys.path.insert(0, "/home/claude/cortes")
from estilo import sintetiza, ESTILOS, exp
import numpy as np, parselmouth
CARR = [("a ", " ˌɛɾæ ɡrˈɐ̃ŋʤi."), ("ʊ ˈomeɪŋ ˈɛɾæ ", " i kˈalmʊ."), ("ˈeli dʒˈisi ", " aɡˈɔɾæ.")]
def trecho(w, a, b):
    snd = parselmouth.Sound(w[a:b].astype(np.float64), sampling_frequency=24000)
    f = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000); p = snd.to_pitch(time_step=0.005, pitch_floor=75, pitch_ceiling=300)
    v = [(f.get_value_at_time(1, t), f.get_value_at_time(2, t)) for t in np.arange(0.0125, snd.duration - 0.0125, 0.005) if p.get_value_at_time(t) == p.get_value_at_time(t)]
    v = np.array([x for x in v if x[0] == x[0] and x[1] > 1300 and x[0] < 900])
    return v
def medir(ps, ini, fim, estilos, fat=None):
    """ini/fim: índices de token (na palavra) do começo da consoante antes da vogal e da consoante depois.
    Devolve (F1 máximo no ataque, F2 nesse ponto, F1 médio, F2 médio) — média nas frases e personas"""
    R = []
    for nome in estilos:
        for pre, pos in CARR:
            npre = len([c for c in pre if c in exp.VOCAB])
            w, s = sintetiza(pre + ps + pos, fat={npre + i: v for i, v in (fat or {}).items()}, **ESTILOS[nome])
            v = trecho(w, s[npre + ini][1], s[npre + fim][1])
            if len(v) < 2: continue
            k = int(np.argmax(v[:, 0])); R.append((v[k, 0], v[k, 1], v[:, 0].mean(), v[:, 1].mean()))
    return np.mean(R, axis=0)
