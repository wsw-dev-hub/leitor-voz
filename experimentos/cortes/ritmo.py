# duration_delta do Phonon x velocidade mudada depois (WSOLA, a mesma conta de esticar em audio.ts).
import glob, re, numpy as np, parselmouth
from parselmouth.praat import call
SR = 24000; D = "/home/claude/ritmo"
def esticar(x, fator):
    n = max(64, int(round(SR * 0.03)) & ~1); hs = n // 2; ha = hs / fator; tol = int(round(SR * 0.008))
    jan = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / n); saida = int(round(len(x) * fator))
    y = np.zeros(saida + n); w = np.zeros(saida + n); xp = np.concatenate([x, np.zeros(n + tol + hs)]); ant = 0; k = 0
    while k * hs < saida:
        nom = int(round(k * ha)); ini = nom
        if k > 0:
            alvo = xp[ant + hs: ant + 2 * hs: 2]; melhor = -np.inf
            for d in range(-tol, tol + 1):
                c = nom + d
                if c < 0: continue
                s = float(np.dot(alvo, xp[c: c + hs: 2]))
                if s > melhor: melhor, ini = s, c
        y[k * hs: k * hs + n] += xp[ini: ini + n] * jan; w[k * hs: k * hs + n] += jan; ant = ini; k += 1
    return np.where(w[:saida] > 1e-3, y[:saida] / np.maximum(w[:saida], 1e-3), 0)
def fala(x):
    h = 240; e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)]); i = np.where(20 * np.log10(e / e.max() + 1e-9) > -40)[0]
    return (i[-1] - i[0] + 1) * h / SR
def hnr(x): return call(parselmouth.Sound(x, SR).to_harmonicity_cc(0.01, 60, 0.1, 1.0), "Get mean", 0, 0)
ler = lambda a: np.fromfile(a, "<f4").astype(np.float64)
deltas = sorted({float(re.search(r"_d(-?[\d.]+)\.f32", a).group(1)) for a in glob.glob(f"{D}/*.f32")})
frases = sorted({int(re.search(r"/f(\d+)_", a).group(1)) for a in glob.glob(f"{D}/*.f32")})
base = {i: ler(f"{D}/f{i}_d0.0.f32") if glob.glob(f"{D}/f{i}_d0.0.f32") else ler(f"{D}/f{i}_d0.f32") for i in frases}
print("duration_delta   duração (relativa ao 0)   HNR")
res = {}
for d in deltas:
    tag = str(d).rstrip("0").rstrip(".") if d != 0 else "0"
    arqs = {i: glob.glob(f"{D}/f{i}_d{tag}.f32") or glob.glob(f"{D}/f{i}_d{d}.f32") for i in frases}
    rel = [fala(ler(arqs[i][0])) / fala(base[i]) for i in frases]; h = [hnr(ler(arqs[i][0])) for i in frases]
    res[d] = (np.mean(rel), np.mean(h))
    print(f"   {d:+.1f}          {np.mean(rel):.2f}  (de {min(rel):.2f} a {max(rel):.2f})          {np.mean(h):5.1f} dB")
print("\nWSOLA sobre o 0 (velocidade mudada depois)")
for v in (0.9, 0.8, 1.1):
    f = 1 / v; h = [hnr(esticar(base[i], f)) for i in frases]
    print(f"   velocidade {int(v*100)}%  duração ×{f:.2f}   HNR {np.mean(h):5.1f} dB")
