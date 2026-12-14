import sys, json; sys.path.insert(0, "/home/claude/cortes")
import tamanho, tipos, numpy as np, parselmouth, exp
SR = 24000
S5 = "dʊ ˈowtrʊ, sˌitˈuæ ˌakˌoŋtˌesimˈAŋtʊz i kˌoŋʤisˈõjs ky nˌɐ̃ʊ̃ estˌɐ̃ʊ̃ sˈobi nˌɔsʊ dˌomˈĩnjʊ."
S6 = "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.ˑ"
def st_(y):
    p = parselmouth.Sound(y, SR).to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=400); f = p.selected_array["frequency"]; v = 12*np.log2(f[f > 0]/100)
    return np.median(v), np.percentile(v, 10), np.percentile(v, 90)
def corta(w):
    g = tipos.segmentos(w, gap=0.3); return w[g[0][0]:g[-1][1]]
def mostrar(nome, y):
    m, a, b = st_(y); print(f"{nome:42s} tom med {100*2**(m/12):4.0f} Hz | p10 {100*2**(a/12):4.0f} p90 {100*2**(b/12):4.0f} Hz | faixa p10–p90 {b-a:4.1f} st | {len(y)/SR:4.2f}s")
mostrar("frase 5 (referência)", corta(tamanho.sint(S5, None, "am_michael", 0.4, 1.15, 0.99)[0]))
mostrar("frase 6 atual", corta(tamanho.sint(S6, None, "am_michael", 0.4, 1.15, 0.99)[0]))
for k in [1.3, 1.45]:
    mostrar(f"frase 6, tom (expressividade) {k}", corta(tamanho.sint(S6, None, "am_michael", 0.4, k, 0.99)[0]))
for peso in [0.25, 0.6]:
    mostrar(f"frase 6, peso da doadora {peso}", corta(tamanho.sint(S6, None, "am_michael", peso, 1.15, 0.99)[0]))
# com a frase 5 antes (contexto) e corte
w, sp, n = tamanho.sint(S5 + " " + S6, None, "am_michael", 0.4, 1.15, 0.99)
c = len([x for x in S5 + " " if x in exp.VOCAB]); a = sp[c-2][1]; b = sp[c-1][1] + 480
h = 240; e = [np.sum(w[i:i+h]**2) for i in range(a-720, b-h, 60)]; k0 = a - 720 + int(np.argmin(e))*60 + h//2
mostrar("frase 6 gerada depois da frase 5 (cortada)", corta(w[k0:]))
mostrar("  (a frase 5 nessa geração)", corta(w[:k0]))
# em pedaços nas vírgulas
pcs = ["kˌomʊ a xˌepˌutasˈɐ̃ʊ̃,", "ʊz bˈAŋs,", "ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.ˑ"]
y = np.concatenate(sum([[corta(tamanho.sint(p, None, "am_michael", 0.4, 1.15, 0.99)[0]), np.zeros(int(0.22*SR))] for p in pcs], [])[:-1])
mostrar("frase 6 em pedaços (vírgulas)", y)
