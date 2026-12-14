# "estoicos" na frase longa, por quadros de 5 ms. O "ói" é o trecho com energia entre a explosão do t e o
# fechamento do k (a energia, não a voz, porque o fim do ditongo pode sair sussurrado). Referências da
# mesma gravação: F1 do "ó" de "nosso" e do "o" de "você" (meio do trecho com energia da vogal).
# Mede: duração, tempo com voz, pico do F1, tempo no "ó" (F1 acima do meio entre o e ó).
import sys, json, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, librosa, parselmouth, tipos, tamanho
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s); H = 120
ML = "ˑ"; B = "̆"; DB = "˸"
FON = json.load(open("/home/claude/estoico2/fon.json"))[0]; base = FON.replace(f"ˌestˈɔ{ML}ɪ{B}kʊs", "{X}")
def mf(y): return librosa.feature.mfcc(y=y.astype(np.float32), sr=SR, n_mfcc=20, hop_length=H, n_fft=1024)
def analise(y):
    snd = parselmouth.Sound(y, SR); p = snd.to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=400)
    fo = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    def em(t):
        e = 20 * np.log10(np.sqrt(np.mean(y[int(t * SR):int(t * SR) + 120] ** 2)) + 1e-9)
        f0 = p.get_value_at_time(t); return e, bool(f0 and not np.isnan(f0)), fo.get_value_at_time(1, t)
    return em
def vogal(em, centro, busca=0.12, queda=18):
    """trecho com energia em volta do quadro mais forte perto do centro (até queda dB abaixo dele)"""
    ts = np.arange(max(0, centro - busca), centro + busca, 0.005); es = [em(t)[0] for t in ts]
    k = int(np.argmax(es)); top = es[k]; a = k; b = k
    while a > 0 and es[a - 1] > top - queda: a -= 1
    while b < len(es) - 1 and es[b + 1] > top - queda: b += 1
    return ts[a], ts[b] + 0.005
def f1_meio(em, t0, t1):
    ts = np.arange(t0, t1, 0.005); m = len(ts) // 2
    return np.nanmedian([em(t)[2] for t in ts[max(0, m - 3): m + 4]])
def medir(y, c_oi, c_o, c_ó):
    em = analise(y)
    o = f1_meio(em, *vogal(em, c_o, 0.06)); ó = f1_meio(em, *vogal(em, c_ó, 0.06))
    a, b = vogal(em, c_oi); ts = np.arange(a, b, 0.005); q = [em(t) for t in ts]
    f1 = np.convolve(np.array([x[2] for x in q]), np.ones(3) / 3, "same")
    lim = (o + ó) / 2
    return (b - a) * 1000, sum(x[1] for x in q) * 5, f1.max(), int(np.sum(f1 >= lim)) * 5, o, ó
def centros(sp, off=0):
    toks = [c for c, _, _ in sp]; s = "".join(toks)
    i = s.find(N("stˈɔ")); io = s.find("vos"); ino = s.find(N("nˌɔs"))
    c = lambda k: (sp[k][1] + sp[k][2]) / 2 / SR - off / SR - 0.04
    return c(i + 3) - 0.04, c(io + 1), c(ino + 2)  # o "ó" soa no token do acento (adiantamento)
print(f"{'':26s} ditongo  com voz  pico F1  tempo no ó   (F1 do o / do ó)")
w, sp, _ = tamanho.sint(N(FON), None, *P); g = tipos.segmentos(w, gap=0.3); off = g[0][0]; wm = w[off:g[-1][1]]
C = centros(sp, off); Mm = mf(wm)
for nome, arq in [("Santa (app)", "/home/claude/estoico2/app/f1.wav")] + [(f"Phonon {v}", f"/home/claude/estoico2/phonon/f1-{v}.wav") for v in ("davi", "otavio", "igor", "marcelo")]:
    x, _ = sf.read(arq); ga = tipos.segmentos(x, gap=0.3); ya = x[ga[0][0]:ga[-1][1]]
    _, wp = librosa.sequence.dtw(Mm, mf(ya)); wp = wp[::-1]; mapa = np.interp(np.arange(Mm.shape[1]), wp[:, 0], wp[:, 1])
    q = lambda t: mapa[min(int(t * SR) // H, len(mapa) - 1)] * H / SR
    d, v, pk, tó, o, ó = medir(ya, *(q(c) for c in C))
    print(f"{nome:26s} {d:4.0f} ms  {v:4.0f} ms  {pk:5.0f} Hz   {tó:4d} ms     ({o:.0f} / {ó:.0f})")
print("Variantes na réplica (mesma frase)")
VAR = [("hoje: ɔˑ ɪ̆", f"ˌestˈɔ{ML}ɪ{B}kʊs"), ("ɔˑ ɑ̆ ɪ̆", f"ˌestˈɔ{ML}ɑ{B}ɪ{B}kʊs"), ("ɔ ɑ ɪ̆", f"ˌestˈɔɑɪ{B}kʊs"),
       ("ɔ ɑ̆ ɪ̆", f"ˌestˈɔɑ{B}ɪ{B}kʊs"), ("ɔ˸ ɪ̆", f"ˌestˈɔ{DB}ɪ{B}kʊs"), ("ɔˑ ɑ ɪ̆", f"ˌestˈɔ{ML}ɑɪ{B}kʊs"), ("ɔ˸ ɑ̆ ɪ̆", f"ˌestˈɔ{DB}ɑ{B}ɪ{B}kʊs"), ("ɔˑ ɪ (i sem encurtar)", f"ˌestˈɔ{ML}ɪkʊs")]
for nome, fon in VAR:
    w, sp, _ = tamanho.sint(N(base.replace("{X}", fon)), None, *P)
    d, v, pk, tó, o, ó = medir(w, *centros(sp))
    print(f"{nome:26s} {d:4.0f} ms  {v:4.0f} ms  {pk:5.0f} Hz   {tó:4d} ms     ({o:.0f} / {ó:.0f})")
