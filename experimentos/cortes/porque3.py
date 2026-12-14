import sys; sys.path.insert(0, "/home/claude/cortes")
from tamanho import sint
import numpy as np, parselmouth, exp, re
SR = 24000
CTX = "ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ. "
VOG = set("aeiouɐɛɔæyʊɪAIOWYQɑ")
frs = [l.strip() for l in open("/home/claude/porque/frases.txt")]
def sil(w, sp, i0, i1):
    toks = [c for c, _, _ in sp]
    snd = parselmouth.Sound(w, SR); p = snd.to_pitch_ac(time_step=0.005, pitch_floor=50, pitch_ceiling=400)
    fo = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    out = []
    for i in range(i0, i1):
        if toks[i] in VOG and toks[i-1] not in VOG:
            a, b = sp[i-1][1], (sp[i][1] + sp[i][2]) // 2; ts = np.arange(a/SR, b/SR, 0.005)
            f0 = [x for x in (p.get_value_at_time(t) for t in ts) if x == x and x > 0]
            vz = [t for t in ts if (p.get_value_at_time(t) or 0) > 0]; vz = vz[len(vz)//4:3*len(vz)//4+1] or vz
            F1 = np.nanmedian([fo.get_value_at_time(1, t) for t in vz]) if vz else np.nan
            F2 = np.nanmedian([fo.get_value_at_time(2, t) for t in vz]) if vz else np.nan
            out.append(dict(f0=np.median(f0) if f0 else np.nan, db=20*np.log10(np.sqrt(np.mean(w[a:b]**2))+1e-9), F1=F1, F2=F2))
    return out
def medir(ps):
    toks = [c for c in ps if c in exp.VOCAB]; s = "".join(toks)
    m = re.search(r"p.?o[ɾrχ]? ?k[ˈˌ]?[eiy]", s); i0, i1 = m.start(), m.end()
    curta = len(toks) < 50
    w, sp, _ = sint(ps); r = sil(w, sp, i0, i1)          # tom: frase sozinha (como no app)
    if curta:
        c = len([x for x in CTX if x in exp.VOCAB]); w2, sp2, _ = sint(CTX + ps); r2 = sil(w2, sp2, i0 + c, i1 + c)
        for a, b in zip(r, r2): a["db"], a["F1"], a["F2"] = b["db"], b["F1"], b["F2"]   # sons: com contexto
    a, b = r[0], r[1]
    return 12*np.log2(b["f0"]/a["f0"]), b["db"]-a["db"], b["F1"], b["F2"], curta
if __name__ == "__main__":
    A = open("/home/claude/porque/fon-antes.txt").read().split("\n"); D = open("/home/claude/porque/fon-depois.txt").read().split("\n")
    print(f"{'':64s} {'2ª − 1ª sílaba: tom / volume':>30s}   vogal do que F1/F2")
    for fr, a, d in zip(frs, A, D):
        x = medir(a); y = medir(d)
        print(f"{fr[:62]:62s}{'(curta)' if y[4] else '       '} antes {x[0]:+5.1f} st {x[1]:+5.1f} dB {x[2]:4.0f}/{x[3]:4.0f} | depois {y[0]:+5.1f} st {y[1]:+5.1f} dB {y[2]:4.0f}/{y[3]:4.0f}")
