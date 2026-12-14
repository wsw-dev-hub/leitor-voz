# Protótipo 4 (só áudio, sem tempo de token nem detector de voz). Quadros de 10 ms, faixa grave
# (< 1,5 kHz) e aguda (> 2,5 kHz). O chiado é o último trecho audível (> −40 dB do pico) em que a faixa
# aguda tem mais energia que a grave, nos últimos 600 ms de som (falhas de 1 quadro não interrompem).
# Só conta se tiver ≥ 40 ms e vier depois de uma vogal (≥ 4 dos 8 quadros antes dele com a faixa grave
# ≥ 4× a aguda e som a menos de 35 dB do pico) — assim a explosão do t de "ta" (que vem antes da vogal)
# nunca é tomada por chiado. Do começo do chiado (−10 ms, rampa de 20 ms) até o fim, tudo acima de
# 1,5 kHz cai 40 dB. Nada antes muda e a duração não muda. (No app: só em frase que termina em vogal.)
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
def chiado_final(x, sr, atenua=40, corte=1500, rampa=0.02, antes=0.01, info=False):
    J = sr // 100; n = len(x) // J
    lf = sosfiltfilt(butter(2, 1500, "lowpass", fs=sr, output="sos"), x)
    hf = sosfiltfilt(butter(4, 2500, "highpass", fs=sr, output="sos"), x)
    E = lambda s: np.array([np.mean(s[i*J:(i+1)*J] ** 2) for i in range(n)])
    et, el, eh = E(x), E(lf), E(hf); mx = et.max()
    fimS = max(i for i in range(n) if et[i] > mx * 10 ** (-4.5))
    chi = lambda i: eh[i] > el[i] and et[i] > mx * 1e-4
    b = fimS
    while b >= fimS - 60 and not chi(b): b -= 1
    if b < fimS - 60:
        if info: print("   sem trecho agudo no fim → não mexe")
        return x
    a = b
    while a - 1 > 0 and (chi(a - 1) or (a - 2 > 0 and chi(a - 2))): a -= 1 if chi(a - 1) else 2
    vog = sum(1 for i in range(max(0, a - 8), a) if el[i] >= 4 * eh[i] and et[i] > mx * 10 ** (-3.5))
    if info: print(f"   chiado {a*J/sr:.3f}–{(b+1)*J/sr:.3f} s ({(b-a+1)*10} ms), vogal antes: {vog}/8 quadros", end="")
    if (b - a + 1) < 4 or vog < 4:
        if info: print(" → não mexe")
        return x
    if info: print(" → tira o chiado")
    ag = sosfiltfilt(butter(4, corte, "highpass", fs=sr, output="sos"), x)
    g = np.clip((np.arange(len(x)) - a * J + antes * sr) / (rampa * sr), 0, 1)
    return x - g * (1 - 10 ** (-atenua / 20)) * ag
if __name__ == "__main__":
    fr = open("/home/claude/caneta/frases.txt").read().splitlines()
    arqs = [(fr[i-1], f"/home/claude/caneta/app/f{i}.wav", f"/home/claude/caneta/filtro4/f{i}.wav") for i in range(1, 10)]
    arqs.append(("(frase longa) … nosso canal.", "/home/claude/estoico2/app/f1.wav", "/home/claude/caneta/filtro4/canal.wav"))
    for nome, a, b in arqs:
        x, sr = sf.read(a); print(f"{nome}:", end=""); y = chiado_final(x.astype(np.float64), sr, info=True)
        sf.write(b, y.astype(np.float32), sr)
