import json, numpy as np, soundfile as sf, parselmouth, librosa
SR = 24000
casos = json.load(open("/tmp/dist-casos.json"))
def ler(n): x, _ = sf.read(n); return x.astype(np.float64)
def f0de(z, step=0.005):
    return parselmouth.Sound(z, SR).to_pitch_ac(time_step=step, pitch_floor=45, pitch_ceiling=500, voicing_threshold=0.35).selected_array["frequency"]
def mcep(z):
    # cepstro mel padrão (25 ms, passo 5 ms, 24 bandas, 13 coef. sem c0) para a distância MCD
    M = librosa.feature.mfcc(y=z.astype(np.float32), sr=SR, n_mfcc=14, n_fft=600, hop_length=120, n_mels=24, center=False)
    return M[1:14].T
def mcd(a, b):
    n = min(len(a), len(b)); d = a[:n] - b[:n]; return (10/np.log(10)) * np.sqrt(2*np.sum(d**2, axis=1))
def hp(x, fc=4000):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); X[f < fc] = 0; return np.fft.irfft(X, len(x))
def estalos(y, ref):
    hy, hr = hp(y), hp(ref); n = 240; c = 0
    for i in range(0, len(y) - n, n):
        ly = np.sqrt(np.mean(hy[max(0, i-480):i+720]**2)) + 1e-9; lr = np.sqrt(np.mean(hr[max(0, i-480):i+720]**2)) + 1e-9
        if np.max(np.abs(hy[i:i+n])) > 8*ly and not np.max(np.abs(hr[i:i+n])) > 8*lr: c += 1
    return c
def env(z): n = 120; return np.array([10*np.log10(np.mean(z[i:i+n]**2) + 1e-12) for i in range(0, len(z) - n, n)])
def sub_harm(z):
    f0 = f0de(z, 0.005); out = []; n = 960; hop = 120
    for q, f in enumerate(f0):
        if f <= 0: continue
        i = q*hop - n//2
        if i < 0 or i + n > len(z): continue
        S = np.abs(np.fft.rfft(z[i:i+n]*np.hanning(n)))**2; fr = np.fft.rfftfreq(n, 1/SR)
        e = lambda c: S[(fr > c*0.93) & (fr < c*1.07)].sum() + 1e-15
        out.append(10*np.log10(e(f/2)/e(f)))
    return np.percentile(out, 90) if out else np.nan  # pior 10% dos quadros
def surdas(s, y):
    """consoantes surdas (sem voz, com energia): quanto delas foi alterado (energia da diferença em relação à delas)"""
    f0 = f0de(s); n = 120; tot = 0; alt = 0
    for k in range(0, len(s) - n, n):
        q = k // 120
        if q < len(f0) and f0[q] > 0: continue
        seg = s[k:k+n]; e = np.mean(seg**2)
        if e < 1e-5: continue
        tot += 1
        if 10*np.log10(np.mean((y[k:k+n] - seg)**2)/e + 1e-12) > -20: alt += 1  # diferença acima de −20 dB = audível
    return alt, tot
def metr(s, y):
    f0 = f0de(s); e1, e0 = env(y), env(s); m = min(len(e1), len(e0))
    vz = np.array([f0[min(len(f0)-1, k)] > 0 for k in range(m)])
    vol = int(np.sum((np.abs(e1[:m] - e0[:m]) > 6) & vz))
    buracos = int(np.sum((e1[:m] - e0[:m] < -6) & vz))
    a, b = mcep(s), mcep(y); vm = np.array([f0[min(len(f0)-1, k)] > 0 for k in range(min(len(a), len(b)))])
    return dict(est=estalos(y, s), vol=vol, bur=buracos, mcd=np.mean(mcd(b, a)[vm]), sh=sub_harm(y), surd=surdas(s, y))
print(f"{'fim da pergunta':36s} | {'estalos':^9s} | {'buracos >6 dB':^13s} | {'MCD (dB)':^11s} | {'sub-harmônico p90':^19s} | {'surdas alteradas':^17s}")
print(f"{'':36s} | {'app praat':^9s} | {'app  praat':^13s} | {'app  praat':^11s} | {'orig  app  praat':^19s} | {'app    praat':^17s}")
agg = {"app": [], "praat": []}
for nome, c in casos.items():
    s0 = ler(f"/tmp/{nome}-sem.wav"); a = max(0, c["ini3"] - 480)
    s = s0[a:]; y = ler(f"/tmp/{nome}-app.wav")[a:]; z = ler(f"/tmp/{nome}-praat.wav")[a:len(s0)]
    if len(z) < len(s): z = np.pad(z, (0, len(s) - len(z)))
    A, P = metr(s, y), metr(s, z); so = sub_harm(s)
    agg["app"].append(A); agg["praat"].append(P)
    print(f"{c['frase'][-36:]:36s} | {A['est']:3d} {P['est']:4d}  | {A['bur']:4d} {P['bur']:5d}    | {A['mcd']:4.1f} {P['mcd']:5.1f}  | {so:5.0f} {A['sh']:5.0f} {P['sh']:5.0f}  | {A['surd'][0]:2d}/{A['surd'][1]:<3d} {P['surd'][0]:3d}/{P['surd'][1]:<3d}")
for k in ["app", "praat"]:
    L = agg[k]
    print(f"TOTAL {k:6s}: estalos {sum(x['est'] for x in L)}, buracos {sum(x['bur'] for x in L)}, MCD médio {np.mean([x['mcd'] for x in L]):.2f} dB, surdas alteradas {sum(x['surd'][0] for x in L)}/{sum(x['surd'][1] for x in L)}")
