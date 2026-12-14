import sys, json, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np
from scipy.signal import butter, sosfiltfilt
exec(open("/home/claude/cortes/caneta_filtro6.py").read().split('if __name__')[0])
fons = json.load(open("/home/claude/caneta/fon-neg.json"))
for k in map(int, sys.argv[1:]):
    fon = fons[k]; w, sp, _ = tamanho.sint(N(f"{CONTEXTO} {fon}"), None, *P); toks = [t for t, _, _ in sp]
    c = next(i for i in range(len(toks)) if toks[i] == ".") + 2; corte = sp[c][1]; w = w[corte:]; sp = [(t, a - corte, b - corte) for t, a, b in sp[c:]]
    print(fon, " ".join(f"{t}@{a/SR:.2f}" for t, a, b in sp[-7:]))
    J = SR // 100; lf = sosfiltfilt(butter(2, 1500, "lowpass", fs=SR, output="sos"), w); hf = sosfiltfilt(butter(4, 2500, "highpass", fs=SR, output="sos"), w)
    mx = max(np.mean(w[i*J:(i+1)*J]**2) for i in range(len(w)//J))
    L = lambda y, i: 10*np.log10(np.mean(y[i*J:(i+1)*J]**2)/mx + 1e-12)
    a0 = sp[-6][1] // J
    print("  " + " ".join(f"{i*10}:{L(w,i):.0f}/{L(lf,i)-L(hf,i):+.0f}" for i in range(a0, len(w)//J) if L(w, i) > -50))
