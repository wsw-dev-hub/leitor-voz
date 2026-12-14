# Vogal de apoio curta [y] depois de p/b/k/g/f/v: quanto de vogal ela vira no áudio, por palavra,
# comparado à mesma palavra sem o apoio. Janela: do início da consoante solta ao fim da consoante
# seguinte (menos 40 ms do adiantamento do som). Mede o tempo com voz (vogal) dentro dela.
import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, tamanho
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s)
CTX = ["ˌela dˈisi {X} dˌe nˈovʊ.", "{X} ˈɛ ʊ kˈi ˌela dˈisi."]
PAL = ["fikysˈar", "fˈikysʊ", "tˈakysi", "bˈɔkysi", "tˈɔkysikʊ", "xˌeflˈɛkysʊ", "ˌokysiʒˈenjw", "ˌakysˈilæ", "kˌoŋvikysˈɐ̃ʊ̃",
       "tˈɛkynikæ", "pynˈeʊ", "ˌobyʒeʧˈivʊ", "ˌabysolˈutʊ", "obytˈeɾ", "ˈapytʊ", "opysˈɐ̃ʊ̃", "kapytˈar", "dˈɔɡymæ", "mˌaɡynˈifikʊ", "ˈafytæ"]
def voz(w, a, b):
    pt = parselmouth.Sound(w[a:b], SR).to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=400)
    return int((pt.selected_array["frequency"] > 0).sum()) * 5
def janela(ps):
    ps = N(ps); w, sp, _ = tamanho.sint(ps, None, *P); toks = [c for c, _, _ in sp]
    k = toks.index("y"); c = k + 1
    while toks[c] in "ˈˌ": c += 1
    return w, sp, k, c
res = []
for p in PAL:
    com, sem = [], []
    for ctx in CTX:
        x = ctx.replace("{X}", p)
        w, sp, k, c = janela(x)
        com.append(voz(w, sp[k - 1][1] - 960, sp[c][2] - 960))
        y = x.replace("y", "", 1)
        w2, sp2, _, _ = janela(x.replace("y", "§", 1).replace("§", "y")) if False else (None, None, None, None)
        w2, sp2, _ = tamanho.sint(N(y), None, *P); t2 = [q for q, _, _ in sp2]
        k2 = k - 1; c2 = c - 1
        sem.append(voz(w2, sp2[k2][1] - 960, sp2[c2][2] - 960))
    res.append((p, np.mean(com), np.mean(sem)))
    tonica = p.index("ˈ"); antes = p.index("y") < tonica
    print(f"{p:16s} {'antes' if antes else 'depois'} da tônica   com apoio {np.mean(com):4.0f} ms de voz   sem {np.mean(sem):4.0f} ms   vogal extra ≈ {np.mean(com)-np.mean(sem):4.0f} ms")
