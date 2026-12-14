# "expectativas" no áudio gravado no laboratório (Santa e vozes do Phonon): volume, tom e duração de
# cada sílaba (es-pec-ta-ti-vas). A réplica do modelo dá a posição dos sons; o alinhamento (DTW, por
# MFCC) leva as fronteiras para cada gravação.
import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, librosa, tipos, tamanho
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); H = 120; N = lambda s: unicodedata.normalize("NFD", s)
D = "/home/claude/ab-vozes"
CASOS = {10: "az ˌespektaʧˈivæz ˌɛɾɐ̃ʊ̃ ˈWtas.", 11: "nˌɐ̃ʊ̃ krˈij ˌespektaʧˈivæs sˈobri ʊ xˌezuwtˈadʊ."}
SIL = [("es", "es"), ("pec", "pek"), ("ta", "ta"), ("ti", "ʧi"), ("vas", "væ")]
VOZES = ["santa", "davi", "igor", "kaua", "vitor", "otavio", "marcelo"]
def mfcc(y): return librosa.feature.mfcc(y=y.astype(np.float32), sr=SR, n_mfcc=20, hop_length=H, n_fft=1024)
def trilha(y):
    s = parselmouth.Sound(y, SR); f = s.to_pitch_cc(time_step=H / SR, pitch_floor=60, pitch_ceiling=400).selected_array["frequency"]
    e = np.array([np.sqrt(np.mean(y[i:i + 240] ** 2)) + 1e-9 for i in range(0, len(y), H)])
    return np.where(f > 0, 12 * np.log2(np.maximum(f, 1) / 100), np.nan), 20 * np.log10(e)
res = {v: [] for v in VOZES}
for k, ps in CASOS.items():
    w, sp, _ = tamanho.sint(N(ps), None, *P); g = tipos.segmentos(w, gap=0.3); off = g[0][0]; wm = w[off:g[-1][1]]
    toks = [c for c, _, _ in sp]
    # sons sem as marcas de acento, com o índice do token de cada um
    sons = [(c, t) for t, c in enumerate(toks) if c not in "ˈˌ"]; s = "".join(c for c, _ in sons)
    i0 = s.find(N("espektaʧ"))
    # início de cada sílaba (token), menos o adiantamento de ~1 som do modelo
    pos = []; j = i0
    for _, pad in SIL:
        j = s.find(N(pad), j); pos.append(sons[j][1]); j += len(N(pad))
    fim_pal = sons[s.find("æ", j - 2) + 2][1]
    bordas = [sp[p][1] - off - 960 for p in pos] + [sp[fim_pal][1] - off - 960]
    Mm = mfcc(wm)
    for v in VOZES:
        x, sr = sf.read(f"{D}/f{k}-{v}.wav"); ga = tipos.segmentos(x, gap=0.3); ya = x[ga[0][0]:ga[-1][1]]
        _, wp = librosa.sequence.dtw(Mm, mfcc(ya)); wp = wp[::-1]
        mapa = np.interp(np.arange(Mm.shape[1]), wp[:, 0], wp[:, 1])
        b = [int(mapa[min(max(0, q) // H, len(mapa) - 1)]) for q in bordas]
        st, db = trilha(ya)
        linha = []
        n = min(len(db), len(st))
        for a, c in zip(b[:-1], b[1:]):
            a = min(a, n - 3); c = min(max(c, a + 2), n)
            linha.append((np.nanmax(db[a:c]), np.nanmedian(st[a:c]) if np.any(~np.isnan(st[a:c])) else np.nan, (c - a) * H / SR * 1000))
        res[v].append(np.array(linha))
print("Diferença de 'pec' para a sílaba forte 'ti' (média das 2 frases); e de 'pec' para 'ta'")
print(f"{'voz':8s} {'volume pec−ti':>14s} {'tom pec−ti':>11s} {'dur pec/ti':>11s} {'volume pec−ta':>14s}   volumes es/pec/ta/ti/vas (dB do pico)")
for v in VOZES:
    r = np.mean(res[v], axis=0)
    vol = r[:, 0] - r[:, 0].max()
    print(f"{v:8s} {r[1,0]-r[3,0]:+11.1f} dB {r[1,1]-r[3,1]:+8.1f} st {r[1,2]/r[3,2]:9.2f}   {r[1,0]-r[2,0]:+11.1f} dB   " + " / ".join(f"{q:+.1f}" for q in vol))

# ---- qualidade da vogal de "pec": F1 comparado com um é aberto ("eram") e um e fechado ("resultado")
def f1_no_meio(y, a, b):
    s = parselmouth.Sound(y[a * H: b * H], SR); fo = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    t = fo.xs(); m = len(t) // 2; sel = t[max(0, m - 2): m + 3]
    return np.nanmedian([fo.get_value_at_time(1, q) for q in sel]), np.nanmedian([fo.get_value_at_time(2, q) for q in sel])
REFS = {10: [("pec", "pek", 1), ("é de eram", "ɛɾɐ", 0)], 11: [("pec", "pek", 1), ("e de resultado", "xez", 1)]}
f1s = {v: {} for v in VOZES}
for k, ps in CASOS.items():
    w, sp, _ = tamanho.sint(N(ps), None, *P); g = tipos.segmentos(w, gap=0.3); off = g[0][0]; wm = w[off:g[-1][1]]
    toks = [c for c, _, _ in sp]; sons = [(c, t) for t, c in enumerate(toks) if c not in "ˈˌ"]; s = "".join(c for c, _ in sons)
    jan = {}
    for nome, pad, d in REFS[k]:
        t = sons[s.find(N(pad)) + d][1]
        jan[nome] = (max(0, sp[t - 1][1] - off - 960), sp[t][2] - off - 960)
    Mm = mfcc(wm)
    for v in VOZES:
        x, sr = sf.read(f"{D}/f{k}-{v}.wav"); ga = tipos.segmentos(x, gap=0.3); ya = x[ga[0][0]:ga[-1][1]]
        _, wp = librosa.sequence.dtw(Mm, mfcc(ya)); wp = wp[::-1]; mapa = np.interp(np.arange(Mm.shape[1]), wp[:, 0], wp[:, 1])
        for nome, (a, b) in jan.items():
            A = int(mapa[min(a // H, len(mapa) - 1)]); B = int(mapa[min(b // H, len(mapa) - 1)])
            f1s[v].setdefault(nome, []).append(f1_no_meio(ya, A, max(B, A + 4)))
print("\nF1/F2 (Hz) da vogal de 'pec' x é aberto de 'eram' x e fechado de 'resultado'; posição 0 = fechado, 1 = aberto")
for v in VOZES:
    pec = np.nanmean([q[0] for q in f1s[v]["pec"]]); ab = f1s[v]["é de eram"][0][0]; fe = f1s[v]["e de resultado"][0][0]
    print(f"{v:8s} pec {pec:4.0f}  é {ab:4.0f}  e {fe:4.0f}   posição {(pec - fe) / (ab - fe):+.2f}")
