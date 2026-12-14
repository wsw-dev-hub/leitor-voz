# "canetax": chiado depois do "a" final, por variante do fim (modelo puro, parâmetros da persona
# Professor), sozinha e depois do contexto que o app usa nas frases curtas.
import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, tamanho, soundfile as sf
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s)
CTX = "ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ. "
def cauda(x):
    s = parselmouth.Sound(x, SR); f = s.to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=400).selected_array["frequency"]
    v = np.where(f > 0)[0]
    if not len(v): return np.nan, np.nan, np.nan, np.nan
    ult = (v[-1] + 1) * 0.005; k = len(v) - 1
    while k > 0 and v[k - 1] == v[k] - 1: k -= 1
    ini = v[k] * 0.005; h = int(SR * 0.005)
    e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) + 1e-9 for i in range(0, len(x) - h, h)]); db = 20 * np.log10(e / e.max())
    b = int(ult / 0.005)
    while b < len(db) and db[b] > -45: b += 1
    c = x[int(ult * SR): b * h]; vog = x[int(ini * SR): int(ult * SR)]
    if len(c) < 64: return (ult - ini) * 1000, 0, np.nan, np.nan
    S = np.abs(np.fft.rfft(c * np.hanning(len(c)))) ** 2; fr = np.fft.rfftfreq(len(c), 1 / SR)
    return (ult - ini) * 1000, len(c) / SR * 1000, 20 * np.log10(np.sqrt(np.mean(c ** 2)) / np.sqrt(np.mean(vog ** 2))), float(np.sum(fr * S) / np.sum(S))
FRASES = [("Caneta.", "kˌanˈeta{F}"), ("Comprei uma caneta.", "komprˈA ˌumæ kˌanˈeta{F}"), ("Pegue a caneta.", "pˈɛɡi a kˌanˈeta{F}")]
FINS = [("hoje: aˑ.ˑ", "ˑ.ˑ"), ("fechamento refeito: aˑ.˸", "ˑ.˸"), ("a. (sem alongar)", "."), ("aˑ. (só a vogal longa)", "ˑ."), ("a.ˑ (só o ponto longo)", ".ˑ"), ("antes da regra: æ.", "@.")]
amostras = []
for nome, fim in FINS:
    print(nome)
    for txt, ps in FRASES:
        f = ps.replace("{F}", fim)
        if fim.startswith("@"): f = ps.replace("eta{F}", "etæ" + fim[1:])
        for tag, entrada in (("sozinha", f), ("após o contexto", CTX + f)):
            w, sp, _ = tamanho.sint(N(entrada), None, *P)
            vd, cd, nv, ce = cauda(w)
            print(f"   {txt:20s} {tag:15s} vogal {vd:4.0f} ms | chiado {cd:4.0f} ms, {nv:+5.1f} dB, centro {ce:5.0f} Hz")
            if txt == "Caneta." and tag == "sozinha": amostras.append(w)
sil = np.zeros(int(0.5 * SR))
sf.write("/tmp/caneta-fins.wav", np.concatenate([np.concatenate([w / np.max(np.abs(w)) * 0.8, sil]) for w in amostras]), SR)
