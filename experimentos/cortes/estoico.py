# "estoico" soando "estôico": abertura do "o" de "toi" ao longo do ditongo, entre o ô fechado de
# "todo" (0) e o ó aberto de "só" (1) da mesma gravação. Posições vindas da réplica (fonemas do app)
# levadas ao áudio por DTW. Gravações: app (Santa) e, como referência do Brasil, vozes do Phonon.
import sys, json, glob, os, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, librosa, parselmouth, tipos, tamanho
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s); H = 120
fon = json.load(open("/home/claude/estoico/fon.json"))
def mf(y): return librosa.feature.mfcc(y=y.astype(np.float32), sr=SR, n_mfcc=20, hop_length=H, n_fft=1024)
def trajetoria(y, n=5):
    s = parselmouth.Sound(y, SR); fo = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    t = fo.xs(); idx = np.linspace(0, len(t) - 1, n + 2)[1:-1].astype(int)
    return np.array([fo.get_value_at_time(1, t[i]) for i in idx]), np.array([fo.get_value_at_time(2, t[i]) for i in idx])
def meio(y):
    f1, f2 = trajetoria(y, 3); return f1[1], f2[1]
def janelas(ps):
    w, sp, _ = tamanho.sint(N(ps), None, *P); g = tipos.segmentos(w, gap=0.3); off = g[0][0]; wm = w[off:g[-1][1]]
    toks = [c for c, _, _ in sp]; ss = [(c, t) for t, c in enumerate(toks) if c not in "ˈˌˑ̆"]; s = "".join(c for c, _ in ss)
    def jan(t0, t1):  # do token t0 ao fim do token t1, menos o adiantamento (~40 ms)
        return sp[t0][1] - off - 960, sp[t1][2] - off - 960
    out = {}
    i = s.find(N("stɔɪ"))
    if i >= 0: out["oi"] = jan(ss[i + 2][1] - 1, ss[i + 3][1])  # ɔ (com a marca antes) até o fim do ɪ
    i = s.find(N("stoɪ"))
    if i >= 0: out["oi"] = jan(ss[i + 2][1] - 1, ss[i + 3][1])
    i = s.find("tod")
    if i >= 0: out["ô"] = jan(ss[i + 1][1] - 1, ss[i + 1][1])
    i = s.find("sɔ")
    if i >= 0: out["ó"] = jan(ss[i + 1][1] - 1, ss[i + 1][1])
    return wm, out
def medir(arq, ps):
    wm, jan = janelas(ps)
    x, _ = sf.read(arq); ga = tipos.segmentos(x, gap=0.3); ya = x[ga[0][0]:ga[-1][1]]
    Mm = mf(wm); _, wp = librosa.sequence.dtw(Mm, mf(ya)); wp = wp[::-1]; mapa = np.interp(np.arange(Mm.shape[1]), wp[:, 0], wp[:, 1])
    q = lambda smp: int(mapa[min(max(0, smp) // H, len(mapa) - 1)]) * H
    r = {}
    for k, (a, b) in jan.items():
        A, B = q(a), q(b); B = max(B, A + 1680)
        r[k] = (trajetoria(ya[A:B]) if k == "oi" else meio(ya[A:B])), (B - A) / SR * 1000
    return r
fontes = [("santa (app)", lambda i: f"/home/claude/estoico/app/f{i}.wav")] + [(v, (lambda v: lambda i: f"/home/claude/estoico/phonon/f{i}-{v}.wav")(v)) for v in ("davi", "otavio", "igor", "marcelo")]
print('Frase 1 "Todo estoico é só um homem calmo.": o "oi" de estoico do começo ao fim, 0 = ô de "todo", 1 = ó de "só"')
for nome, arq in fontes:
    if not os.path.exists(arq(1)): continue
    r = medir(arq(1), fon[0]); (f1, f2), dur = r["oi"]; ab = r["ó"][0][0]; fe = r["ô"][0][0]
    pos = (f1 - fe) / (ab - fe)
    print(f"   {nome:12s} F1 do ditongo {np.round(f1).astype(int)} | ô {fe:4.0f} ó {ab:4.0f} | posição {' '.join(f'{p:+.2f}' for p in pos)} | {dur:3.0f} ms")
print('\nOutras frases (F1 do ditongo, do começo ao fim)')
for i in (2, 3, 4, 5):
    for nome, arq in fontes:
        if not os.path.exists(arq(i)): continue
        r = medir(arq(i), fon[i - 1]); (f1, f2), dur = r["oi"]
        print(f"   f{i} {nome:12s} F1 {np.round(f1).astype(int)}  F2 {np.round(f2).astype(int)}  {dur:3.0f} ms")
