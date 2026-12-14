# Medidas e amostra do filtro novo (protótipo 7). O chiado é medido no trecho que o detector achou na
# gravação de hoje (mesmo trecho nas três versões), em dB relativos aos 80 ms de vogal antes dele.
import sys, json; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
exec(open("/home/claude/cortes/caneta_filtro7.py").read().split("if __name__")[0])
fr = open("/home/claude/caneta/frases.txt").read().splitlines(); fons = json.load(open("/home/claude/caneta/fon.json"))
def trecho(x, desde):
    J = SR // 100; n = len(x) // J
    lf = sosfiltfilt(butter(2, 1500, "lowpass", fs=SR, output="sos"), x); hf = sosfiltfilt(butter(4, 2500, "highpass", fs=SR, output="sos"), x)
    E = lambda s: np.array([np.mean(s[i*J:(i+1)*J] ** 2) for i in range(n)]); et, el, eh = E(x), E(lf), E(hf); mx = et.max()
    fimS = max(i for i in range(n) if et[i] > mx * 10 ** (-4.5)); d = int(desde * SR) // J
    chi = lambda i: eh[i] > el[i] and et[i] > mx * 1e-4
    b = fimS
    while not chi(b): b -= 1
    a = b
    while a - 1 >= d and (chi(a - 1) or chi(a - 2)): a -= 1 if chi(a - 1) else 2
    return a * J, (b + 1) * J
def nivel(y, a, b):
    ag = sosfiltfilt(butter(4, 3000, "highpass", fs=SR, output="sos"), y); J = SR // 100
    ref = np.sqrt(np.mean(y[a - 8 * J:a] ** 2)); h = 4 * J
    med = 20 * np.log10(np.sqrt(np.mean(ag[a:b] ** 2)) / ref); pior = max(20 * np.log10(np.sqrt(np.mean(ag[i:i + h] ** 2)) / ref) for i in range(a, b - h + 1, J))
    return med, pior, 20 * np.log10(np.sqrt(np.mean(y[:a] ** 2)) + 1e-12), np.max(np.abs(y[:a - 2 * J] - y0[:a - 2 * J])) if False else 0
for i in (1, 2, 3):
    x, _ = sf.read(f"/home/claude/caneta/app/f{i}.wav"); w, t = replica(fons[i - 1]); a, b = trecho(x, mapear(w, t, x))
    print(f"{fr[i-1]} — chiado {a/SR:.2f}–{b/SR:.2f} s ({(b-a)/SR*1000:.0f} ms)")
    for rot, pasta in [("hoje", "app"), ("filtro anterior", "filtro"), ("filtro novo", "filtro7")]:
        y, _ = sf.read(f"/home/claude/caneta/{pasta}/f{i}.wav"); m, p, _, _ = nivel(y, a, b)
        igual = np.max(np.abs(y[:a - SR // 100] - x[:a - SR // 100]))
        print(f"   {rot:16s} acima de 3 kHz: média {m:+6.1f} dB, pior trecho de 40 ms {p:+6.1f} dB | antes do chiado, diferença máx. para hoje: {igual:.1e}")
# amostra
pausa = np.zeros(int(0.8 * SR)); out = []; txt = []; tt = 0.0
def add(y, rot):
    global tt
    txt.append(f"{int(tt // 60)}:{tt % 60:05.2f}  {rot}"); out.extend([y, pausa]); tt += (len(y) + len(pausa)) / SR
for i in (1, 3, 2):
    for rot, pasta in [("hoje", "app"), ("filtro anterior", "filtro"), ("filtro novo", "filtro7")]:
        y, _ = sf.read(f"/home/claude/caneta/{pasta}/f{i}.wav"); add(y, f"“{fr[i-1]}” — {rot}")
ref = np.sqrt(np.mean(sf.read("/home/claude/caneta/app/f3.wav")[0] ** 2))
for k, nome in [(8, "Foi a vida."), (6, "Ela é a mais bonita.")]:
    for suf, rot in [("", "hoje (réplica)"), ("-filtro", "filtro novo (réplica)")]:
        y, _ = sf.read(f"/home/claude/caneta/replica/n{k}{suf}.wav"); y0, _ = sf.read(f"/home/claude/caneta/replica/n{k}.wav")
        add(y * ref / np.sqrt(np.mean(y0 ** 2)), f"“{nome}” — {rot}")
sf.write("/home/claude/caneta-chiado-v2.wav", np.concatenate(out).astype(np.float32), SR)
open("/home/claude/caneta-chiado-v2.txt", "w").write("Fim de “caneta” (e de outras palavras com o mesmo fim alongado): hoje × filtro anterior × filtro novo\n(gravações do app; as duas últimas frases são da réplica do motor)\n\n" + "\n".join(txt) + "\n")
print("\n".join(txt))
