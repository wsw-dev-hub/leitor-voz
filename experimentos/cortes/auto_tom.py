import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth
from porsom import sintetiza, SR
def tom_silabas(ps):
    w, sp = sintetiza(ps, k=1.3, vel=0.9)
    snd = parselmouth.Sound(w.astype(np.float64), SR); p = snd.to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=400)
    it = snd.to_intensity(time_step=0.005)
    f = p.selected_array["frequency"]; med = np.median(f[f > 0])
    out = []
    V = "aeiouɐɛɔæyʊɪWAIOYĩ"
    for i, (c, a, b) in enumerate(sp):
        if c in V and i > 0 and sp[i-1][0] not in V:
            a0, b0 = sp[i-1][1], sp[i][2]  # o som da vogal chega ~1 token antes
            ts = np.arange(a0/SR, b0/SR, 0.005)
            ff = [p.get_value_at_time(t) for t in ts]; ff = [x for x in ff if x == x and x > 0]
            ii = [it.get_value(t) for t in ts]
            out.append(f"{c}:{12*np.log2(np.max(ff)/med) if ff else float('nan'):+.1f}st/{np.nanmax(ii):.0f}dB")
    return " ".join(out)
for ps in ["ˌWtˌodomˈĩnjʊ.", "ˌWtodomˈĩnjʊ.", "ˌWtˌoɾidˈaʤi.", "ˌWtoɾidˈaʤi.", "ˌWtˌokoŋtrˈoli.", "ˌWtokoŋtrˈoli.", "ˌWtˌokˌoɲˌesimˈAŋtʊ.", "ˌWtokˌoɲˌesimˈAŋtʊ."]:
    print(f"{ps:24s} {tom_silabas(ps)}")
