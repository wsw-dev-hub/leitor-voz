# "fixar": o que o [y] de apoio entre o k e o s faz no áudio (modelo puro, parâmetros da persona Professor).
# Mede, entre o "i" de "fi" e o "a" de "xar", os trechos com voz (vogal): sem apoio deve haver só
# os dois ("fi" e "xar"); com apoio aparece um terceiro, a vogal extra ("fi-ki-sar").
import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, tamanho, soundfile as sf
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s)
CTX = ["ɛ prˌesˈizʊ {X} u ol˭jˈar.", "{X} a pˌostˈuɾæ ˌezˈiʒi ˌatAŋsˈɐ̃ʊ̃.", "vosˌe prˌesˈizæ {X} ʊs pˈasʊs."]
VAR = [("fikysˈaɾ", "atual: apoio curto [y]"), ("fiky̆sˈaɾ", "apoio extracurto"), ("fiksˈaɾ", "sem apoio"), ("fikisˈaɾ", "apoio cheio [i] (fi-ki-sar)")]

def trechos_com_voz(w, a, b):
    s = parselmouth.Sound(w[a:b], SR); pt = s.to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=400)
    f = pt.selected_array["frequency"] > 0; seg = []; k = 0
    while k < len(f):
        if f[k]:
            j = k
            while j < len(f) and f[j]: j += 1
            if j - k >= 2: seg.append((k * 5, (j - k) * 5))
            k = j
        else: k += 1
    return seg

def medir(ps, alvo):
    ps = N(ps); alvo = N(alvo)
    w, sp, _ = tamanho.sint(ps, None, *P); s = "".join(c for c, _, _ in sp)
    i = s.find("".join(c for c in alvo if c in tamanho.exp.VOCAB))
    toks = [c for c, _, _ in sp]
    j_f = i; j_s = i + toks[i:].index("s"); j_a = j_s + 2  # f ... s ˈ a
    a = max(0, sp[j_f][1] - 960); b = sp[j_a][2]
    segs = trechos_com_voz(w, a, b)
    # duração do k ao s (do início do token k ao início do s, menos o adiantamento)
    j_k = i + toks[i:].index("k")
    ks = (sp[j_s][1] - sp[j_k][1]) / SR * 1000
    return w, a, b, segs, ks

amostras = []
for fon, nome in VAR:
    linhas = []
    for c in CTX:
        w, a, b, segs, ks = medir(c.replace("{X}", fon), fon)
        linhas.append((segs, ks)); amostras.append((nome, w))
    med_ks = np.mean([x[1] for x in linhas])
    extra = [segs[1][1] if len(segs) >= 3 else 0 for segs, _ in linhas]
    print(f"{nome:30s} k→s {med_ks:4.0f} ms | trechos com voz: " + " ; ".join(str([d for _, d in segs]) for segs, _ in linhas) + f" | vogal extra (ms): {extra}")
sil = np.zeros(int(0.5 * SR))
sf.write("/tmp/fixar-variantes.wav", np.concatenate([np.concatenate([x, sil]) for _, x in amostras]), SR)
