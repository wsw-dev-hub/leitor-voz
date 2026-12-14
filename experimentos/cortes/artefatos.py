import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth
from tipos import segmentos
SR = 24000
def hp(x, fc=4000):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); X[f < fc] = 0; return np.fft.irfft(X, len(x))
def medir(y):
    p = parselmouth.Sound(y, SR).to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=400).selected_array["frequency"]
    saltos = sum(1 for a, b in zip(p[:-1], p[1:]) if a > 0 and b > 0 and abs(12*np.log2(b/a)) > 6)
    hy = hp(y); n = 240; est = 0
    for i in range(480, len(y) - n - 720, n):
        ly = np.sqrt(np.mean(hy[i-480:i+720]**2)) + 1e-9
        if np.max(np.abs(hy[i:i+n])) > 8*ly: est += 1
    # quedas de volume: queda > 9 dB num quadro de 5 ms dentro de trecho com voz, voltando no seguinte
    e = np.array([10*np.log10(np.mean(y[i:i+120]**2)+1e-12) for i in range(0, len(y)-120, 120)])
    q = sum(1 for k in range(1, len(e)-1) if e[k-1] > e.max()-30 and e[k] < e[k-1]-9 and e[k+1] > e[k]+9)
    hnr = parselmouth.Sound(y, SR).to_harmonicity_cc(0.01, 60, 0.1, 1.0).values; hnr = hnr[hnr > -100]
    return saltos, est, q, np.mean(hnr)
for arq in sys.argv[1:]:
    x, _ = sf.read(arq); x = x.astype(np.float64); seg = segmentos(x)
    r = np.array([medir(x[a:b]) for a, b in seg])
    print(f"{arq.split('/')[-2]+'/'+arq.split('/')[-1]:28s} frases {len(seg):2d} | saltos de tom {int(r[:,0].sum()):3d} | estalos {int(r[:,1].sum()):3d} | quedas {int(r[:,2].sum()):3d} | HNR médio {r[:,3].mean():5.1f} dB")
