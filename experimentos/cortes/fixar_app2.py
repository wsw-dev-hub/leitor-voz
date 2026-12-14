# Áudio do app, antes e depois: vogal (tempo com voz) entre o k e o s da palavra com x de "ks".
# A réplica do modelo dá a posição dos fonemas; o alinhamento (DTW) leva a janela para o áudio do app.
import sys, json, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, librosa, tipos, tamanho
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); H = 120; N = lambda s: unicodedata.normalize("NFD", s)
D = "/home/claude/fixar/"
fon = [N(t["fon"]) for t in json.load(open(D + "fon.json"))["trechos"]]
frases = open(D + "frases.txt").read().splitlines()
def mfcc(y): return librosa.feature.mfcc(y=y.astype(np.float32), sr=SR, n_mfcc=20, hop_length=H, n_fft=1024)
def voz(y):
    if len(y) < 600: return 0
    f = parselmouth.Sound(y, SR).to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=400).selected_array["frequency"]
    return int((f > 0).sum()) * 5
for i, (ps, fr) in enumerate(zip(fon, frases), 1):
    out = []
    for tag, p in (("antes", ps.replace("ks", "kys")), ("depois", ps)):
        w, sp, _ = tamanho.sint(p, None, *P); g = tipos.segmentos(w, gap=0.3); off = g[0][0]; wm = w[off:g[-1][1]]
        toks = [c for c, _, _ in sp]; s = "".join(toks); k = s.find("ks") if tag == "depois" else s.find("kys")
        j = k + (1 if tag == "depois" else 2)
        a0 = sp[k][1] - off - 960; b0 = sp[j][2] - off - 960
        app, _ = sf.read(f"{D}{tag}/f{i}.wav"); ga = tipos.segmentos(app, gap=0.3); ya = app[ga[0][0]:ga[-1][1]]
        _, wp = librosa.sequence.dtw(mfcc(wm), mfcc(ya)); wp = wp[::-1]
        mapa = np.interp(np.arange(mfcc(wm).shape[1]), wp[:, 0], wp[:, 1])
        p0 = int(mapa[a0 // H]) * H; p1 = int(mapa[min(b0 // H, len(mapa) - 1)]) * H
        out.append((voz(ya[p0:p1]), (p1 - p0) / SR * 1000))
    print(f"{fr:40s} vogal entre k e s: antes {out[0][0]:3d} ms → depois {out[1][0]:3d} ms   (k→s {out[0][1]:.0f} → {out[1][1]:.0f} ms)")
