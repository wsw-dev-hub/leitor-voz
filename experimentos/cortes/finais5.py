import sys; sys.path.insert(0, "/tmp/tts-lab")
import numpy as np, librosa
from exp import fonemas, sintetiza, SR
exec(open("/home/claude/cortes/finais3.py").read().split("def medir")[1].join(["def medir",""]) if False else "")
def voz_final(y, sr):
    f0, voz, _ = librosa.pyin(y, fmin=60, fmax=300, sr=sr, frame_length=1024, hop_length=120)
    return 100 * np.nanmean(voz)
def finais(x, sr, min_pausa=0.35):
    iv = librosa.effects.split(x, top_db=35, frame_length=int(0.03*sr), hop_length=int(0.01*sr))
    blocos = [list(iv[0])]
    for a, b in iv[1:]:
        if (a - blocos[-1][1]) / sr < min_pausa: blocos[-1][1] = b
        else: blocos.append([a, b])
    return [voz_final(x[max(a, b - int(0.2*sr)):b], sr) for a, b in blocos if (b - a) / sr > 0.6]
# humano: narração de referência (3 trechos de 40 s)
h = []
for t in (120, 700, 1400):
    y, _ = librosa.load("/home/claude/referencia/ref24.wav", sr=SR, offset=t, duration=40); h += finais(y, SR)
print(f"narrador humano (pt-BR): fim de frase vozeado em {np.mean(h):.0f}% dos 200 ms finais ({len(h)} frases)")
FR = "O vento mudou de repente. Ninguém sabia o que fazer naquele momento. Então ele disse: pare. Cada decisão tem o seu peso. Conhecer os limites é o primeiro passo. A noite caiu sobre a cidade inteira."
for voz, k in (("pm_santa", 1.3), ("pm_santa", 1.0), ("pm_alex", 1.0), ("pm_alex", 1.3)):
    vs = []
    for f in FR.split(". "):
        x = sintetiza(fonemas(f.rstrip(".") + "."), voz, 0.9, k); vs += finais(np.concatenate([x, np.zeros(SR // 2)]), SR)
    print(f"{voz} tom {k}: fim de frase vozeado em {np.mean(vs):.0f}%  " + " ".join(f"{v:.0f}" for v in vs))
