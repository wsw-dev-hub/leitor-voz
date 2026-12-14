import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, soundfile as sf
import porsom, exp
from porsom import SR
def sint(ps, doador=None, peso=0.4, k=1.15, vel=0.99):
    toks = [c for c in ps if c in exp.VOCAB]; ids = [exp.VOCAB[c] for c in toks]; n = len(ids)
    s = exp.VOZES["pm_santa"][n].copy()
    if doador: s[128:] = (1-peso)*s[128:] + peso*exp.VOZES[doador][n][128:]
    m = np.mean([exp.VOZES[r][n] for r in porsom.REF], axis=0); s[128:] = m[128:] + k*(s[128:] - m[128:])
    v = np.full(n + 2, vel, np.float32)
    w, d = porsom.S.run(None, {"input_ids": np.array([[0, *ids, 0]], np.int64), "style": s[None].astype(np.float32), "speed": v})
    w = w.ravel(); d = d.ravel().astype(int); ini = np.concatenate([[0], np.cumsum(d)]) * porsom.Q
    return w, [(c, int(ini[i+1]), int(ini[i+2])) for i, c in enumerate(toks)]
def vogal(ps, marca, doador=None, salvar=None):
    """formantes da vogal final da palavra marcada por 'marca' (índice do 1º token da palavra no texto filtrado)"""
    w, sp = sint(ps, doador)
    if salvar: sf.write(salvar, w, SR)
    toks = [c for c, _, _ in sp]
    # posição: o token vogal final da palavra-alvo = último token antes do espaço/pontuação seguinte a 'marca'
    j = marca
    while j + 1 < len(toks) and toks[j+1] not in " .,?!": j += 1
    a = (sp[j-1][1] + sp[j-1][2]) // 2; b = sp[min(j+1, len(sp)-1)][2] if toks[min(j+1,len(toks)-1)] in ".?!" else sp[j][2]
    snd = parselmouth.Sound(w.astype(np.float64), SR)
    fo = snd.to_formant_burg(time_step=0.0025, max_number_of_formants=5, maximum_formant=5000)
    p = snd.to_pitch(time_step=0.0025, pitch_floor=60)
    ts = [t for t in np.arange(a/SR, b/SR, 0.0025) if (p.get_value_at_time(t) or 0) > 0]
    if len(ts) < 6: return np.nan, np.nan, np.nan, 0
    q = len(ts)
    mid = ts[q//4: 3*q//4 + 1]; fimv = ts[-max(3, q//4):]
    F1 = np.nanmedian([fo.get_value_at_time(1, t) for t in mid]); F2 = np.nanmedian([fo.get_value_at_time(2, t) for t in mid])
    F2f = np.nanmedian([fo.get_value_at_time(2, t) for t in fimv])
    return F1, F2, F2f, (ts[-1]-ts[0])*1000
def idx(ps, palavra):
    f = "".join(c for c in ps if c in exp.VOCAB); return f.index(palavra)
if __name__ == "__main__":
    CTX = ["a lˈuɪz estˌa {}.", "estˌa {} dˈezdi sˈedʊ.", "ˌela ɛ {}?"]
    VAR = sys.argv[1:] or ["lˌiɡˈadæ", "lˌiɡˈadɐ", "lˌiɡˈada", "lˌiɡˈadə", "kˈazæ", "kˈazɐ", "nˈadæ", "vˈidæ", "sidˈaʤi", "lˌiɡˈadʊ"]
    for doa in [None, "am_puck", "am_michael"]:
        print("doador", doa)
        for v in VAR:
            r = []
            for c in CTX:
                ps = c.format(v); r.append(vogal(ps, idx(ps, "".join(ch for ch in v if ch in exp.VOCAB))))
            print(f"  {v:12s}" + "".join(f"  F1 {a:4.0f} F2 {b:4.0f}→{e:4.0f} ({d:3.0f}ms)" for a, b, e, d in r))
