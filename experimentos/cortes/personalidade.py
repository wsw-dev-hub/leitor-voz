import numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
D = "/home/claude/persona/"
def carregar(n):
    x, sr = sf.read(D + n + ".wav"); return (x if x.ndim == 1 else x.mean(1)).astype(np.float64), sr
def frases(x, sr):
    h = int(sr*0.01); e = np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0, len(x)-h, h)])
    fala = e > e.max()*10**(-45/20); seg = []; ini = None; sil = 0
    for i, f in enumerate(fala):
        if f:
            if ini is None: ini = i
            sil = 0; fim = i
        elif ini is not None:
            sil += 1
            if sil > 20: seg.append((ini*h, (fim+1)*h)); ini = None
    if ini is not None: seg.append((ini*h, (fim+1)*h))
    return seg
def ltas(x, sr):
    # espectro médio em bandas de 1/3 de oitava (100 Hz–8 kHz), só trechos com fala
    n = 1024; w = np.hanning(n); P = []
    lim = np.max(np.abs(x)) * 10**(-40/20)
    for i in range(0, len(x)-n, n//2):
        s = x[i:i+n]
        if np.sqrt(np.mean(s**2)) > lim * 0.3: P.append(np.abs(np.fft.rfft(s*w))**2)
    P = np.mean(P, axis=0); f = np.fft.rfftfreq(n, 1/sr)
    cent = 100 * 2**(np.arange(0, 19)/3)
    return np.array([10*np.log10(np.mean(P[(f >= c/2**(1/6)) & (f < c*2**(1/6))]) + 1e-20) for c in cent])
def medidas(x, sr):
    snd = parselmouth.Sound(x, sr)
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=45, pitch_ceiling=500, voicing_threshold=0.35); f = p.selected_array["frequency"]; v = f[f > 0]
    st = 12*np.log2(v/100)
    fo = snd.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5500)
    ts = p.xs()[f > 0]
    F = [np.nanmedian([fo.get_value_at_time(k, t) for t in ts]) for k in (1, 2, 3)]
    h = snd.to_harmonicity_cc(time_step=0.01, minimum_pitch=50).values[0]; h = h[h > -100]
    pp = call(snd, "To PointProcess (periodic, cc)", 45, 500)
    jit = call(pp, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3) * 100
    shi = call([snd, pp], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6) * 100
    mf = snd.to_mfcc(number_of_coefficients=12).to_array()[1:13]  # sem a energia
    inten = snd.to_intensity(minimum_pitch=50).values[0]; inten = inten[inten > np.max(inten) - 30]
    return dict(med=np.median(v), p5=np.percentile(st, 5), p95=np.percentile(st, 95), F=F, hnr=np.mean(h), jit=jit, shi=shi, mfcc=mf.mean(axis=1), dB=np.mean(inten), dur=len(x)/sr, ltas=ltas(x, sr))
def faixa_antes(x, sr):
    # faixa de tom (p5–p95, semitons) nos primeiros 70% de cada frase: o "corpo" da frase, antes da subida
    out = []
    for a, b in frases(x, sr):
        y = x[a:a + int(0.7*(b-a))]; p = parselmouth.Sound(y, sr).to_pitch_ac(time_step=0.01, pitch_floor=45, pitch_ceiling=500, voicing_threshold=0.35)
        f = p.selected_array["frequency"]; v = 12*np.log2(f[f > 0]/100)
        if len(v) > 10: out.append(np.percentile(v, 95) - np.percentile(v, 5))
    return np.mean(out)
def cos(a, b): return float(np.dot(a, b)/np.linalg.norm(a)/np.linalg.norm(b))
print("Diferença entre perguntas COM e SEM a subida (régua: SEM × afirmações = variação natural da própria voz)\n")
for P in ["padrao", "contadora-historias", "locutor-radio"]:
    xc, sr = carregar(f"{P}-perg-com"); xs, _ = carregar(f"{P}-perg-sem"); xa, _ = carregar(f"{P}-afirm")
    c, s, a = medidas(xc, sr), medidas(xs, sr), medidas(xa, sr)
    print(f"== {P}")
    print(f"  duração           com {c['dur']:.2f}s  sem {s['dur']:.2f}s  (dif {c['dur']-s['dur']:+.3f}s)")
    print(f"  volume médio      com {c['dB']:.1f}  sem {s['dB']:.1f} dB (dif {c['dB']-s['dB']:+.1f})   | natural (sem×afirm) {s['dB']-a['dB']:+.1f}")
    print(f"  espectro médio    dif com×sem {np.sqrt(np.mean((c['ltas']-s['ltas'])**2)):.2f} dB      | natural {np.sqrt(np.mean((s['ltas']-a['ltas'])**2)):.2f} dB")
    print(f"  timbre (MFCC)     semelhança com×sem {cos(c['mfcc'], s['mfcc']):.4f}   | natural {cos(s['mfcc'], a['mfcc']):.4f}")
    print(f"  formantes F1/F2/F3 com {c['F'][0]:.0f}/{c['F'][1]:.0f}/{c['F'][2]:.0f}  sem {s['F'][0]:.0f}/{s['F'][1]:.0f}/{s['F'][2]:.0f}  afirm {a['F'][0]:.0f}/{a['F'][1]:.0f}/{a['F'][2]:.0f}")
    print(f"  HNR               com {c['hnr']:.1f}  sem {s['hnr']:.1f}  afirm {a['hnr']:.1f} dB")
    print(f"  jitter / shimmer  com {c['jit']:.2f}% / {c['shi']:.1f}%   sem {s['jit']:.2f}% / {s['shi']:.1f}%   afirm {a['jit']:.2f}% / {a['shi']:.1f}%")
    print(f"  tom mediano       com {c['med']:.0f}  sem {s['med']:.0f}  afirm {a['med']:.0f} Hz  (dif com×sem {12*np.log2(c['med']/s['med']):+.1f} st)")
    print(f"  faixa geral p5–p95 com {c['p95']-c['p5']:.1f}  sem {s['p95']-s['p5']:.1f}  afirm {a['p95']-a['p5']:.1f} st | teto p95 com {c['p95']:+.1f} sem {s['p95']:+.1f} afirm {a['p95']:+.1f} (st sobre 100 Hz)")
    print(f"  faixa no corpo da frase (70% iniciais) com {faixa_antes(xc, sr):.1f}  sem {faixa_antes(xs, sr):.1f}  afirm {faixa_antes(xa, sr):.1f} st")
