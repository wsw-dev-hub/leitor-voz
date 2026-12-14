# Mesma medida do estoico5, mas: (1) referência o/ó fixa para a réplica (mediana das variantes, porque o
# quadro de "você" caiu fora da vogal em três delas); (2) quadro a quadro do "kʊs" (o ʊ sai com voz?);
# (3) grava as variantes e monta a amostra de escuta "conteúdos estoicos, para".
import sys, json, unicodedata, os; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, librosa, parselmouth, tipos, tamanho
exec(open("/home/claude/cortes/estoico5.py").read().split('print(f"{\'\':26s}')[0])
os.makedirs("/home/claude/estoico2/var", exist_ok=True)
def perfil(y, c_oi):
    em = analise(y); a, b = vogal(em, c_oi); ts = np.arange(a, b, 0.005)
    return a, b, np.convolve(np.array([em(t)[2] for t in ts]), np.ones(3) / 3, "same"), em
def depois(em, b, nome):
    s = ""
    for t in np.arange(b, b + 0.22, 0.01):
        e, v, f1 = em(t); s += f"{'V' if v else '.'}{e:+.0f} "
    print(f"  {nome:22s} após o ditongo (10 ms): {s}")
VAR = [("hoje", f"ˌestˈɔ{ML}ɪ{B}kʊs"), ("oaa-curto", f"ˌestˈɔ{ML}ɑ{B}ɪ{B}kʊs"), ("oa-longo", f"ˌestˈɔ{ML}ɑɪ{B}kʊs"),
       ("o-dobro-a-curto", f"ˌestˈɔ{DB}ɑ{B}ɪ{B}kʊs"), ("oa", f"ˌestˈɔɑɪ{B}kʊs")]
res = {}; refs = []
for nome, fon in VAR:
    w, sp, _ = tamanho.sint(N(base.replace("{X}", fon)), None, *P); sf.write(f"/home/claude/estoico2/var/{nome}.wav", w, SR)
    C = centros(sp); res[nome] = (w, sp, C); em = analise(w)
    refs.append((f1_meio(em, *vogal(em, C[1], 0.06)), f1_meio(em, *vogal(em, C[2], 0.06))))
r = np.array(refs); boas = r[(r[:, 0] < 600)]; o, ó = np.median(boas[:, 0]), np.median(boas[:, 1]); lim = (o + ó) / 2
print(f"referência da réplica: o {o:.0f} Hz, ó {ó:.0f} Hz, limiar {lim:.0f}")
for nome, (w, sp, C) in res.items():
    a, b, f1, em = perfil(w, C[0])
    print(f"{nome:18s} ditongo {(b-a)*1000:4.0f} ms  pico {f1.max():4.0f} Hz  no ó {int(np.sum(f1 >= lim))*5:4d} ms  F1: {' '.join(f'{v:.0f}' for v in f1[::2])}")
    depois(em, b, nome)
x, _ = sf.read("/home/claude/estoico2/app/f1.wav")
w0, sp0, _ = tamanho.sint(N(FON), None, *P); g = tipos.segmentos(w0, gap=0.3); off = g[0][0]; wm = w0[off:g[-1][1]]
C0 = centros(sp0, off); ga = tipos.segmentos(x, gap=0.3); ya = x[ga[0][0]:ga[-1][1]]
_, wp = librosa.sequence.dtw(mf(wm), mf(ya)); wp = wp[::-1]; mapa = np.interp(np.arange(mf(wm).shape[1]), wp[:, 0], wp[:, 1])
q = lambda t: mapa[min(int(t * SR) // H, len(mapa) - 1)] * H / SR
a, b, f1, em = perfil(ya, q(C0[0])); print(f"Santa (app)        ditongo {(b-a)*1000:4.0f} ms  pico {f1.max():4.0f}  F1: {' '.join(f'{v:.0f}' for v in f1[::2])}")
depois(em, b, "Santa (app)")
json.dump({"app": [q(C0[0]), ga[0][0] / SR]}, open("/home/claude/estoico2/var/app.json", "w"))
