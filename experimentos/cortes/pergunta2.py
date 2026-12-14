import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth
from porsom import sintetiza, SR
def curva(ps):
    w, sp = sintetiza(ps, k=1.3, vel=0.9)
    snd = parselmouth.Sound(w.astype(np.float64), SR); p = snd.to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=450)
    f = p.selected_array["frequency"]; v = f[f > 0]; med = np.median(v)
    t0 = max(0, len(f) - 80); cur = []
    for k in range(t0, len(f), 5):
        q = f[k:k+5]; q = q[q > 0]; cur.append(f"{12*np.log2(np.mean(q)/med):+.0f}" if len(q) else "·")
    vv = f[t0:][f[t0:] > 0]
    return 12*np.log2(np.max(vv[-25:])/med), 12*np.log2(np.mean(vv[-6:])/med), " ".join(cur)
CASOS = {
 "chegou": ["ˈeli ʃeɡˈow?", "ˈeli ʃeɡˈow,", "ˈeli ʃeɡˈow—", "ˈeli ʃeɡˈow…", "ˈeli ʃeɡˈow:", "ˈeli ʃeɡˈow;", "ˈeli ʃeɡˈow", "ˈeli ʃeɡˈow,?"],
 "música": ["voʃˈe ɡˈɔstæ ʤi mˈuzikæ?", "voʃˈe ɡˈɔstæ ʤi mˈuzikæ,", "voʃˈe ɡˈɔstæ ʤi mˈuzikæ—", "voʃˈe ɡˈɔstæ ʤi mˈuzikæ…", "voʃˈe ɡˈɔstæ ʤi mˈuzikæ"],
 "amanhã": ["vosˈe vˈaj a pɾˈajæ ˌamɐɲˈɐ̃?", "vosˈe vˈaj a pɾˈajæ ˌamɐɲˈɐ̃,", "vosˈe vˈaj a pɾˈajæ ˌamɐɲˈɐ̃—", "vosˈe vˈaj a pɾˈajæ ˌamɐɲˈɐ̃…"],
}
for nome, lst in CASOS.items():
    for ps in lst:
        pico, fim, c = curva(ps)
        print(f"{ps:34s} pico {pico:+5.1f} fim {fim:+5.1f} | {c}")
    print()
