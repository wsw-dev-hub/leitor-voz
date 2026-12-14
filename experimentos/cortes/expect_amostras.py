import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, tamanho
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s)
FR = [("As expectativas eram altas.", "az {X} ˌɛɾɐ̃ʊ̃ ˈWtas."), ("Não crie expectativas sobre o resultado.", "nˌɐ̃ʊ̃ krˈij {X} sˈobri ʊ xˌezuwtˈadʊ.")]
VAR = [("Santa hoje", "ˌespektaʧˈivæs"), ("Santa com [ɪ] em pec", "ˌespɪktaʧˈivæs"), ("Santa com acento secundário em pec", "ˌespˌektaʧˈivæs"), ("Santa sem o c", "ˌespetaʧˈivæs")]
sil = np.zeros(int(0.6 * SR)); partes = []; t = 0.0; L = []
for i, (txt, ps) in enumerate(FR, 10):
    for nome, fon in VAR:
        w, _, _ = tamanho.sint(N(ps.replace("{X}", fon)), None, *P); w = w / np.max(np.abs(w)) * 0.8
        L.append(f"{t:5.1f}s  {nome:36s} {txt}   [{fon}]"); partes += [w, sil]; t += (len(w) + len(sil)) / SR
    for v, nome in (("otavio", "Phonon Otávio (referência)"), ("davi", "Phonon Davi (referência)")):
        x, sr = sf.read(f"/home/claude/ab-vozes/f{i}-{v}.wav"); x = x / np.max(np.abs(x)) * 0.8
        L.append(f"{t:5.1f}s  {nome:36s} {txt}"); partes += [x, sil]; t += (len(x) + len(sil)) / SR
sf.write("/home/claude/expectativas-variantes.wav", np.concatenate(partes), SR)
open("/home/claude/expectativas-transcricao.txt", "w").write(
    '"expectativas": a Santa hoje, três variantes dos fonemas (mesmo modelo e ajustes da persona Professor,\n'
    'gerado pela réplica do laboratório) e duas vozes do Phonon como referência de português do Brasil.\n\n' + "\n".join(L) + "\n")
print("\n".join(L))
