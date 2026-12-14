# Dentro do trecho mudo entre "pe" e "ta": existe a explosão do k (antes da do t)?
# Mede a energia acima de 1,5 kHz em quadros de 2 ms: fim da vogal -> silêncio -> explosão do k? -> explosão do t -> "a".
import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, tamanho
from scipy.signal import butter, sosfilt
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s)
exec(open("/home/claude/cortes/expect_k.py").read().split("def explosoes")[0].split("sos = ")[0].split("VAR = ")[1].join(["VAR = ", ""]) if False else "")
FRASES = ["az {X} ˌɛɾɐ̃ʊ̃ ˈWtas, dˌi kˌada xˌezuwtˈadʊ.", "nˌɐ̃ʊ̃ krˈij {X} sˈobri ʊ xˌezuwtˈadʊ, ˌɛɾɐ̃ʊ̃ sˈo {X}."]
VAR = [("hoje", "ˌespektaʧˈivæs"), ("[ɪ]", "ˌespɪktaʧˈivæs"), ("acento secundário", "ˌespˌektaʧˈivæs"),
       ("[ɪ] + k 50% mais longo", "ˌespɪkˑtaʧˈivæs"), ("acento secundário + [ɪ]", "ˌespˌɪktaʧˈivæs"),
       ("acento sec. + [ɪ] + k longo", "ˌespˌɪkˑtaʧˈivæs"), ("sem o c (controle)", "ˌespetaʧˈivæs")]
sos = butter(4, 1500, "highpass", fs=SR, output="sos")
def estrutura(x):
    y = sosfilt(sos, x); h = 48
    alto = np.array([10 * np.log10(np.mean(y[i:i + h] ** 2) + 1e-12) for i in range(0, len(y) - h, h)])
    tot = np.array([10 * np.log10(np.mean(x[i:i + h] ** 2) + 1e-12) for i in range(0, len(x) - h, h)])
    ref = tot.max()
    mudo = tot < ref - 30
    # maior trecho mudo (fechamento), depois as explosões: picos no agudo dentro do mudo e logo depois
    k = 0; best = (0, 0)
    while k < len(mudo):
        if mudo[k]:
            j = k
            while j < len(mudo) and mudo[j]: j += 1
            if j - k > best[1] - best[0]: best = (k, j)
            k = j
        else: k += 1
    a, b = best
    # explosões: subidas >= 12 dB no agudo em 4 ms, de a até b+15 (o t solta no fim do mudo)
    ex = [i for i in range(max(a, 2), min(len(alto), b + 15)) if alto[i] - alto[i - 2] >= 12]
    grupos = []
    for i in ex:
        if not grupos or i - grupos[-1][-1] > 3: grupos.append([i])
        else: grupos[-1].append(i)
    picos = [(g[0] - a) * 2 for g in grupos]
    forca = [round(float(alto[g[0]:g[0] + 3].max() - ref), 1) for g in grupos]
    return (b - a) * 2, picos, forca
for nome, fon in VAR:
    print(nome)
    for fr in FRASES:
        w, sp, _ = tamanho.sint(N(fr.replace("{X}", fon)), None, *P)
        toks = [c for c, _, _ in sp]; ss = [(c, t) for t, c in enumerate(toks) if c not in "ˈˌ"]; s = "".join(c for c, _ in ss)
        ini = s.find(N("esp"))
        while ini >= 0:
            jv = ss[ini + 3][1]; ja = ss[s.find("a", ini + 4)][1]
            a = (sp[jv][1] + sp[jv][2]) // 2 - 960; b = sp[ja][1] - 960 + 480
            mud, picos, forca = estrutura(w[a:b])
            print(f"   mudo {mud:3d} ms   explosões a {picos} ms do começo do mudo, força {forca} dB do pico")
            ini = s.find(N("esp"), ini + 3)
