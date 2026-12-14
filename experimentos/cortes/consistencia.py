import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, librosa, parselmouth
from tipos import segmentos
SR = 24000
W = ["mesmo", "você", "verdade", "autodomínio"]; DUR = {"mesmo": 0.62, "você": 0.55, "verdade": 0.72, "autodomínio": 0.92}
def cauda(x, a, b, w):
    y = x[a:b]; return y[-int(DUR[w]*SR):]
def mfcc(y): return librosa.feature.mfcc(y=y.astype(np.float32), sr=SR, n_mfcc=13, n_fft=1024, hop_length=120)[1:]
def f0(y):
    p = parselmouth.Sound(y, SR).to_pitch_ac(time_step=0.005, pitch_floor=50, pitch_ceiling=400).selected_array["frequency"]
    return p
def comparar(y, r):
    A, B = mfcc(y), mfcc(r)
    D, wp = librosa.sequence.dtw(A, B, metric="euclidean")
    mcd = np.mean([np.sqrt(2*np.sum((A[:, i]-B[:, j])**2)) for i, j in wp]) * 10/np.log(10)
    fa, fb = f0(y), f0(r); n = min(len(fa), len(fb))
    # tom: mediana da palavra em semitons e diferença ponto a ponto alinhada pelo DTW (escala de tempo diferente: 120 vs 120 amostras)
    pa = [(fa[min(len(fa)-1, i*120//120)], fb[min(len(fb)-1, j*120//120)]) for i, j in wp]
    dif = [abs(12*np.log2(a/b)) for a, b in pa if a > 0 and b > 0]
    return mcd, np.median(dif) if dif else np.nan
for arq in sys.argv[1:]:
    x, _ = sf.read(arq); x = x.astype(np.float64); seg = segmentos(x)
    print(arq.split("/")[-1], len(seg), "frases")
    for i, w in enumerate(W):
        s = seg[4*i:4*i+4]; ref = cauda(x, *s[2], w)
        r = [comparar(cauda(x, *s[m], w), ref) for m in (0, 1, 3)]
        print(f"   {w:12s} distância da palavra para a frase média (MCD dB | tom st):  sozinha {r[0][0]:5.1f} | {r[0][1]:4.1f}   curta {r[1][0]:5.1f} | {r[1][1]:4.1f}   longa {r[2][0]:5.1f} | {r[2][1]:4.1f}")
