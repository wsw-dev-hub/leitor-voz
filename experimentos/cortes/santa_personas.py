import sys; sys.path.insert(0, "/home/claude/cortes")
import tamanho
import numpy as np, parselmouth, exp, re
SR = 24000
VOG = set("aeiouɐɛɔæyʊɪAIOWYQɑ")
CTX = "ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ. "
PERS = {"Professor de dança": ("am_michael", 0.4, 1.15, 0.99), "Contadora de histórias": ("am_michael", 0.15, 1.3, 0.81), "Locutor de rádio": ("em_santa", 0.45, 1.15, 0.99)}
def S(ps, P): d, w, k, v = P; return tamanho.sint(ps, None, d, w, k, v)
def analise(w):
    snd = parselmouth.Sound(w, SR)
    return snd.to_pitch_ac(time_step=0.005, pitch_floor=50, pitch_ceiling=400), snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
def vogais(w, sp, i0, i1):
    toks = [c for c, _, _ in sp]; p, fo = analise(w); out = []
    for i in range(i0, i1):
        if toks[i] in VOG and toks[i-1] not in VOG:
            a, b = sp[i-1][1], (sp[i][1] + sp[i][2]) // 2; ts = np.arange(a/SR, b/SR, 0.005)
            f0 = [x for x in (p.get_value_at_time(t) for t in ts) if x == x and x > 0]
            vz = [t for t in ts if (p.get_value_at_time(t) or 0) > 0]; vz = vz[len(vz)//4:3*len(vz)//4+1] or vz
            out.append(dict(f0=np.median(f0) if f0 else np.nan, db=20*np.log10(np.sqrt(np.mean(w[a:b]**2))+1e-9),
                            F1=np.nanmedian([fo.get_value_at_time(1, t) for t in vz]) if vz else np.nan))
    return out
def faixa(w, a, b):
    p, fo = analise(w); ii = aa = 0
    for t in np.arange(a/SR, b/SR, 0.005):
        if (p.get_value_at_time(t) or 0) > 0:
            f1, f2 = fo.get_value_at_time(1, t), fo.get_value_at_time(2, t)
            ii += 5 * (f1 < 400 and f2 > 1700); aa += 5 * (f1 > 480 and f2 < 1650)
    return ii, aa
def idx(ps, sub):
    s = "".join(c for c in ps if c in exp.VOCAB); b = "".join(c for c in sub if c in exp.VOCAB); i = s.index(b); return i, i + len(b)
for nome, P in PERS.items():
    r = []
    # 1. "ligada à": som de i / de a entre o d e o "responsabilidade"
    for ps in ["a asˈɐ̃ʊ̃ estˌa lˌiɡˈaʤi ˌaː xˌespˌoŋsˌabˌilidˈaʤi dʊ ˌiŋʤivˈiduʊ.", "a asˈɐ̃ʊ̃ estˌa lˌiɡˈada aː xˌespˌoŋsˌabˌilidˈaʤi dʊ ˌiŋʤivˈiduʊ."]:
        w, sp, _ = S(ps, P); i0, _ = idx(ps, "lˌiɡˈa"); j, _ = idx(ps, "xˌesp"); r.append(faixa(w, sp[i0+5][1], sp[j][1]))
    # 2. "porque": 2ª − 1ª sílaba (tom; volume com contexto, como no app numa frase curta)
    pq = []
    for ps in ["eʊ fuɪ pˈoɾki kˈis.", "eʊ fuɪ poɾkˈe kˈis."]:
        i0, i1 = idx(ps, ps.split(" ")[2]); w, sp, _ = S(ps, P); v = vogais(w, sp, i0, i1)
        c = len([x for x in CTX if x in exp.VOCAB]); w2, sp2, _ = S(CTX + ps, P); v2 = vogais(w2, sp2, i0 + c, i1 + c)
        pq.append((12*np.log2(v[1]["f0"]/v[0]["f0"]), v2[1]["db"] - v2[0]["db"]))
    # 3. "por quê" no fim: volume do quê − por
    pf = []
    for ps in ["nˌɐ̃ʊ̃ sˈA por kˈe.", "nˌɐ̃ʊ̃ sˈA por kˈeˑ.ˑ"]:
        i0, i1 = idx(ps, "por kˈe"); c = len([x for x in CTX if x in exp.VOCAB]); w2, sp2, _ = S(CTX + ps, P); v2 = vogais(w2, sp2, i0 + c, i1 + c)
        pf.append(v2[1]["db"] - v2[0]["db"])
    # 4. frase curta: F1 do "e" de "mesmo" sozinha × com contexto × na frase média
    m = []
    for ps, pre in [("ˌeli ʤˈisi mˈezmʊ.", ""), ("ˌeli ʤˈisi mˈezmʊ.", CTX), ("ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ, ˌeli ʤˈisi mˈezmʊ.", "")]:
        q = pre + ps; i0, i1 = idx(q, "mˈezmʊ") if not pre else (lambda a: (a[0] + 0, a[1]))(idx(q, "ʤˈisi mˈezmʊ")); 
        i0, i1 = [x for x in [idx(q, "mˈezmʊ")]][0] if not pre else (len([x for x in pre if x in exp.VOCAB]) + idx(ps, "mˈezmʊ")[0], len([x for x in pre if x in exp.VOCAB]) + idx(ps, "mˈezmʊ")[1])
        w, sp, _ = S(q, P); m.append(vogais(w, sp, i0, i1)[0]["F1"])
    print(f"{nome}:")
    print(f"   ligada à        som de i {r[0][0]:3d} → {r[1][0]:3d} ms | som de a {r[0][1]:3d} → {r[1][1]:3d} ms")
    print(f"   porque          2ª − 1ª sílaba: {pq[0][0]:+5.1f} st {pq[0][1]:+5.1f} dB → {pq[1][0]:+5.1f} st {pq[1][1]:+5.1f} dB")
    print(f"   por quê (fim)   quê − por: {pf[0]:+5.1f} → {pf[1]:+5.1f} dB")
    print(f"   'mesmo' curta   F1 do e: sozinha {m[0]:4.0f} Hz → com contexto {m[1]:4.0f} Hz (frase média {m[2]:4.0f} Hz)")
