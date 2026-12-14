import sys; sys.path.insert(0, "/tmp/tts-lab")
import numpy as np, librosa
from exp import fonemas, sintetiza, SR
ws = ["pare", "limites", "vento", "medo", "noite", "deve", "mente", "pode", "momento", "sentido"]
def final(ps, modo):
    # troca só a vogal átona final da última palavra antes do ponto
    corpo, ult = ps.rstrip(".").rsplit(" ", 1)
    import re
    m = re.search(r"(y|ʊ)(s?)$", ult)
    if not m or modo == "A": return ps
    v = {"y": "i", "ʊ": "u"}[m.group(1)]
    if modo == "C": v = "ˌ" + v
    return f"{corpo} {ult[:m.start()]}{v}{m.group(2)}."
def medir(x):
    j = 240; e = np.array([np.sqrt((x[i:i+j]**2).mean()) for i in range(0, len(x)-j, j)])
    fim = np.where(e > e.max() * 10**(-40/20))[0][-1] * j + j
    y = x[max(0, fim - int(0.2 * SR)):fim]  # últimos 200 ms de fala
    f0, voz, prob = librosa.pyin(y, fmin=60, fmax=300, sr=SR, frame_length=1024, hop_length=120)
    nivel = 20*np.log10(np.sqrt((y**2).mean()) / (e.max()) + 1e-9)
    return 100 * np.nanmean(voz), nivel
print(f'{"":10s}{"A atual: vozeado / nível":>28s}{"B i/u":>22s}{"C ˌi/ˌu":>22s}')
tot = {m: [] for m in "ABC"}
for w in ws:
    base = fonemas(f"Então ele disse: {w}.")
    lin = []
    for m in "ABC":
        v, n = medir(sintetiza(final(base, m), "pm_santa", 0.9, 1.3)); tot[m].append((v, n)); lin.append(f"{v:5.0f}% {n:6.1f} dB")
    print(f"{w:10s}" + "".join(f"{s:>22s}" for s in lin))
print(f'{"média":10s}' + "".join(f"{np.mean([a for a,_ in tot[m]]):>15.0f}% {np.mean([b for _,b in tot[m]]):5.1f} dB" for m in "ABC"))
