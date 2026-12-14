# Protótipo 7 (o que iria para o app). Só em frase cuja última vogal ou ponto final foi alongado ("aˑ.ˑ" depois de
# t/d, ou o ponto mais longo do fecho). O som da última vogal sai durante o token anterior (adiantamento de um
# token); o token da própria vogal, esticado, é que vira chiado. Por isso a busca começa no início do token da
# última vogal: a consoante antes dela (o t de "ta", o s de "isso") fica antes disso. O chiado é o último trecho audível em que a faixa aguda (> 2,5 kHz) supera a
# grave (< 1,5 kHz). Só conta se: tiver ≥ 40 ms; vier logo depois de uma vogal (≥ 4 dos 8 quadros antes
# dele com a grave ≥ 4× a aguda, a menos de 35 dB do pico); e o que vem depois dele for bem mais fraco
# que essa vogal (≥ 6 dB abaixo) — um "s" ou "ch" de verdade antes da vogal final ("isso", "caixa")
# tem a vogal forte depois e fica de fora. Do começo do chiado (−10 ms, rampa de 20 ms) até o fim,
# tudo acima de 1,5 kHz cai 40 dB. Nada antes muda e a duração não muda.
import sys, json, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfiltfilt
import tamanho, tipos
SR = 24000; H = 120; N = lambda s: unicodedata.normalize("NFD", s); P = ("am_michael", 0.4, 1.15, 0.99)
CONTEXTO = "ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ."
VOG = set("aeiouɐɛɔæyʊɪAIOWYQɑ")
def chiado_final(x, sr, desde, atenua=40, corte=1500, rampa=0.02, antes=0.01, info=False):
    J = sr // 100; n = len(x) // J
    lf = sosfiltfilt(butter(2, 1500, "lowpass", fs=sr, output="sos"), x)
    hf = sosfiltfilt(butter(4, 2500, "highpass", fs=sr, output="sos"), x)
    E = lambda s: np.array([np.mean(s[i*J:(i+1)*J] ** 2) for i in range(n)])
    et, el, eh = E(x), E(lf), E(hf); mx = et.max()
    fimS = max(i for i in range(n) if et[i] > mx * 10 ** (-4.5)); d = max(0, int(desde * sr) // J)
    chi = lambda i: eh[i] > el[i] and et[i] > mx * 1e-4
    b = fimS
    while b >= d and not chi(b): b -= 1
    if b < d:
        if info: print(f"   sem trecho agudo depois da vogal final → não mexe")
        return x
    a = b
    while a - 1 >= d and (chi(a - 1) or (a - 2 >= d and chi(a - 2))): a -= 1 if chi(a - 1) else 2
    vq = [i for i in range(max(0, a - 8), a) if el[i] >= 4 * eh[i] and et[i] > mx * 10 ** (-3.5)]
    vmax = max([et[i] for i in vq], default=0); dep = max(et[b + 1:fimS + 1], default=0)
    rel = 10 * np.log10(dep / vmax + 1e-12) if vmax else 0
    if info: print(f"   agudo {a*J/sr:.3f}–{(b+1)*J/sr:.3f} s ({(b-a+1)*10} ms), vogal antes {len(vq)}/8, depois dele {rel:+.0f} dB da vogal", end="")
    if (b - a + 1) < 4 or len(vq) < 4 or rel > -6:
        if info: print(" → não mexe")
        return x
    if info: print(" → tira o chiado")
    ag = sosfiltfilt(butter(4, corte, "highpass", fs=sr, output="sos"), x)
    g = np.clip((np.arange(len(x)) - a * J + antes * sr) / (rampa * sr), 0, 1)
    return x - g * (1 - 10 ** (-atenua / 20)) * ag
def mf(y): return librosa.feature.mfcc(y=y.astype(np.float32), sr=SR, n_mfcc=20, hop_length=H, n_fft=1024)
def replica(fon):
    w, sp, _ = tamanho.sint(N(f"{CONTEXTO} {fon}"), None, *P); toks = [t for t, _, _ in sp]
    c = next(i for i in range(len(toks)) if toks[i] == ".") + 2
    corte = sp[c][1]; w = w[corte:]; sp = [(t, a - corte, b - corte) for t, a, b in sp[c:]]
    kv = max(i for i, (t, _, _) in enumerate(sp) if t in VOG)
    return w, sp[kv][1] / SR
def mapear(w, t, x):
    g = tipos.segmentos(w, gap=0.3); off = g[0][0] / SR; wm = w[g[0][0]:g[-1][1]]
    ga = tipos.segmentos(x, gap=0.3); xo = ga[0][0] / SR; xm = x[ga[0][0]:ga[-1][1]]
    _, wp = librosa.sequence.dtw(mf(wm), mf(xm)); wp = wp[::-1]; Mm = mf(wm).shape[1]
    mapa = np.interp(np.arange(Mm), wp[:, 0], wp[:, 1])
    return mapa[min(max(0, int((t - off) * SR) // H), Mm - 1)] * H / SR + xo
if __name__ == "__main__":
    fr = open("/home/claude/caneta/frases.txt").read().splitlines(); fons = json.load(open("/home/claude/caneta/fon.json"))
    print("Gravações do app:")
    LONGO = __import__("re").compile("[ˑ˸][.!…]|[.!…][ˑ˸]$")
    for i in range(1, 10):
        if not LONGO.search(fons[i-1]): print(f"{fr[i-1]}  [{fons[i-1]}]\n   fim não alongado → não passa pelo filtro"); continue
        x, sr = sf.read(f"/home/claude/caneta/app/f{i}.wav"); x = x.astype(np.float64); w, t = replica(fons[i-1])
        print(f"{fr[i-1]}  [{fons[i-1]}]"); y = chiado_final(x, sr, mapear(w, t, x), info=True)
        sf.write(f"/home/claude/caneta/filtro7/f{i}.wav", y.astype(np.float32), sr)
    print("Réplica (tempo exato dos tokens):")
    for k, fon in enumerate(json.load(open("/home/claude/caneta/fon-neg.json")) + ["ˌɛlæ ɛ a mˈIz bˌonˈitaˑ.ˑ", "ʊ ɡˈatʊ.", "foɪ a vˈidaˑ.ˑ", "ˌeli fˈAz ˈisʊ.ˑ", "ˌɛɾæ a kˈIʃæ.ˑ", "pˈɛɡi a mˈezæ.ˑ"]):
        w, t = replica(fon); print(f"[{fon}]"); y = chiado_final(w, SR, t, info=True)
        sf.write(f"/home/claude/caneta/replica/n{k}.wav", w.astype(np.float32), SR); sf.write(f"/home/claude/caneta/replica/n{k}-filtro.wav", y.astype(np.float32), SR)
