import sys; sys.path.insert(0, "/home/claude/cortes")
from estilo import sintetiza, ESTILOS, exp
import numpy as np
CARR = [("a ", " ˌɛɾæ ɡrˈɐ̃ŋʤi."), ("ʊ ˈomeɪŋ ˈɛɾæ ", " i kˈalmʊ."), ("ˈeli dʒˈisi ", " aɡˈɔɾæ.")]
def queda(ps, c="ʎ", estilos=None, fat=None):
    """queda de intensidade (dB) no lh em relação às vogais vizinhas, e duração da queda (ms > 3 dB abaixo)"""
    R = []
    for nome in (estilos or ESTILOS):
        for pre, pos in CARR:
            npre = len([x for x in pre if x in exp.VOCAB]); toks = [x for x in ps if x in exp.VOCAB]; k = toks.index(c)
            w, s = sintetiza(pre + ps + pos, fat={npre + i: v for i, v in (fat or {}).items()}, **ESTILOS[nome])
            a = s[npre + k - 2][1]; b = s[npre + min(k + 2, len(toks) - 1)][2]   # vogal antes … vogal depois
            x = w[a:b]; n = 240
            e = np.array([np.sqrt((x[i:i + n] ** 2).mean()) + 1e-9 for i in range(0, len(x) - n, 120)])
            db = 20 * np.log10(e / e.max())
            # pico antes, vale, pico depois
            m = len(db); i_v = int(np.argmin(db[m // 5: 4 * m // 5])) + m // 5
            p1 = db[:i_v].max(); p2 = db[i_v:].max(); vale = db[i_v]
            prof = min(p1, p2) - vale
            limiar = min(p1, p2) - 3
            j0 = i_v
            while j0 > 0 and db[j0] < limiar: j0 -= 1
            j1 = i_v
            while j1 < m - 1 and db[j1] < limiar: j1 += 1
            R.append((prof, (j1 - j0) * 5))
    r = np.array(R); return r[:, 0].mean(), r[:, 1].mean()
