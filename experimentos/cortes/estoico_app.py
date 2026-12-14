# "estoicos" na frase longa, gravado pelo app: antes (ɔˑɪ̆) × agora (ɔˑɑ̆ɪ̆). Mesma medida do estoico5/6.
import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, librosa
exec(open("/home/claude/cortes/estoico5.py").read().split('print(f"{\'\':26s}')[0])
w0, sp0, _ = tamanho.sint(N(FON), None, *P); g = tipos.segmentos(w0, gap=0.3); off = g[0][0]; wm = w0[off:g[-1][1]]
C0 = centros(sp0, off); Mm = mf(wm)
for nome, arq in [("Santa antes (app)", "/home/claude/estoico2/app/f1.wav"), ("Santa agora (app)", "/home/claude/verif/f14-santa.wav")]:
    x, _ = sf.read(arq); ga = tipos.segmentos(x, gap=0.3); ya = x[ga[0][0]:ga[-1][1]]
    _, wp = librosa.sequence.dtw(Mm, mf(ya)); wp = wp[::-1]; mapa = np.interp(np.arange(Mm.shape[1]), wp[:, 0], wp[:, 1])
    q = lambda t: mapa[min(int(t * SR) // H, len(mapa) - 1)] * H / SR
    d, v, pk, tó, o, ó = medir(ya, *(q(c) for c in C0))
    em = analise(ya); a, b = vogal(em, q(C0[0])); ts = np.arange(a, b, 0.005)
    f1 = np.convolve(np.array([em(t)[2] for t in ts]), np.ones(3) / 3, "same")
    print(f"{nome:20s} ditongo {d:4.0f} ms, com voz {v:4.0f} ms, pico {pk:4.0f} Hz, aberto {tó:4d} ms (o {o:.0f} / ó {ó:.0f})  F1: {' '.join(f'{z:.0f}' for z in f1[::2])}")
    sf.write(f"/home/claude/verif/estoicos-{nome.split()[1]}.wav", ya[int((a - 0.95) * SR):int((b + 0.5) * SR)], SR)
