import sys, numpy as np, soundfile as sf, parselmouth
x, sr = sf.read(sys.argv[1]); x = x if x.ndim == 1 else x.mean(1)
snd = parselmouth.Sound(x.astype(np.float64), sr)
p = snd.to_pitch(time_step=0.005, pitch_floor=70); fo = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5500)
it = snd.to_intensity(time_step=0.005, minimum_pitch=70)
ts = np.arange(0.01, snd.duration - 0.01, 0.005); h = int(0.01 * sr)
def cen(t):
    i = int(t * sr); s = x[max(0, i - h):i + h]
    if len(s) < 2 * h: return 0
    S = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2; f = np.fft.rfftfreq(len(s), 1 / sr); return (S * f).sum() / (S.sum() + 1e-12)
vz = np.array([(p.get_value_at_time(t) or 0) > 0 for t in ts]); I = np.array([it.get_value(t) for t in ts])
mx = np.nanmax(I)
# "ch": trecho surdo de ≥40 ms com centroide 2,2–4,5 kHz (o s fica acima), seguido de vogal
res = []; k = 0
while k < len(ts):
    if not vz[k] and I[k] > mx - 35 and 2200 < cen(ts[k]) < 4500:
        j = k
        while j < len(ts) and not vz[j] and I[j] > mx - 40: j += 1
        if (j - k) * 5 >= 40 and j < len(ts) and vz[j]:
            e = j
            while e < len(ts) and vz[e]: e += 1
            # vogal: do início da voz até a queda de intensidade do g (mínimo nos primeiros 160 ms)
            fim = j + min(e - j, 32); g = j + 6 + int(np.argmin(I[j + 6:fim])) if fim - j > 8 else fim
            a, b = j + (g - j) // 4, j + 3 * (g - j) // 4 + 1
            F1 = np.nanmedian([fo.get_value_at_time(1, ts[q]) for q in range(a, b)])
            res.append(f"{ts[j]:.2f}s F1 {F1:.0f} ({(g - j) * 5} ms)")
        k = j + 1
    else: k += 1
print(" | ".join(res))
