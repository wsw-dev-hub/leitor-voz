# Protótipo 5 = o que iria para o app. Igual ao 4, mas o chiado só é procurado a partir do som da última
# vogal da frase (no app: início do token anterior à última vogal, por causa do adiantamento de um token).
# Aqui, nas gravações do app, esse ponto vem da réplica (mesmo caminho com o contexto das frases curtas)
# alinhada à gravação por DTW.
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
    fimS = max(i for i in range(n) if et[i] > mx * 10 ** (-4.5)); d = int(desde * sr) // J
    chi = lambda i: eh[i] > el[i] and et[i] > mx * 1e-4
    b = fimS
    while b >= d and not chi(b): b -= 1
    if b < d:
        if info: print(f"   (vogal final desde {desde:.3f} s) sem trecho agudo depois dela → não mexe")
        return x
    a = b
    while a - 1 >= d and (chi(a - 1) or (a - 2 >= d and chi(a - 2))): a -= 1 if chi(a - 1) else 2
    vog = sum(1 for i in range(max(0, a - 8), a) if el[i] >= 4 * eh[i] and et[i] > mx * 10 ** (-3.5))
    if info: print(f"   (vogal final desde {desde:.3f} s) agudo {a*J/sr:.3f}–{(b+1)*J/sr:.3f} s ({(b-a+1)*10} ms), vogal antes: {vog}/8", end="")
    if (b - a + 1) < 4 or vog < 4:
        if info: print(" → não mexe")
        return x
    if info: print(" → tira o chiado")
    ag = sosfiltfilt(butter(4, corte, "highpass", fs=sr, output="sos"), x)
    g = np.clip((np.arange(len(x)) - a * J + antes * sr) / (rampa * sr), 0, 1)
    return x - g * (1 - 10 ** (-atenua / 20)) * ag
def mf(y): return librosa.feature.mfcc(y=y.astype(np.float32), sr=SR, n_mfcc=20, hop_length=H, n_fft=1024)
def inicio_vogal_final(fon, x):
    w, sp, _ = tamanho.sint(N(f"{CONTEXTO} {fon}"), None, *P)
    c = len([t for t in tamanho.sint.__globals__["exp"].VOCAB if False])  # (não usado)
    toks = [t for t, _, _ in sp]; s = "".join(toks); c = len(N(f"{CONTEXTO} ").replace("ː", "ː"))
    # tokens do contexto: os primeiros até o espaço depois do ponto do contexto
    c = next(i for i in range(len(toks)) if toks[i] == "." ) + 2
    corte = sp[c][1]; w = w[corte:]; sp = [(t, a - corte, b - corte) for t, a, b in sp[c:]]
    kv = max(i for i, (t, _, _) in enumerate(sp) if t in VOG)
    alvo = sp[kv - 1][1] / SR
    g = tipos.segmentos(w, gap=0.3); off = g[0][0] / SR; wm = w[g[0][0]:g[-1][1]]
    ga = tipos.segmentos(x, gap=0.3); xo = ga[0][0] / SR; xm = x[ga[0][0]:ga[-1][1]]
    _, wp = librosa.sequence.dtw(mf(wm), mf(xm)); wp = wp[::-1]; Mm = mf(wm).shape[1]
    mapa = np.interp(np.arange(Mm), wp[:, 0], wp[:, 1])
    return mapa[min(int((alvo - off) * SR) // H, Mm - 1)] * H / SR + xo
if __name__ == "__main__":
    fr = open("/home/claude/caneta/frases.txt").read().splitlines(); fons = json.load(open("/home/claude/caneta/fon.json"))
    for i in range(1, 10):
        x, sr = sf.read(f"/home/claude/caneta/app/f{i}.wav"); x = x.astype(np.float64)
        print(f"{fr[i-1]}  [{fons[i-1]}]"); y = chiado_final(x, sr, inicio_vogal_final(fons[i-1], x), info=True)
        sf.write(f"/home/claude/caneta/filtro5/f{i}.wav", y.astype(np.float32), sr)
