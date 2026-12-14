import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, soundfile as sf
import porsom, exp
SR = porsom.SR
def sint(ps, doador="am_michael", peso=0.4, k=1.15, vel=0.99):
    # "ˑ" depois de um som = +50% (como no app)
    toks = []; fat = {}
    for c in ps:
        if c in exp.VOCAB: toks.append(c)
        elif c == "ˑ": fat[len(toks)-1] = fat.get(len(toks)-1, 1) * 1.5
        elif c == "\u02F8": fat[len(toks)-1] = fat.get(len(toks)-1, 1) * 2
        elif c == "\u0306": fat[len(toks)-1] = fat.get(len(toks)-1, 1) * 0.33
        elif c == "\u02D7": fat[len(toks)-1] = fat.get(len(toks)-1, 1) * 0.5
    ids = [exp.VOCAB[c] for c in toks]; n = len(ids)
    s = exp.VOZES["pm_santa"][n].copy()
    if doador: s[128:] = (1-peso)*s[128:] + peso*exp.VOZES[doador][n][128:]
    m = np.mean([exp.VOZES[r][n] for r in porsom.REF], axis=0); s[128:] = m[128:] + k*(s[128:] - m[128:])
    v = np.full(n + 2, vel, np.float32)
    for i, f in fat.items(): v[i+1] = vel / f
    w, d = porsom.S.run(None, {"input_ids": np.array([[0, *ids, 0]], np.int64), "style": s[None].astype(np.float32), "speed": v})
    w = w.ravel(); d = d.ravel().astype(int); ini = np.concatenate([[0], np.cumsum(d)]) * porsom.Q
    return w, [(c, int(ini[i+1]), int(ini[i+2])) for i, c in enumerate(toks)]
def medir(ps, alvo, doador="am_michael"):
    w, sp = sint(ps, doador); toks = [c for c, _, _ in sp]
    s = "".join(toks); base = "".join(c for c in alvo if c in exp.VOCAB); i0 = s.index(base); j = i0 + len(base) - 1
    while toks[j] not in "aæɐ": j -= 1
    # som da vogal: do meio do símbolo anterior ao fim do símbolo seguinte (pontuação) ou do próprio
    a = (sp[j-1][1] + sp[j-1][2]) // 2; b = sp[j+1][2] if j + 1 < len(sp) and toks[j+1] in ".?!" else sp[j][2]
    snd = parselmouth.Sound(w.astype(np.float64), SR)
    fo = snd.to_formant_burg(time_step=0.0025, max_number_of_formants=5, maximum_formant=5000)
    p = snd.to_pitch_ac(time_step=0.0025, pitch_floor=50, pitch_ceiling=400)
    ts = [t for t in np.arange(a/SR, b/SR, 0.0025) if (p.get_value_at_time(t) or 0) > 0]
    if len(ts) < 6: return np.nan, np.nan, 0, np.nan
    q = len(ts); mid = ts[q//5: 4*q//5 + 1]
    F1 = np.nanmedian([fo.get_value_at_time(1, t) for t in mid]); F2 = np.nanmedian([fo.get_value_at_time(2, t) for t in mid])
    f0 = np.nanmedian([p.get_value_at_time(t) for t in mid])
    return F1, F2, (ts[-1]-ts[0])*1000, f0
CTX = ["a lˈuɪz estˌa {}.", "estˌa {} dˈezdi sˈedʊ.", "ˌela ɛ {}?"]
if __name__ == "__main__":
    pal = [("lˌiɡˈad", "ligada"), ("tˌomˈad", "tomada"), ("nˈad", "nada"), ("vˈid", "vida"), ("lˈat", "lata"), ("ʃˌeɡˈad", "chegada")]
    fins = [("æ", "atual æ"), ("a", "a"), ("æˑ", "æ +50%"), ("aˑ", "a +50%")]
    for raiz, nome in pal:
        for fim, rot in fins:
            r = [medir(c.format(raiz + fim), raiz + fim) for c in CTX]
            print(f"{nome:8s} {rot:8s}" + "".join(f" | F1 {a:4.0f} F2 {b:4.0f} {d:3.0f}ms {f:3.0f}Hz" for a, b, d, f in r))
    print("referências da mesma voz:")
    for ps, alvo, nome in [("ˈela fˈɔɪ ˈatˈa.", "ˈatˈa", "á tônico"), ("ˈela vˈiw a kˈazæ.", "kˈazæ", "casa")]:
        print(nome, medir(ps, alvo))
