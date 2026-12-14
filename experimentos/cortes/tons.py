import numpy as np, soundfile as sf, parselmouth, librosa
SR = 24000
def ler(n): x, _ = sf.read(n); return (x if x.ndim == 1 else x.mean(1)).astype(np.float64)
def frases(x):
    h = int(SR*0.01); e = np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0, len(x)-h, h)])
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
def f0(z): return parselmouth.Sound(z, SR).to_pitch_ac(time_step=0.01, pitch_floor=45, pitch_ceiling=500, voicing_threshold=0.35).selected_array["frequency"]
def st(v): return 12*np.log2(v/100)
com, sem, af = ler(__import__("sys").argv[1] if len(__import__("sys").argv) > 1 else "/home/claude/amostras73/perguntas-nova-versao.wav"), ler("/home/claude/amostras73/perguntas-sem-ajuste.wav"), ler("/home/claude/amostras73/afirmacoes.wav")
# faixa natural da Santa (afirmações): mediana e teto (p95)
fa = np.concatenate([f0(af[a:b]) for a, b in frases(af)]); fa = st(fa[fa > 0])
print(f"Santa em afirmações: tom mediano {100*2**(np.median(fa)/12):.0f} Hz | teto p95 {100*2**(np.percentile(fa,95)/12):.0f} Hz | p99 {100*2**(np.percentile(fa,99)/12):.0f} Hz\n")
nomes = ["Vem?", "Sério?", "Chegou?", "Ele já chegou do trabalho?", "Você sabe onde ele mora?", "A reunião foi cancelada?", "Longa (…jantar?)", "Longa (…guarda?) [penúltima]", "Longa com o que [última]"]
print(f"{'pergunta':30s} {'tom mediano':>13s} {'desvio médio':>13s} {'corpo da frase':>16s} {'pico final':>12s} {'acima do teto':>14s} {'MCD':>5s} {'% mudado':>8s}")
for (a, b), (c, d), n in zip(frases(sem), frases(com), nomes):
    s, y = sem[a:b], com[c:d]; m = min(len(s), len(y)); s, y = s[:m], y[:m]
    fs_, fy = f0(s), f0(y); k = min(len(fs_), len(fy)); fs_, fy = fs_[:k], fy[:k]
    ambos = (fs_ > 0) & (fy > 0)
    dif = st(fy[ambos]) - st(fs_[ambos])
    corpo = np.arange(k) < 0.7*k
    dc = st(fy[ambos & corpo]) - st(fs_[ambos & corpo])
    fin = fy[int(0.7*k):]; fin = fin[fin > 0]
    pf = 100*2**(np.percentile(st(fin), 90)/12) if len(fin) else np.nan
    teto = 100*2**(np.percentile(fa, 95)/12)
    A = librosa.feature.mfcc(y=s.astype(np.float32), sr=SR, n_mfcc=14, n_fft=600, hop_length=120, n_mels=24, center=False)[1:].T
    B = librosa.feature.mfcc(y=y.astype(np.float32), sr=SR, n_mfcc=14, n_fft=600, hop_length=120, n_mels=24, center=False)[1:].T
    q = min(len(A), len(B)); mc = np.mean((10/np.log(10))*np.sqrt(2*np.sum((A[:q]-B[:q])**2, axis=1)))
    mud = np.mean(np.abs(y - s) > 1e-4) * 100
    print(f"{n:30s} {100*2**(np.median(st(fs_[fs_>0]))/12):5.0f}→{100*2**(np.median(st(fy[fy>0]))/12):3.0f} Hz {np.mean(np.abs(dif)):+9.1f} st {np.mean(dc):+8.1f} st (±{np.std(dc):.1f}) {pf:8.0f} Hz {pf-teto:+10.0f} Hz {mc:6.1f} {mud:7.0f}%")
