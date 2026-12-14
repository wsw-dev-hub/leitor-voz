import sys; sys.path.insert(0, "/home/claude/cortes")
import tamanho, numpy as np, soundfile as sf, exp
from vizinhas2 import corta, mostrar
SR = 24000
P = ("am_michael", 0.4, 1.15, 0.99)
A = "dʊ ˈowtrʊ, sˌitˈuæ ˌakˌoŋtˌesimˈAŋtʊz i kˌoŋʤisˈõjs ky nˌɐ̃ʊ̃ estˌɐ̃ʊ̃ sˈobi nˌɔsʊ dˌomˈĩnjʊ"
B = "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ."
for sep, nome in [(", ", "vírgula"), (": ", "dois-pontos")]:
    ps = A + sep + B; w, sp, n = tamanho.sint(ps, None, *P)
    c = len([x for x in A + sep if x in exp.VOCAB]); k = sp[c-1][1]
    mostrar(f"juntas com {nome}: 1ª parte", corta(w[:k])); mostrar(f"juntas com {nome}: 2ª parte", corta(w[k:]))
    sf.write(f"/home/claude/epicteto/opcao-juntas-{nome}.wav", corta(w), SR)
