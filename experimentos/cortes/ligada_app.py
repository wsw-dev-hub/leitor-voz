import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth
from scipy.signal import butter, sosfiltfilt
from tipos import segmentos
SR = 24000
frs = [l.strip() for l in open("/home/claude/ligada/frases.txt")]
def cauda(y):
    lo = sosfiltfilt(butter(4, [80, 2500], "bandpass", fs=SR, output="sos"), y)
    h = 120; e = np.array([10*np.log10(np.mean(lo[i:i+h]**2)+1e-12) for i in range(0, len(lo)-h, h)])
    ref = e.max(); fortes = np.nonzero(e > ref - 30)[0]; n = fortes[-1] + 1
    w0 = max(0, n - 50)  # 250 ms antes do fim da fala
    kmin = w0 + int(np.argmin(e[w0:n-4]))          # oclusão do d/t (vale de energia)
    forte = [k for k in range(kmin, n) if e[k] > ref - 30]
    snd = parselmouth.Sound(y, SR); fo = snd.to_formant_burg(time_step=0.0025, max_number_of_formants=5, maximum_formant=5000)
    ts = [(k*h + h/2)/SR for k in forte]; ts = ts[len(ts)//5: 4*len(ts)//5 + 1] or ts
    return len(forte)*h/SR*1000, np.nanmedian([fo.get_value_at_time(1, t) for t in ts]), np.nanmedian([fo.get_value_at_time(2, t) for t in ts])
res = {}
for arq in sys.argv[1:]:
    x, _ = sf.read(arq); x = x.astype(np.float64); seg = segmentos(x)
    res[arq] = [cauda(x[a:b]) for a, b in seg]
print(f"{'':30s}" + "".join(f"{a.split('/')[-1][:-4]:>26s}" for a in sys.argv[1:]))
for i, fr in enumerate(frs):
    print(f"{fr:30s}" + "".join(f"   {res[a][i][0]:4.0f}ms F1 {res[a][i][1]:4.0f} F2 {res[a][i][2]:4.0f}" for a in sys.argv[1:]))
