# Quadro a quadro (20 ms) nos últimos ~500 ms: voz?, nível total, nível > 3 kHz, nível 1–3 kHz, centro.
import sys, numpy as np, soundfile as sf, parselmouth
from scipy.signal import butter, sosfiltfilt
def trilha(arq, rot):
    x, sr = sf.read(arq); x = x.astype(np.float64)
    f = parselmouth.Sound(x, sr).to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=400).selected_array["frequency"]
    v = np.where(f > 0)[0]; fimv = (v[-1] + 1) * 0.005
    ag = sosfiltfilt(butter(4, 3000, "highpass", fs=sr, output="sos"), x)
    me = sosfiltfilt(butter(4, [1000, 3000], "bandpass", fs=sr, output="sos"), x)
    ref = np.sqrt(np.mean(x[int((fimv - 0.12) * sr):int((fimv - 0.02) * sr)] ** 2))
    L = lambda s: 20 * np.log10(np.sqrt(np.mean(s ** 2)) / ref + 1e-9)
    print(f"{rot}: fim da voz em {fimv:.3f} s (0 = fim da voz; dB relativos à vogal)")
    for t in np.arange(fimv - 0.10, fimv + 0.40, 0.02):
        a, b = int(t * sr), int((t + 0.02) * sr)
        if b > len(x): break
        s = x[a:b]; S = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2; fr = np.fft.rfftfreq(len(s), 1 / sr)
        vz = 'V' if np.any(f[int(t / 0.005):int((t + 0.02) / 0.005)] > 0) else '.'
        print(f"  {(t - fimv) * 1000:+5.0f} {vz} total {L(s):+6.1f}  >3k {L(ag[a:b]):+6.1f}  1–3k {L(me[a:b]):+6.1f}  centro {np.sum(fr*S)/np.sum(S):5.0f}")
for i in sys.argv[2:]:
    trilha(f"{sys.argv[1]}/f{i}.wav", f"{sys.argv[1]}/f{i}")
