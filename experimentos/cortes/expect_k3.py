# Força da soltura do k: entre o fim da vogal de "pe" e a explosão do t, o maior pico no agudo
# (>1,5 kHz, quadros de 2 ms) acima do fundo do silêncio. 0 dB = k preso (só o silêncio: "expe-tativas").
import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, tamanho, librosa, soundfile as sf, tipos
from scipy.signal import butter, sosfilt
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s); H = 120
sos = butter(4, 1500, "highpass", fs=SR, output="sos")
def soltura(x):
    y = sosfilt(sos, x); h = 48
    alto = np.array([10 * np.log10(np.mean(y[i:i + h] ** 2) + 1e-12) for i in range(0, len(y) - h, h)])
    tot = np.array([10 * np.log10(np.mean(x[i:i + h] ** 2) + 1e-12) for i in range(0, len(x) - h, h)])
    ref = tot.max(); mudo = np.where(tot < ref - 30)[0]
    if len(mudo) < 5: return 0.0, 0
    a = mudo[0]
    # explosão do t: a maior subida no agudo do fim do silêncio até 30 ms depois
    fim = min(len(alto) - 1, mudo[-1] + 15)
    sub = [alto[i] - alto[i - 2] for i in range(a + 2, fim)]
    t = a + 2 + int(np.argmax(sub))
    fundo = np.percentile(alto[a:t], 20) if t - a > 4 else alto[a]
    janela = alto[a + 2: max(a + 3, t - 4)]  # antes do t, sem encostar nele
    return float(janela.max() - fundo) if len(janela) else 0.0, (t - a) * 2
FRASES = ["az {X} ˌɛɾɐ̃ʊ̃ ˈWtas, dˌi kˌada xˌezuwtˈadʊ.", "nˌɐ̃ʊ̃ krˈij {X} sˈobri ʊ xˌezuwtˈadʊ, ˌɛɾɐ̃ʊ̃ sˈo {X}."]
VAR = [("hoje", "ˌespektaʧˈivæs"), ("[ɪ]", "ˌespɪktaʧˈivæs"), ("acento secundário", "ˌespˌektaʧˈivæs"),
       ("[ɪ] + k 50% mais longo", "ˌespɪkˑtaʧˈivæs"), ("acento secundário + [ɪ]", "ˌespˌɪktaʧˈivæs"),
       ("acento sec. + [ɪ] + k longo", "ˌespˌɪkˑtaʧˈivæs"), ("[ɪ] + k dobrado", "ˌespɪk˸taʧˈivæs"), ("sem o c (controle)", "ˌespetaʧˈivæs")]
def sons(sp):
    toks = [c for c, _, _ in sp]; ss = [(c, t) for t, c in enumerate(toks) if c not in "ˈˌ"]; return ss, "".join(c for c, _ in ss)
def jan(sp, ss, s, ini):
    jv = ss[ini + 3][1]; ja = ss[s.find("a", ini + 4)][1]
    return (sp[jv][1] + sp[jv][2]) // 2 - 960, sp[ja][1] - 960 + 480
print(f"{'':28s} soltura do k   do fim da vogal à explosão do t")
for nome, fon in VAR:
    r = []
    for fr in FRASES:
        w, sp, _ = tamanho.sint(N(fr.replace("{X}", fon)), None, *P); ss, s = sons(sp); ini = s.find(N("esp"))
        while ini >= 0:
            a, b = jan(sp, ss, s, ini); r.append(soltura(w[a:b])); ini = s.find(N("esp"), ini + 3)
    print(f"{nome:28s} {np.mean([q[0] for q in r]):5.1f} dB  ({', '.join(f'{q[0]:.0f}' for q in r)})   {np.mean([q[1] for q in r]):3.0f} ms")
CASOS = {10: "az ˌespektaʧˈivæz ˌɛɾɐ̃ʊ̃ ˈWtas.", 11: "nˌɐ̃ʊ̃ krˈij ˌespektaʧˈivæs sˈobri ʊ xˌezuwtˈadʊ."}
def mf(y): return librosa.feature.mfcc(y=y.astype(np.float32), sr=SR, n_mfcc=20, hop_length=H, n_fft=1024)
print("\nGravadas (Santa no app; Phonon como referência do Brasil)")
for v in ["santa", "davi", "igor", "kaua", "vitor", "otavio", "marcelo"]:
    r = []
    for k, ps in CASOS.items():
        w, sp, _ = tamanho.sint(N(ps), None, *P); g = tipos.segmentos(w, gap=0.3); off = g[0][0]; wm = w[off:g[-1][1]]
        ss, s = sons(sp); a, b = jan(sp, ss, s, s.find(N("esp")))
        x, _ = sf.read(f"/home/claude/ab-vozes/f{k}-{v}.wav"); ga = tipos.segmentos(x, gap=0.3); ya = x[ga[0][0]:ga[-1][1]]
        _, wp = librosa.sequence.dtw(mf(wm), mf(ya)); wp = wp[::-1]; mapa = np.interp(np.arange(mf(wm).shape[1]), wp[:, 0], wp[:, 1])
        A = int(mapa[(a - off) // H]) * H; B = int(mapa[min((b - off) // H, len(mapa) - 1)]) * H
        r.append(soltura(ya[A:B + 2400]))
    print(f"{v:28s} {np.mean([q[0] for q in r]):5.1f} dB  ({', '.join(f'{q[0]:.0f}' for q in r)})   {np.mean([q[1] for q in r]):3.0f} ms")
