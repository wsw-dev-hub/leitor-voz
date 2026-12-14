import sys; sys.path.insert(0, "/home/claude/cortes")
import tamanho, tipos, numpy as np, parselmouth
SR = 24000
P = ("am_michael", 0.4, 1.15, 0.99)
def fimst(y):
    p = parselmouth.Sound(y, SR).to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=400); f = p.selected_array["frequency"]
    idx = np.nonzero(f > 0)[0]; M = np.median(f[idx]); last = idx[-1]
    au = np.median(f[[i for i in idx if i > last - 6]]); lo = min(f[i] for i in idx if i > last - 40)
    v = 12*np.log2(f[idx]/100)
    return 12*np.log2(au/M), lo, np.percentile(v, 90) - np.percentile(v, 10)
J = "dʊ ˈowtrʊ, sˌitˈuæ ˌakˌoŋtˌesimˈAŋtʊz i kˌoŋʤisˈõjs ky nˌɐ̃ʊ̃ estˌɐ̃ʊ̃ sˈobi nˌɔsʊ dˌomˈĩnjʊ, kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ"
for fim in [".", ".ˑ", ".˸", "ˑ.ˑ"]:
    w, sp, n = tamanho.sint(J + fim, None, *P); g = tipos.segmentos(w, gap=0.3); y = w[g[0][0]:g[-1][1]]
    a, lo, fx = fimst(y); print(f"fim '{fim}': fim que se ouve {a:+5.1f} st, grave no fim {lo:3.0f} Hz, faixa {fx:4.1f} st")
