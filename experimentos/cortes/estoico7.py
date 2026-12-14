# Perfil do F1 nas vozes Phonon + amostra de escuta "conteúdos estoicos, para te".
import sys, json, os; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, librosa
exec(open("/home/claude/cortes/estoico6.py").read().split("os.makedirs")[0])
def perfil(y, c_oi):
    em = analise(y); a, b = vogal(em, c_oi); ts = np.arange(a, b, 0.005)
    return a, b, np.convolve(np.array([em(t)[2] for t in ts]), np.ones(3) / 3, "same")
w0, sp0, _ = tamanho.sint(N(FON), None, *P); g = tipos.segmentos(w0, gap=0.3); off = g[0][0]; wm = w0[off:g[-1][1]]
C0 = centros(sp0, off); Mm = mf(wm)
cl = []
def corte(y, a, b): return y[int((a - 0.95) * SR): int((b + 0.5) * SR)]
for nome, arq in [("Santa hoje (app)", "/home/claude/estoico2/app/f1.wav"), ("Phonon Davi", "/home/claude/estoico2/phonon/f1-davi.wav"), ("Phonon Igor", "/home/claude/estoico2/phonon/f1-igor.wav"), ("Phonon Otávio", "/home/claude/estoico2/phonon/f1-otavio.wav")]:
    x, _ = sf.read(arq); ga = tipos.segmentos(x, gap=0.3); ya = x[ga[0][0]:ga[-1][1]]
    _, wp = librosa.sequence.dtw(Mm, mf(ya)); wp = wp[::-1]; mapa = np.interp(np.arange(Mm.shape[1]), wp[:, 0], wp[:, 1])
    q = lambda t: mapa[min(int(t * SR) // H, len(mapa) - 1)] * H / SR
    a, b, f1 = perfil(ya, q(C0[0])); cl.append((nome, corte(ya, a, b)))
    print(f"{nome:18s} {(b-a)*1000:4.0f} ms  F1 (10 ms): {' '.join(f'{v:.0f}' for v in f1[::2])}")
for nome, rot in [("hoje", "Santa hoje (réplica)"), ("oaa-curto", "Santa ɔˑɑ̆ɪ̆"), ("o-dobro-a-curto", "Santa ɔ˸ɑ̆ɪ̆"), ("oa-longo", "Santa ɔˑɑɪ̆"), ("oa", "Santa ɔɑɪ̆")]:
    w, _ = sf.read(f"/home/claude/estoico2/var/{nome}.wav")
    fon = dict(VAR)[nome] if 'VAR' in dir() else None
    w2, sp, _ = tamanho.sint(N(base.replace("{X}", dict([("hoje", f"ˌestˈɔ{ML}ɪ{B}kʊs"), ("oaa-curto", f"ˌestˈɔ{ML}ɑ{B}ɪ{B}kʊs"), ("oa-longo", f"ˌestˈɔ{ML}ɑɪ{B}kʊs"), ("o-dobro-a-curto", f"ˌestˈɔ{DB}ɑ{B}ɪ{B}kʊs"), ("oa", f"ˌestˈɔɑɪ{B}kʊs")])[nome])), None, *P)
    a, b, _ = perfil(w2, centros(sp)[0]); cl.append((rot, corte(w2, a, b)))
ordem = ["Santa hoje (app)", "Santa hoje (réplica)", "Santa ɔˑɑ̆ɪ̆", "Santa ɔ˸ɑ̆ɪ̆", "Santa ɔˑɑɪ̆", "Santa ɔɑɪ̆", "Phonon Davi", "Phonon Igor", "Phonon Otávio"]
d = dict(cl); out = []; t = 0.0; txt = []; pausa = np.zeros(int(0.9 * SR))
for n in ordem:
    y = d[n] / (np.max(np.abs(d[n])) + 1e-9) * 0.8; f = np.minimum(1, np.arange(len(y)) / (0.01 * SR)); y = y * f * f[::-1]
    txt.append(f"{int(t // 60)}:{t % 60:05.2f}  {n}  — “…conteúdos estoicos, para te…”"); out += [y, pausa]; t += (len(y) + len(pausa)) / SR
sf.write("/home/claude/estoico-frase-longa.wav", np.concatenate(out), SR)
open("/home/claude/estoico-frase-longa.txt", "w").write("Amostra: “E se você tem interesse em acessar mais conteúdos estoicos, …”\n(trecho “conteúdos estoicos, para te”; volume igualado)\n\n" + "\n".join(txt) + "\n")
print("\n".join(txt))
