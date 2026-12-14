# Regressão alinhada: acha o atraso (±80 ms) e compara depois de alinhar. Mostra onde há diferença real.
import numpy as np, soundfile as sf, glob, os
from scipy.signal import correlate
for arq in sorted(glob.glob("/home/claude/regressao39/*.wav")):
    n = os.path.basename(arq)[:-4]
    a, sr = sf.read(f"/home/claude/reg-head/{n}.wav"); b, _ = sf.read(arq)
    s = sr  # primeiro segundo
    c = correlate(b[:s], a[:s], "full", method="fft"); lags = np.arange(-s + 1, s); ok = np.abs(lags) < 0.08 * sr
    lag = lags[ok][np.argmax(c[ok])]
    if lag >= 0: bb, aa = b[lag:], a
    else: bb, aa = b, a[-lag:]
    m = min(len(aa), len(bb)); aa, bb = aa[:m], bb[:m]; J = sr // 100
    g = np.dot(aa, bb) / np.dot(aa, aa)
    dif = [k for k in range(m // J) if np.sqrt(np.mean((bb[k*J:(k+1)*J] - g * aa[k*J:(k+1)*J]) ** 2)) > 0.1 * np.sqrt(np.mean(aa[k*J:(k+1)*J] ** 2)) + 1e-3]
    print(f"{n}: atraso {lag/sr*1000:+.1f} ms, ganho {20*np.log10(abs(g)):+.2f} dB, corr {np.corrcoef(aa, bb)[0,1]:.3f}; diferença real de {dif[0]*10/1000 if dif else float('nan'):.2f} s ({len(dif)*10} ms) até {dif[-1]*10/1000 if dif else float('nan'):.2f} s; total {len(a)/sr:.2f} → {len(b)/sr:.2f}")
