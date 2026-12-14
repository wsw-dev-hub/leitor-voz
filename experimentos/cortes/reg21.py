import sys, glob, os; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf
from tipos import segmentos
def info(arq):
    x, sr = sf.read(arq); x = x.astype(np.float64)
    h = int(sr*0.01); e = np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0, len(x)-h, h)])
    fala = e > e.max()*10**(-45/20)
    # maior silêncio dentro de uma frase (entre 60 ms e 1 s, ignorando as pausas entre frases)
    seg = segmentos(x, gap=0.3)
    return len(x)/sr, len(seg), np.max(np.abs(x)), 20*np.log10(np.sqrt(np.mean(x[np.repeat(fala, h)[:len(x)] if False else slice(None)]**2))+1e-9)
print(f"{'':4s} {'antes':>22s} {'depois':>22s}")
for n in sorted(os.path.basename(a)[:-4] for a in glob.glob("/home/claude/regressao21/*.wav")):
    a = info(f"/home/claude/regressao20/{n}.wav"); b = info(f"/home/claude/regressao21/{n}.wav")
    t = open(f"/home/claude/referencia/{n}.txt").read()
    print(f"{n:4s} {a[0]:6.1f}s {a[1]:3d} trechos pico {a[2]:.2f} | {b[0]:6.1f}s {b[1]:3d} trechos pico {b[2]:.2f} | Δ {100*(b[0]/a[0]-1):+5.1f}%")
