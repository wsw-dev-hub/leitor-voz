import sys; sys.path.insert(0, "/home/claude/cortes")
import tamanho, tipos, numpy as np, parselmouth, exp, soundfile as sf
SR = 24000
P = ("am_michael", 0.4, 1.15, 0.99)
A = "dʊ ˈowtrʊ, sˌitˈuæ ˌakˌoŋtˌesimˈAŋtʊz i kˌoŋʤisˈõjs ky nˌɐ̃ʊ̃ estˌɐ̃ʊ̃ sˈobi nˌɔsʊ dˌomˈĩnjʊ"
B = "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ."
B2 = "a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ."
def st(w, a, b):
    p = parselmouth.Sound(w[a:b], SR).to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=400); f = p.selected_array["frequency"]; v = 12*np.log2(f[f > 0]/100)
    return 100*2**(np.median(v)/12), np.percentile(v, 90) - np.percentile(v, 10)
def fim(w):
    p = parselmouth.Sound(w, SR).to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=400); f = p.selected_array["frequency"]; idx = np.nonzero(f > 0)[0]
    return min(f[i] for i in idx if i > idx[-1] - 40)
CASOS = [("ponto (2 frases, atual sem a regra)", None), ("vírgula + como (regra atual)", A + ", " + B), ("ponto e vírgula + como", A + "; " + B),
         ("dois-pontos + como", A + ": " + B), ("dois-pontos, sem como", A + ": " + B2), ("ponto e vírgula, sem como", A + "; " + B2)]
for nome, ps in CASOS:
    if ps is None:
        w1 = tamanho.sint(A + ".", None, *P)[0]; w2 = tamanho.sint(B, None, *P)[0]
        m1, f1 = st(w1, 0, len(w1)); m2, f2 = st(w2, 0, len(w2)); lo = fim(w2)
    else:
        w, sp, n = tamanho.sint(ps, None, *P); toks = [c for c, _, _ in sp]
        c = len([x for x in A if x in exp.VOCAB]) + 1; k = sp[c][1]
        m1, f1 = st(w, 0, k); m2, f2 = st(w, k, len(w)); lo = fim(w)
    print(f"{nome:38s} 1ª parte {m1:4.0f} Hz {f1:4.1f} st | 2ª parte {m2:4.0f} Hz {f2:4.1f} st | diferença {abs(12*np.log2(m2/m1)):3.1f} st e {abs(f2-f1):3.1f} st | grave no fim {lo:3.0f} Hz")
