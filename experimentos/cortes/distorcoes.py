import json, numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
SR = 24000
casos = json.load(open("/tmp/dist-casos.json"))
def ler(n): x, _ = sf.read(n); return x.astype(np.float64)
def passa_altas(x, fc=4000):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); X[f < fc] = 0; return np.fft.irfft(X, len(x))
def estalos(y, ref):
    """picos agudos isolados (> 8× o RMS local de 10 ms nos agudos) que não existem no original"""
    hy, hr = passa_altas(y), passa_altas(ref); n = 240; c = 0
    for i in range(0, len(y) - n, n):
        ly = np.sqrt(np.mean(hy[max(0, i-480):i+720]**2)) + 1e-9
        if np.max(np.abs(hy[i:i+n])) > 8*ly and not np.max(np.abs(hr[i:i+n])) > 8*(np.sqrt(np.mean(hr[max(0, i-480):i+720]**2)) + 1e-9): c += 1
    return c
def envelope(z): n = 120; return np.array([10*np.log10(np.mean(z[i:i+n]**2) + 1e-12) for i in range(0, len(z) - n, n)])
def vozeado(z):
    p = parselmouth.Sound(z, SR).to_pitch_ac(time_step=0.005, pitch_floor=45, pitch_ceiling=500, voicing_threshold=0.35)
    return p.selected_array["frequency"]
def mfcc(z):
    m = parselmouth.Sound(z, SR).to_mfcc(number_of_coefficients=13, window_length=0.025, time_step=0.005).to_array()
    return m[1:14].T  # sem c0 (energia)
def mcd(a, b):
    n = min(len(a), len(b)); d = a[:n] - b[:n]
    return (10/np.log(10)) * np.sqrt(2*np.sum(d**2, axis=1))
def sub_harm(z, f0):
    """energia em f0/2 (voz dupla / 'eco' uma oitava abaixo) relativa à energia em f0, em dB, média nos quadros com voz"""
    out = []; n = 960; hop = 120
    for q, f in enumerate(f0):
        if f <= 0: continue
        i = q*hop - n//2
        if i < 0 or i + n > len(z): continue
        S = np.abs(np.fft.rfft(z[i:i+n]*np.hanning(n)))**2; fr = np.fft.rfftfreq(n, 1/SR)
        e = lambda c: S[(fr > c*0.9) & (fr < c*1.1)].sum() + 1e-15
        out.append(10*np.log10(e(f/2)/e(f)))
    return np.mean(out) if out else np.nan
linhas = []; tot = {}
for nome, c in casos.items():
    sem, app = ler(f"/tmp/{nome}-sem.wav"), ler(f"/tmp/{nome}-app.wav")
    try: pr = ler(f"/tmp/{nome}-praat.wav")
    except Exception: pr = None
    a = max(0, c["ini3"] - 480); r = slice(a, len(sem))
    s, p_, q = sem[r], app[r], (pr[r] if pr is not None else None)
    f0s, f0a = vozeado(s), vozeado(p_)
    # consoantes surdas: quadros sem voz no original, com energia de fala e centroide agudo (s, ch, t, f)
    n = 120; mud = 0; surd = 0
    for k in range(0, len(s) - n, n):
        qq = k // 120
        if qq < len(f0s) and f0s[qq] > 0: continue
        seg = s[k:k+n]
        if np.sqrt(np.mean(seg**2)) < 0.003: continue
        surd += 1
        if np.max(np.abs(p_[k:k+n] - seg)) > 1e-4: mud += 1
    # volume: quadros de 5 ms com voz em que o volume difere > 6 dB do original
    ea, es = envelope(p_), envelope(s); m = min(len(ea), len(es)); vz = np.array([f0s[min(len(f0s)-1, k)] > 0 for k in range(m)])
    salto_vol = int(np.sum((np.abs(ea[:m] - es[:m]) > 6) & vz))
    # timbre quadro a quadro (MCD) nos quadros com voz; referência: Praat
    ms_, ma = mfcc(s), mfcc(p_)
    vzm = np.array([f0s[min(len(f0s)-1, k)] > 0 for k in range(min(len(ms_), len(ma)))])
    mcd_app = np.mean(mcd(ma, ms_)[vzm]) if vzm.any() else np.nan
    mcd_pr = np.mean(mcd(mfcc(q), ms_)[vzm[:min(len(mfcc(q)), len(ms_))]]) if q is not None else np.nan
    # harmonicidade e sub-harmônicos
    h = lambda z: np.mean([v for v in parselmouth.Sound(z, SR).to_harmonicity_cc(time_step=0.01, minimum_pitch=50).values[0] if v > -100])
    sh_s, sh_a = sub_harm(s, f0s), sub_harm(p_, f0a)
    # saltos de tom > 4 st entre quadros vizinhos de 10 ms
    def saltos(z):
        f = parselmouth.Sound(z, SR).to_pitch_ac(time_step=0.01, pitch_floor=45, pitch_ceiling=500, voicing_threshold=0.35).selected_array["frequency"]
        return sum(1 for i in range(len(f)-1) if f[i] > 0 and f[i+1] > 0 and abs(12*np.log2(f[i+1]/f[i])) > 4)
    linhas.append((c["frase"][-34:], estalos(p_, s), f"{mud}/{surd}", salto_vol, mcd_app, mcd_pr, h(s), h(p_), sh_s, sh_a, saltos(s), saltos(p_)))
print(f"{'fim da pergunta':36s} {'estalos':>7s} {'surdas mudadas':>14s} {'volume>6dB':>10s} {'MCD app':>8s} {'MCD Praat':>9s} {'HNR orig→app':>13s} {'sub-harm. orig→app':>18s} {'saltos tom':>11s}")
for l in linhas:
    print(f"{l[0]:36s} {l[1]:7d} {l[2]:>14s} {l[3]:10d} {l[4]:8.2f} {l[5]:9.2f} {l[6]:6.1f}→{l[7]:5.1f} {l[8]:8.1f}→{l[9]:6.1f} dB {l[10]:5d}→{l[11]:<3d}")
