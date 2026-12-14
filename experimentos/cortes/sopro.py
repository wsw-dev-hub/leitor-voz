# Sopro do t: ms de ruído sem voz depois da soltura, e brilho (dB 1,5–4 kHz menos 0–1 kHz) no começo da vogal.
import numpy as np
from scipy.signal import butter, sosfiltfilt
SR = 24000
_lo = butter(4, 900, "lowpass", fs=SR, output="sos"); _hi = butter(4, [1500, 4000], "bandpass", fs=SR, output="sos")
def medir(w, a, b, inicio_ms=40):
    x = w[a:b].astype(np.float64); lo = sosfiltfilt(_lo, x); hi = sosfiltfilt(_hi, x)
    n = int(0.005 * SR); h = int(0.0025 * SR); idx = range(0, len(x) - n, h)
    L = np.array([np.sqrt((lo[i:i+n]**2).mean()) for i in idx]); H = np.array([np.sqrt((hi[i:i+n]**2).mean()) for i in idx])
    ref = max(L.max(), 1e-9)
    voz = L > 0.25 * ref
    ruido = (H > 0.15 * max(H.max(), 1e-9)) & ~voz
    # do primeiro quadro de ruído ao primeiro quadro com voz depois dele
    r0 = int(np.argmax(ruido)) if ruido.any() else 0
    v0 = r0 + int(np.argmax(voz[r0:])) if voz[r0:].any() else len(voz)
    k = int(inicio_ms / 2.5)
    brilho = 20*np.log10((H[v0:v0+k].mean()+1e-12)/(L[v0:v0+k].mean()+1e-12))
    return (v0 - r0) * 2.5, brilho
