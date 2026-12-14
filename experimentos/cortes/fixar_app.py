# Áudio do app, antes e depois: trechos com voz (vogais) de cada frase. O "ki" de apoio aparece
# como um trecho curto a mais (ou uma vogal mais longa) entre o "fi" e o "sar".
import sys, numpy as np, parselmouth, soundfile as sf
def trechos(arq):
    x, sr = sf.read(arq); s = parselmouth.Sound(x, sr)
    f = s.to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=400).selected_array["frequency"] > 0
    seg = []; k = 0
    while k < len(f):
        if f[k]:
            j = k
            while j < len(f) and f[j]: j += 1
            if j - k >= 2: seg.append((round(k * 0.005, 3), (j - k) * 5))
            k = j
        else: k += 1
    return len(x) / sr, seg
fr = open("/home/claude/fixar/frases.txt").read().splitlines()
for i, t in enumerate(fr, 1):
    a = trechos(f"/home/claude/fixar/antes/f{i}.wav"); d = trechos(f"/home/claude/fixar/depois/f{i}.wav")
    print(f"{t}\n  antes  {a[0]:.2f}s  {len(a[1])} trechos com voz: {[x[1] for x in a[1]]}\n  depois {d[0]:.2f}s  {len(d[1])} trechos com voz: {[x[1] for x in d[1]]}")
