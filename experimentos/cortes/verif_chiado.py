# A (chiado do fim −40 dB, padrão) × B (desligado): onde começam a diferir e quanto agudo sobra no fim.
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
fr = open("/home/claude/verif/frases.txt").read().splitlines()
for i, f in enumerate(fr, 1):
    a, sr = sf.read(f"/home/claude/verif/f{i}-santa.wav"); b, _ = sf.read(f"/home/claude/verif/f{i}-kokoro-santa.wav")
    n = min(len(a), len(b)); m = int(n * 0.5); g = np.dot(a[:m], b[:m]) / np.dot(b[:m], b[:m]); b = b * g  # o volume final normaliza a frase inteira
    d = np.where(np.abs(a[:n] - b[:n]) > 2e-3)[0]
    if not len(d) or abs(g - 1) < 1e-6 and np.max(np.abs(a[:n]-b[:n])) < 1e-6: print(f"{f[:48]:48s} idênticos (filtro não agiu)"); continue
    t0 = d[0] / sr
    ag = lambda x: sosfiltfilt(butter(4, 3000, "highpass", fs=sr, output="sos"), x)
    J = sr // 100; seg = slice(d[0], min(n, d[0] + int(0.3 * sr)))
    ref = np.sqrt(np.mean(b[max(0, d[0] - 8 * J):d[0]] ** 2))
    L = lambda x: 20 * np.log10(np.sqrt(np.mean(ag(x)[seg] ** 2)) / ref + 1e-9)
    print(f"{f[:48]:48s} (volume ×{g:.3f}) difere a partir de {t0:.3f} s (de {n/sr:.2f} s; {(n - d[0]) / sr * 1000:.0f} ms do fim) | agudo > 3 kHz: desligado {L(b):+6.1f} dB → ligado {L(a):+6.1f} dB")
