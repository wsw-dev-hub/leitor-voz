# Fim da frase: o que vem depois da última vogal com voz (chiado sem voz = "x" de "canetax").
import sys, numpy as np, soundfile as sf, parselmouth
def fim(arq):
    x, sr = sf.read(arq); x = x.astype(np.float64)
    s = parselmouth.Sound(x, sr); f = s.to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=400).selected_array["frequency"]
    v = np.where(f > 0)[0]; ult = (v[-1] + 1) * 0.005  # fim da voz (s)
    # inicio da ultima vogal: volta pelos quadros com voz contiguos
    k = len(v) - 1
    while k > 0 and v[k - 1] == v[k] - 1: k -= 1
    ini_v = v[k] * 0.005
    h = int(sr * 0.005); e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) + 1e-9 for i in range(0, len(x) - h, h)])
    db = 20 * np.log10(e / e.max())
    a = int(ult / 0.005); b = a
    while b < len(db) and db[b] > -45: b += 1
    cauda = x[int(ult * sr): b * h]
    vog = x[int(ini_v * sr): int(ult * sr)]
    if len(cauda) > 64:
        S = np.abs(np.fft.rfft(cauda * np.hanning(len(cauda)))) ** 2; fr = np.fft.rfftfreq(len(cauda), 1 / sr)
        cent = float(np.sum(fr * S) / np.sum(S)); agudo = 10 * np.log10(np.sum(S[fr > 2500]) / np.sum(S) + 1e-12)
        nivel = 20 * np.log10(np.sqrt(np.mean(cauda ** 2)) / np.sqrt(np.mean(vog ** 2)))
    else: cent = agudo = nivel = float("nan")
    return (ult - ini_v) * 1000, len(cauda) / sr * 1000, nivel, cent, agudo
fr = open("/home/claude/caneta/frases.txt").read().splitlines()
for i in (1, 2, 3, 6, 4, 5):
    vd, cd, nv, ce, ag = fim(f"{sys.argv[1]}/f{i}.wav")
    print(f"{fr[i-1]:36s} última vogal {vd:4.0f} ms | depois dela, sem voz: {cd:4.0f} ms, {nv:+5.1f} dB da vogal, centro {ce:5.0f} Hz, energia acima de 2,5 kHz {ag:+5.1f} dB")
