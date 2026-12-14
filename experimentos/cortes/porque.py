import sys; sys.path.insert(0, "/home/claude/cortes")
from tamanho import sint
import numpy as np, parselmouth
SR = 24000
VOG = set("aeiouɐɛɔæyʊɪAIOWYQɑ")
def silabas(ps, palavra):
    w, sp, n = sint(ps); toks = [c for c, _, _ in sp]; s = "".join(toks)
    base = "".join(c for c in palavra); i0 = s.index(base); i1 = i0 + len(base)
    snd = parselmouth.Sound(w, SR); p = snd.to_pitch_ac(time_step=0.005, pitch_floor=50, pitch_ceiling=400)
    fo = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    out = []
    for i in range(i0, i1):
        if toks[i] in VOG and toks[i-1] not in VOG:
            a, b = sp[i-1][1], (sp[i][1] + sp[i][2]) // 2
            ts = np.arange(a/SR, b/SR, 0.005)
            f0 = [p.get_value_at_time(t) for t in ts]; f0 = [x for x in f0 if x == x and x > 0]
            vz = [t for t in ts if (p.get_value_at_time(t) or 0) > 0]; vz = vz[len(vz)//4:3*len(vz)//4+1] or vz
            F1 = np.nanmedian([fo.get_value_at_time(1, t) for t in vz]) if vz else np.nan
            F2 = np.nanmedian([fo.get_value_at_time(2, t) for t in vz]) if vz else np.nan
            rms = 20*np.log10(np.sqrt(np.mean(w[a:b]**2)) + 1e-9)
            out.append(dict(v=toks[i], dur=(b-a)/SR*1000, f0=np.median(f0) if f0 else np.nan, F1=F1, F2=F2, db=rms))
    return out
if __name__ == "__main__":
    CTX = [("meio", "ˌeli saˈiʊ {} estˌavæ kˌɐ̃ŋsˈadʊ."), ("antes do fim", "eʊ fuɪ {} kˈis."), ("começo", "{} eʊ kˈis.")]
    for nome, var in [("atual pˈoɾki", "pˈoɾki"), ("poɾkˈe", "poɾkˈe"), ("poɾkˌe", "poɾkˌe"), ("puɾkˈe", "puɾkˈe")]:
        print(nome)
        for cn, c in CTX:
            ps = c.format(var); r = silabas(ps, var)
            if len(r) < 2: print("   ", cn, r); continue
            a, b = r[0], r[1]
            forte = "1ª (POR-que)" if (a["dur"] > b["dur"]) + (a["f0"] > b["f0"]) + (a["db"] > b["db"]) >= 2 else "2ª (por-QUE)"
            print(f"   {cn:12s} 1ª '{a['v']}' {a['dur']:3.0f} ms {a['f0']:4.0f} Hz {a['db']:5.1f} dB F1 {a['F1']:4.0f} | 2ª '{b['v']}' {b['dur']:3.0f} ms {b['f0']:4.0f} Hz {b['db']:5.1f} dB F1 {b['F1']:4.0f} F2 {b['F2']:4.0f} → sílaba mais forte: {forte}")
