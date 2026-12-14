# Protótipo 3. Quadros de 10 ms, faixas grave (< 1,5 kHz) e aguda (> 2,5 kHz).
# 1) pico da última vogal: quadro de maior energia grave a partir do começo da última vogal (no app vem do
#    tempo do token, com o adiantamento de um token; aqui, nas gravações, são os 150 ms antes do fim da voz);
# 2) a vogal segue enquanto a faixa grave tiver pelo menos 4× a energia da aguda (6 dB): o primeiro quadro
#    em que isso deixa de valer é o começo da cauda;
# 3) só mexe se na cauda houver chiado de fato: ≥ 30 ms de quadros audíveis (> −40 dB do pico) com
#    mais energia aguda que grave; a rampa começa 10 ms antes da cauda para pegar o começo do chiado;
# 4) da cauda em diante, tudo acima de 1,5 kHz cai 40 dB (rampa de 20 ms). A parte grave da cauda (o fim
#    rouco da vogal) fica. Nada antes da cauda muda; a duração não muda.
import sys, numpy as np, soundfile as sf, parselmouth
from scipy.signal import butter, sosfiltfilt
def chiado_final(x, sr, ini_vogal, atenua=40, corte=1500, rampa=0.02, razao=4, antes=0.01, info=False):
    J = sr // 100; n = len(x) // J
    lf = sosfiltfilt(butter(2, 1500, "lowpass", fs=sr, output="sos"), x)
    hf = sosfiltfilt(butter(4, 2500, "highpass", fs=sr, output="sos"), x)
    E = lambda s: np.array([np.mean(s[i*J:(i+1)*J] ** 2) for i in range(n)])
    et, el, eh = E(x), E(lf), E(hf); mx = et.max()
    fimS = max(i for i in range(n) if et[i] > mx * 10 ** (-4.5))
    a0 = int(ini_vogal * sr) // J; pk = a0 + int(np.argmax(el[a0:fimS + 1]))
    k = pk
    while k <= fimS and el[k] >= razao * eh[k]: k += 1
    chi = sum(1 for i in range(k, fimS + 1) if eh[i] > el[i] and et[i] > mx * 1e-4)
    if info: print(f"   cauda a partir de {k*J/sr:.3f} s ({(fimS-k+1)*10} ms), chiado em {chi*10} ms", end="")
    if chi < 3:
        if info: print(" → não mexe")
        return x
    if info: print(" → tira o chiado")
    ag = sosfiltfilt(butter(4, corte, "highpass", fs=sr, output="sos"), x)
    g = np.clip((np.arange(len(x)) - k * J + antes * sr) / (rampa * sr), 0, 1)
    return x - g * (1 - 10 ** (-atenua / 20)) * ag
if __name__ == "__main__":
    fr = open("/home/claude/caneta/frases.txt").read().splitlines()
    arqs = [(fr[i-1], f"/home/claude/caneta/app/f{i}.wav", f"/home/claude/caneta/filtro3/f{i}.wav") for i in range(1, 10)]
    arqs.append(("(frase longa) … nosso canal.", "/home/claude/estoico2/app/f1.wav", "/home/claude/caneta/filtro3/canal.wav"))
    for nome, a, b in arqs:
        x, sr = sf.read(a); f = parselmouth.Sound(x, sr).to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=400).selected_array["frequency"]
        v = np.where(f > 0)[0]
        print(f"{nome}:", end=""); y = chiado_final(x.astype(np.float64), sr, (v[-1] + 1) * 0.005 - 0.15, info=True)
        sf.write(b, y.astype(np.float32), sr)
