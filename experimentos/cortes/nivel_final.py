import sys, numpy as np, librosa
def blocos(x, sr, min_pausa=0.3):
    iv = librosa.effects.split(x, top_db=40, frame_length=int(0.03*sr), hop_length=int(0.01*sr))
    b = [list(iv[0])]
    for a, c in iv[1:]:
        if (a - b[-1][1]) / sr < min_pausa: b[-1][1] = c
        else: b.append([a, c])
    return [(a, c) for a, c in b if (c - a) / sr > 0.6]
def rel_final(x, sr):
    r = []
    for a, c in blocos(x, sr):
        seg = x[a:c]; fin = x[max(a, c - int(0.2*sr)):c]
        r.append(20*np.log10(np.sqrt((fin**2).mean()) / np.sqrt((seg**2).mean())))
    return r
for f in sys.argv[1:]:
    if f == "ref":
        r = []
        for t in (120, 500, 900, 1300, 1600):
            y, sr = librosa.load("/home/claude/referencia/ref24.wav", sr=24000, offset=t, duration=40); r += rel_final(y, sr)
        print(f"{'narrador humano':22s} final da frase {np.median(r):6.1f} dB em relação à frase ({len(r)} frases)")
    else:
        y, sr = librosa.load(f, sr=24000); r = rel_final(y, sr)
        print(f"{f.split('/')[-1]:22s} final da frase {np.median(r):6.1f} dB em relação à frase ({len(r)} frases)")
