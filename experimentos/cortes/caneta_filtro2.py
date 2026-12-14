# Protótipo 2 (do jeito que iria para o app, sem detector de voz): quadros de 10 ms; a vogal final é o
# último quadro em que a faixa grave (< 1,5 kHz) tem pelo menos o dobro da energia da aguda (> 2,5 kHz)
# e o som está a menos de 35 dB do pico. Se o que vem depois dela é sobretudo agudo (chiado), a faixa
# aguda cai 40 dB (rampa de 20 ms) e o resto do sopro some num fade de 100 ms que começa 30 ms depois
# da vogal. O trecho tirado vira silêncio (o ritmo até a frase seguinte não muda).
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
def chiado_final(x, sr, atenua=40, apos=0.03, fade=0.10, rampa=0.02, info=False):
    J = sr // 100; n = len(x) // J
    lf = sosfiltfilt(butter(2, 1500, "lowpass", fs=sr, output="sos"), x)
    hf = sosfiltfilt(butter(4, 2500, "highpass", fs=sr, output="sos"), x)
    E = lambda s: np.array([np.mean(s[i*J:(i+1)*J] ** 2) for i in range(n)])
    et, el, eh = E(x), E(lf), E(hf); mx = et.max()
    fimS = max(i for i in range(n) if et[i] > mx * 10 ** (-4.5))
    k = fimS
    while k > max(0, fimS - 60) and not (el[k] >= 2 * eh[k] and et[k] > mx * 10 ** (-3.5)): k -= 1
    ini = (k + 1) * J; cauda = slice(ini, (fimS + 1) * J)
    parte = np.sum(hf[cauda] ** 2) / (np.sum(x[cauda] ** 2) + 1e-12); dur = (fimS - k) * 10
    if info: print(f"   vogal até {ini/sr:.3f} s, depois {dur} ms com {parte*100:.0f}% da energia acima de 2,5 kHz", end="")
    if dur < 40 or parte < 0.5:
        if info: print(" → sem chiado, não mexe")
        return x
    if info: print(" → tira o chiado")
    t = np.arange(len(x)) - ini
    g1 = np.clip(t / (rampa * sr), 0, 1)
    a = apos * sr; g2 = np.where(t < a, 1.0, np.where(t < a + fade * sr, 0.5 + 0.5 * np.cos(np.pi * (t - a) / (fade * sr)), 0.0))
    return (x - g1 * (1 - 10 ** (-atenua / 20)) * hf) * g2
if __name__ == "__main__":
    exec(open("/home/claude/cortes/caneta_fim.py").read().split("fr = open")[0])
    fr = open("/home/claude/caneta/frases.txt").read().splitlines()
    arqs = [(fr[i-1], f"/home/claude/caneta/app/f{i}.wav", f"/home/claude/caneta/filtro2/f{i}.wav") for i in range(1, 10)]
    arqs.append(("(frase longa) … nosso canal.", "/home/claude/estoico2/app/f1.wav", "/home/claude/caneta/filtro2/canal.wav"))
    for nome, a, b in arqs:
        x, sr = sf.read(a); print(f"{nome}:", end=""); y = chiado_final(x.astype(np.float64), sr, info=True)
        sf.write(b, y.astype(np.float32), sr)
        if y is not x:
            A = fim(a); Bm = fim(b)
            print(f"      antes: vogal {A[0]:3.0f} ms, sem voz {A[1]:3.0f} ms {A[2]:+5.1f} dB centro {A[3]:5.0f} | depois: vogal {Bm[0]:3.0f} ms, sem voz {Bm[1]:3.0f} ms {Bm[2]:+5.1f} dB centro {Bm[3]:5.0f}")
