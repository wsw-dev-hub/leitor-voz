import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth
from porsom import sintetiza, SR
def vogais(ps):
    """separa as duas vogais pelo fechamento do g (mínimo de intensidade entre elas) e mede F1/F2 no miolo de cada"""
    w, sp = sintetiza(ps, k=1.3, vel=0.9)
    toks = [c for c, _, _ in sp]
    i = [k for k, c in enumerate(toks) if c == "ʃ"][-1]
    a = sp[i][1]; b = min(len(w), sp[-1][2])
    y = w[a:b]; snd = parselmouth.Sound(y.astype(np.float64), SR)
    p = snd.to_pitch(time_step=0.005, pitch_floor=70); it = snd.to_intensity(time_step=0.005, minimum_pitch=70)
    fo = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5500)
    ts = np.arange(0.01, snd.duration - 0.01, 0.005)
    vz = np.array([(p.get_value_at_time(t) or 0) > 0 for t in ts]); I = np.array([it.get_value(t) for t in ts])
    idx = np.nonzero(vz)[0]
    if len(idx) < 10: return "sem voz"
    seg = idx[0], idx[-1]
    # g: mínimo de intensidade no meio do trecho vozeado
    m0 = seg[0] + (seg[1]-seg[0])//4; m1 = seg[0] + 3*(seg[1]-seg[0])//4
    g = m0 + int(np.argmin(I[m0:m1]))
    def mede(lo, hi):
        lo, hi = lo + (hi-lo)//4, hi - (hi-lo)//4
        F1 = [fo.get_value_at_time(1, ts[k]) for k in range(lo, hi) if vz[k]]; F2 = [fo.get_value_at_time(2, ts[k]) for k in range(lo, hi) if vz[k]]
        return np.nanmedian(F1), np.nanmedian(F2)
    v1 = mede(seg[0], g - 4); v2 = mede(g + 4, seg[0] + int(0.6*(seg[1]-seg[0])) + (seg[1]-g)//2)
    return f"1ª vogal F1 {v1[0]:3.0f} F2 {v1[1]:4.0f} | 2ª vogal F1 {v2[0]:3.0f} F2 {v2[1]:4.0f}"
CASOS = [("ʃeɡˈow.", "app: chegou"), ("ʃɛɡˈow.", "ché-gou (é aberto)"), ("ʃeɡˈɔw.", "che-góu (ó aberto)"), ("ʃeɡˈo.", "che-gô (ô fechado)"), ("ʃeɡˈɔ.", "che-gó"), ("ʃeɡˈou.", "che-gôu (glide u cheio)"),
         ("ʃeɡˈoʊ.", "che-gôʊ"), ("ʃeɡˈO.", "che-g O (fusão oʊ)")]
for ctx in ["{}", "ˌeli {}", "ˌeli {}?"]:
    for ps, nome in CASOS:
        q = ctx.format(ps[:-1]) + ("" if ctx.endswith("?") else ".")
        print(f"{q:22s} {nome:26s} {vogais(q)}")
    print()
