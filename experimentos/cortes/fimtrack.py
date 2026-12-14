import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth
from tipos import segmentos
SR = 24000
def fimtrack(y):
    p = parselmouth.Sound(y, SR).to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=400); f = p.selected_array["frequency"]; v = f[f > 0]
    idx = np.nonzero(f > 0)[0]; last = idx[-1]; jan = [f[i] for i in idx if i > last - 40]
    saltos = sum(1 for a, b in zip(f[:-1], f[1:]) if a > 0 and b > 0 and abs(12*np.log2(b/a)) > 6)
    return np.median(v), min(jan), saltos, " ".join(f"{q:3.0f}" for q in f[max(0, last-45):last+1:3])
if __name__ == "__main__":
    for arq in sys.argv[1:]:
        x, _ = sf.read(arq); k = None
        if "#" in arq: pass
        g = segmentos(x, gap=0.35)
        for i, (a, b) in enumerate(g):
            M, lo, sl, tr = fimtrack(x[a:b]); print(f"{arq.split('/')[-2][-2:]}/{arq.split('/')[-1]:12s} frase {i+1}: mediana {M:4.0f} grave {lo:4.0f} ({12*np.log2(lo/M):+5.1f} st) saltos {sl} | {tr}")
