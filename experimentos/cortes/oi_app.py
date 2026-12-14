# "ói" antes de consoante nas frases curtas gravadas pelo app agora (ɔˑɑ̆ɪ̆): duração, pico do F1 e tempo
# com o F1 acima de 470 Hz (≈ meio do caminho entre o "o" e o "ó" da Santa medidos na frase longa).
import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, librosa
src = open("/home/claude/cortes/estoico5.py").read(); exec(src.split("FON = json.load")[0]); exec("def mf" + src.split("def mf")[1].split("print(f")[0].replace("FON", "None"))
ANTES = {9: "/home/claude/caneta/app/f7.wav", 10: "/home/claude/caneta/app/f8.wav"}
casos = [(9, "ˌeli ɛ ˌestˈɔˑɑ̆ɪ̆kʊ.", "stˈɔ", "estoico"), (10, "ʊ fˌilˈɔzofʊ ˌestˈɔˑɑ̆ɪ̆kʊ ˌAŋsinˈavæ a kˈWmæ.", "stˈɔ", "estoico"),
         (12, "ũŋ ʒˈɛstʊ ˌeɾˈɔˑɑ̆ɪ̆kʊ i pˌaɾanˈɔˑɑ̆ɪ̆kʊ.", "ɾˈɔ", "heroico"), (12, "ũŋ ʒˈɛstʊ ˌeɾˈɔˑɑ̆ɪ̆kʊ i pˌaɾanˈɔˑɑ̆ɪ̆kʊ.", "nˈɔ", "paranoico"),
         (13, "a ʒˈɔˑɪæ dʊ eɾˈɔˑɪ fikˈow nʊz lAŋsˈɔˑɑ̆ɪ̆s.", "sˈɔ", "lençóis")]
import itertools
casos = [(i, fon, ch, pal, arq) for (i, fon, ch, pal) in casos for arq in ([ANTES[i]] if i in ANTES else []) + [f"/home/claude/verif/f{i}-santa.wav"]]
for i, fon, chave, pal, arq in casos:
    w, sp, _ = tamanho.sint(N(fon), None, *P); g = tipos.segmentos(w, gap=0.3); off = g[0][0]; wm = w[off:g[-1][1]]
    toks = [c for c, _, _ in sp]; s = "".join(toks); k = s.find(N(chave)) + 2  # token do ó
    c = (sp[k][1] + sp[k][2]) / 2 / SR - off / SR - 0.08
    x, _ = sf.read(arq); ga = tipos.segmentos(x, gap=0.3); ya = x[ga[0][0]:ga[-1][1]]
    _, wp = librosa.sequence.dtw(mf(wm), mf(ya)); wp = wp[::-1]; mapa = np.interp(np.arange(mf(wm).shape[1]), wp[:, 0], wp[:, 1])
    t = mapa[min(int(c * SR) // H, len(mapa) - 1)] * H / SR
    em = analise(ya); a, b = vogal(em, t); ts = np.arange(a, b, 0.005)
    f1 = np.convolve(np.array([em(z)[2] for z in ts]), np.ones(3) / 3, "same")
    print(f"{pal:10s} {'antes' if 'caneta/app' in arq else 'agora'} ditongo {(b-a)*1000:4.0f} ms, pico {f1.max():4.0f} Hz, aberto {int(np.sum(f1 >= 470))*5:4d} ms  F1: {' '.join(f'{z:.0f}' for z in f1[::2])}")
