import sys; sys.path.insert(0, "/home/claude/cortes")
import tamanho, tipos, numpy as np, soundfile as sf
from vizinhas2 import S5, S6, corta, mostrar
SR = 24000
P = ("am_michael", 0.4, 1.15, 0.99)
s5 = corta(tamanho.sint(S5, None, *P)[0]); s6 = corta(tamanho.sint(S6, None, *P)[0])
pcs = ["kˌomʊ a xˌepˌutasˈɐ̃ʊ̃,", "ʊz bˈAŋs,", "ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.ˑ"]
partes = [corta(tamanho.sint(p, None, *P)[0]) for p in pcs]
def junta(pausa): return np.concatenate(sum([[x, np.zeros(int(pausa*SR))] for x in partes], [])[:-1])
p22, p12 = junta(0.22), junta(0.12)
for nome, y in [("frase 5", s5), ("frase 6 atual", s6), ("frase 6 em pedaços, pausa 0,12 s", p12), ("frase 6 em pedaços, pausa 0,22 s", p22)]: mostrar(nome, y)
pz = np.zeros(int(0.52*SR))
sf.write("/home/claude/epicteto/opcao-atual.wav", np.concatenate([s5, pz, s6]), SR)
sf.write("/home/claude/epicteto/opcao-pedacos.wav", np.concatenate([s5, pz, p12]), SR)
