# "expectativas" soando "expéctativas": qualidade da vogal de "pec" (F1/F2), e tom, volume e duração
# de "pec" contra a sílaba forte "ti", no modelo puro com os parâmetros da persona Professor.
# Variantes dos fonemas para ver o que muda; vogais de referência do próprio modelo.
import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, tamanho, soundfile as sf
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s)
CTX = ["az {X} ˌɛɾɐ̃ʊ̃ ˈWtas.", "nˌɐ̃ʊ̃ krˈij {X} sˈobri ʊ xˌezuwtˈadʊ.", "ˌeli fˈalæ dˌe {X} kˌoŋ kˌaɫmæ."]
VAR = [
    ("ˌespektaʧˈivæs", "atual"),
    ("espektaʧˈivæs", "sem acento secundário no es"),
    ("ˌespˌektaʧˈivæs", "acento secundário no pec"),
    ("ˌespek̆taʧˈivæs", "k extracurto"),
    ("ˌespetaʧˈivæs", "sem o k (espetativas)"),
    ("ˌespɪktaʧˈivæs", "vogal reduzida [ɪ]"),
]
def janela(sp, j):
    return max(0, sp[j - 1][1] - 960), sp[j][2] - 960
def medir_vogal(w, a, b):
    s = parselmouth.Sound(w[a:b], SR)
    fo = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    t = fo.xs(); m = len(t) // 2; sel = t[max(0, m - 2): m + 3]
    f1 = np.nanmedian([fo.get_value_at_time(1, x) for x in sel]); f2 = np.nanmedian([fo.get_value_at_time(2, x) for x in sel])
    f = s.to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=400).selected_array["frequency"]; f = f[f > 0]
    tom = 12 * np.log2(np.median(f) / 100) if len(f) else np.nan
    db = 20 * np.log10(np.sqrt(np.mean(w[a:b] ** 2)) + 1e-9)
    return f1, f2, tom, db, (b - a) / SR * 1000
def analisar(ps, alvo):
    ps = N(ps); w, sp, _ = tamanho.sint(ps, None, *P); toks = [c for c, _, _ in sp]; s = "".join(toks)
    i = s.find("".join(c for c in N(alvo) if c in tamanho.exp.VOCAB))
    sub = toks[i:]
    jp = i + sub.index("p") + 1  # vogal depois do p
    while toks[jp] in "ˈˌ": jp += 1
    jt = i + "".join(sub).index("ʧ") + 1  # "i" de "ti"
    while toks[jt] in "ˈˌ": jt += 1
    v = medir_vogal(w, *janela(sp, jp)); t = medir_vogal(w, *janela(sp, jt))
    return w, v, t
res = {}
amostras = []
for fon, nome in VAR:
    vs, ts = [], []
    for c in CTX:
        w, v, t = analisar(c.replace("{X}", fon), fon); vs.append(v); ts.append(t)
        if c is CTX[0]: amostras.append((nome, w))
    vs, ts = np.array(vs), np.array(ts)
    print(f"{nome:30s} vogal de 'pec': F1 {np.nanmean(vs[:,0]):4.0f} F2 {np.nanmean(vs[:,1]):5.0f} Hz | 'pec' − 'ti': tom {np.nanmean(vs[:,2]-ts[:,2]):+5.1f} st, volume {np.nanmean(vs[:,3]-ts[:,3]):+5.1f} dB, duração {np.nanmean(vs[:,4]):3.0f} x {np.nanmean(ts[:,4]):3.0f} ms")
# vogais de referência do mesmo modelo (o e/é tônicos)
REF = [("ê fechado de 'você'", "vosˌˈe ʃeɡˈow.", "vos", 1), ("ê fechado de 'medo'", "ˈeli tˈiɲæ mˈedʊ.", "mˈedʊ", 2), ("é aberto de 'é'", "ˈisʊ ɛ bˈoŋ.", "ɛ", 0), ("é aberto de 'aspecto'", "u ˌaspˈɛktʊ ɛ bˈoŋ.", "aspˈɛktʊ", 4)]
for nome, ps, alvo, k in REF:
    ps = N(ps); w, sp, _ = tamanho.sint(ps, None, *P); toks = [c for c, _, _ in sp]; s = "".join(toks)
    i = s.find("".join(c for c in N(alvo) if c in tamanho.exp.VOCAB)); j = i + k
    if nome.startswith("ê fechado de 'você'"): j = s.find("e", s.find("vos"))
    f1, f2, *_ = medir_vogal(w, *janela(sp, j))
    print(f"{nome:30s} F1 {f1:4.0f} F2 {f2:5.0f} Hz")
sil = np.zeros(int(0.5 * SR))
sf.write("/tmp/expectativas-variantes.wav", np.concatenate([np.concatenate([w / np.max(np.abs(w)) * 0.8, sil]) for _, w in amostras]), SR)
print("variantes:", [n for n, _ in amostras])
