# "expe-tativas": o "c" (k) some? Entre a vogal de "pe" e o "a" de "ta" conta as explosões (k e t)
# e o silêncio; mede também a abertura do "e" (0 = e fechado de "resultado", 1 = é aberto de "eram").
# Variantes dos fonemas na réplica do modelo (parâmetros da persona Professor) e, como referência,
# as gravações das vozes do Phonon (posição levada pela réplica com DTW).
import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, librosa, soundfile as sf, tipos, tamanho
from scipy.signal import butter, sosfilt
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s); H = 120
FRASES = ["az {X} ˌɛɾɐ̃ʊ̃ ˈWtas, dˌi kˌada xˌezuwtˈadʊ.", "nˌɐ̃ʊ̃ krˈij {X} sˈobri ʊ xˌezuwtˈadʊ, ˌɛɾɐ̃ʊ̃ sˈo {X}."]
VAR = [("hoje", "ˌespektaʧˈivæs"), ("[ɪ]", "ˌespɪktaʧˈivæs"), ("acento secundário", "ˌespˌektaʧˈivæs"),
       ("[ɪ] + k 50% mais longo", "ˌespɪkˑtaʧˈivæs"), ("e + k 50% mais longo", "ˌespekˑtaʧˈivæs"),
       ("acento secundário + [ɪ]", "ˌespˌɪktaʧˈivæs"), ("sem o c (controle)", "ˌespetaʧˈivæs")]
sos = butter(4, 1500, "highpass", fs=SR, output="sos")
def explosoes(x):
    """explosões (subida brusca de energia acima de 1,5 kHz) e silêncio, em quadros de 2 ms"""
    y = sosfilt(sos, x); h = 48
    e = np.array([10 * np.log10(np.mean(y[i:i + h] ** 2) + 1e-12) for i in range(0, len(y) - h, h)])
    tot = np.array([10 * np.log10(np.mean(x[i:i + h] ** 2) + 1e-12) for i in range(0, len(x) - h, h)])
    pico = tot.max(); ex = []
    for k in range(10, len(e)):
        if e[k] - e[k - 10:k - 2].min() > 15 and e[k] > pico - 40 and (not ex or k - ex[-1] > 7): ex.append(k)
    silencio = int(np.sum(tot < pico - 35)) * 2
    return len(ex), silencio
def f1(w, a, b):
    s = parselmouth.Sound(w[a:max(b, a + 1680)], SR); fo = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    t = fo.xs(); m = len(t) // 2; return np.nanmedian([fo.get_value_at_time(1, q) for q in t[max(0, m - 2): m + 3]])
def sons(sp):
    toks = [c for c, _, _ in sp]; ss = [(c, t) for t, c in enumerate(toks) if c not in "ˈˌ"]; return ss, "".join(c for c, _ in ss)
def janela_k(sp, ss, s, ini):
    """do meio da vogal de 'pe' ao começo do 'a' de 'ta' (menos o adiantamento de ~40 ms)"""
    jv = ss[ini + 3][1]; ja = s.find("a", ini + 4); ja = ss[ja][1]
    a = (sp[jv][1] + sp[jv][2]) // 2 - 960; b = sp[ja][1] - 960 + 240
    return a, b, jv
print(f"{'variante':28s} explosões  silêncio   abertura do e")
for nome, fon in VAR:
    ex_l, sil_l, pos_l = [], [], []
    for fr in FRASES:
        w, sp, _ = tamanho.sint(N(fr.replace("{X}", fon)), None, *P); ss, s = sons(sp)
        ab = f1(w, sp[ss[s.find("ɛɾ")][1] - 1][1] - 960, sp[ss[s.find("ɛɾ")][1]][2] - 960)
        t_fe = ss[s.find("xez") + 1][1]; fe = f1(w, sp[t_fe - 1][1] - 960, sp[t_fe][2] - 960)
        ini = s.find(N("esp"))
        while ini >= 0:
            a, b, jv = janela_k(sp, ss, s, ini)
            n, sil = explosoes(w[a:b]); ex_l.append(n); sil_l.append(sil)
            pos_l.append((f1(w, sp[jv - 1][1] - 960, sp[jv][2] - 960) - fe) / (ab - fe))
            ini = s.find(N("esp"), ini + 3)
    print(f"{nome:28s} {np.mean(ex_l):5.1f}     {np.mean(sil_l):4.0f} ms     {np.mean(pos_l):+.2f}   (explosões por ocorrência: {ex_l})")
# referência: vozes do Phonon gravadas (frases 10 e 11 do A/B)
CASOS = {10: "az ˌespektaʧˈivæz ˌɛɾɐ̃ʊ̃ ˈWtas.", 11: "nˌɐ̃ʊ̃ krˈij ˌespektaʧˈivæs sˈobri ʊ xˌezuwtˈadʊ."}
def mf(y): return librosa.feature.mfcc(y=y.astype(np.float32), sr=SR, n_mfcc=20, hop_length=H, n_fft=1024)
print("\nVozes gravadas (Santa no app e Phonon)")
for v in ["santa", "davi", "igor", "kaua", "vitor", "otavio", "marcelo"]:
    r = []
    for k, ps in CASOS.items():
        w, sp, _ = tamanho.sint(N(ps), None, *P); g = tipos.segmentos(w, gap=0.3); off = g[0][0]; wm = w[off:g[-1][1]]
        ss, s = sons(sp); a, b, _ = janela_k(sp, ss, s, s.find(N("esp")))
        x, _ = sf.read(f"/home/claude/ab-vozes/f{k}-{v}.wav"); ga = tipos.segmentos(x, gap=0.3); ya = x[ga[0][0]:ga[-1][1]]
        _, wp = librosa.sequence.dtw(mf(wm), mf(ya)); wp = wp[::-1]; mapa = np.interp(np.arange(mf(wm).shape[1]), wp[:, 0], wp[:, 1])
        A = int(mapa[(a - off) // H]) * H; B = int(mapa[min((b - off) // H, len(mapa) - 1)]) * H
        r.append(explosoes(ya[A:B]))
    print(f"{v:28s} {np.mean([q[0] for q in r]):5.1f}     {np.mean([q[1] for q in r]):4.0f} ms   (explosões: {[q[0] for q in r]})")
