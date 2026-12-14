# Medições do A/B Santa x Phonon (arquivos gravados no laboratório por lab-ab.cjs).
# Por frase e por voz: duração da fala, nitidez da voz (HNR), jitter, shimmer, tom mediano, faixa
# de tom (p10–p90, semitons), maior salto de tom entre trechos com voz e velocidade do deslize.
import sys, glob, os, re
import numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
D = sys.argv[1]
frases = open(os.path.join(D, "frases.txt")).read().splitlines()
def medir(arq):
    x, sr = sf.read(arq); x = x.astype(np.float64)
    h = int(sr * 0.01); e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)])
    fala = np.where(20 * np.log10(e / e.max() + 1e-9) > -40)[0]
    dur = (fala[-1] - fala[0] + 1) * 0.01 if len(fala) else 0
    s = parselmouth.Sound(x, sr)
    hnr = call(s.to_harmonicity_cc(0.01, 60, 0.1, 1.0), "Get mean", 0, 0)
    pp = call(s, "To PointProcess (periodic, cc)", 60, 400)
    jit = call(pp, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3) * 100
    shi = call([s, pp], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6) * 100
    f = s.to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=400).selected_array["frequency"]
    v = f > 0; st = np.where(v, 12 * np.log2(np.maximum(f, 1) / 100), np.nan)
    med = np.nanmedian(st); p10, p90 = np.nanpercentile(st, [10, 90])
    runs = []; k = 0
    while k < len(st):
        if v[k]:
            j = k
            while j < len(st) and v[j]: j += 1
            if j - k >= 4: runs.append((k, j))
            k = j
        else: k += 1
    saltos = [abs(np.median(st[b:b + 3]) - np.median(st[e1 - 3:e1])) for (a, e1), (b, e2) in zip(runs[:-1], runs[1:]) if b - e1 <= 30]
    desl = 0
    for a, b in runs:
        if b - a >= 8:
            sm = np.convolve(st[a:b], np.ones(6) / 6, "valid"); desl = max(desl, np.max(np.abs(np.diff(sm))) / 0.005)
    return dict(dur=dur, hnr=hnr, jit=jit, shi=shi, tom=100 * 2 ** (med / 12), faixa=p90 - p10, salto=max(saltos) if saltos else 0, desl=desl)
vozes = sorted({re.sub(r"^f\d+-|\.wav$", "", os.path.basename(a)) for a in glob.glob(os.path.join(D, "f*-*.wav"))}, key=lambda v: (v != "santa", v))
tab = {v: [] for v in vozes}
for i, fr in enumerate(frases, 1):
    print(f"\n{i}. {fr}")
    for v in vozes:
        a = os.path.join(D, f"f{i}-{v}.wav")
        if not os.path.exists(a): continue
        m = medir(a); tab[v].append(m)
        print(f"   {v:8s} {m['dur']:4.1f} s  HNR {m['hnr']:5.1f} dB  jitter {m['jit']:4.2f}%  shimmer {m['shi']:5.2f}%  tom {m['tom']:4.0f} Hz  faixa {m['faixa']:4.1f} st  maior salto {m['salto']:4.1f} st  deslize {m['desl']:4.0f} st/s")
print("\nMédias")
for v in vozes:
    r = tab[v]
    if not r: continue
    g = lambda k: np.mean([x[k] for x in r])
    print(f"   {v:8s} {g('dur'):4.1f} s  HNR {g('hnr'):5.1f} dB  jitter {g('jit'):4.2f}%  shimmer {g('shi'):5.2f}%  tom {g('tom'):4.0f} Hz  faixa {g('faixa'):4.1f} st  maior salto {g('salto'):4.1f} st  deslize {g('desl'):4.0f} st/s")
