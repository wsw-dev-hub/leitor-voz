# Protótipo: tira o chiado agudo depois do fim da voz da última vogal (faixa acima de 3 kHz −24 dB,
# rampa de 20 ms), aplicado às gravações do app. Mede o chiado antes e depois.
import sys, numpy as np, soundfile as sf, parselmouth
from scipy.signal import butter, sosfiltfilt
sys.path.insert(0, "/home/claude/cortes"); exec(open("/home/claude/cortes/caneta_fim.py").read().split("fr = open")[0])
def tirar_chiado(x, sr, corte=3000, db_=24, rampa=0.02):
    f = parselmouth.Sound(x, sr).to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=400).selected_array["frequency"]
    ini = int((np.where(f > 0)[0][-1] + 1) * 0.005 * sr)
    agudo = sosfiltfilt(butter(4, corte, "highpass", fs=sr, output="sos"), x)
    g = np.zeros(len(x)); r = int(rampa * sr); g[ini:ini + r] = np.linspace(0, 1, r)[: max(0, min(r, len(x) - ini))]; g[ini + r:] = 1
    return x - g * (1 - 10 ** (-db_ / 20)) * agudo
fr = open("/home/claude/caneta/frases.txt").read().splitlines()
import os; os.makedirs("/home/claude/caneta/filtro", exist_ok=True)
for i in (1, 2, 3):
    x, sr = sf.read(f"/home/claude/caneta/app/f{i}.wav"); y = tirar_chiado(x, sr)
    sf.write(f"/home/claude/caneta/filtro/f{i}.wav", y.astype(np.float32), sr)
    a = fim(f"/home/claude/caneta/app/f{i}.wav"); b = fim(f"/home/claude/caneta/filtro/f{i}.wav")
    print(f"{fr[i-1]:22s} antes: vogal {a[0]:3.0f} ms, chiado {a[1]:3.0f} ms {a[2]:+5.1f} dB centro {a[3]:5.0f} Hz | depois: vogal {b[0]:3.0f} ms, som depois da vogal {b[1]:3.0f} ms {b[2]:+5.1f} dB centro {b[3]:5.0f} Hz")
