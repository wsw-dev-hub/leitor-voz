import sys, json; sys.path.insert(0, "/home/claude/cortes")
from tamanho import sint, medir
import numpy as np, exp
from tamanho import sint, medir
import tipos
SR = 24000
ANTES = "ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ. "
DEPOIS = " ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ."
def corte_min(w, a, b):
    h = 240; e = [np.sum(w[i:i+h]**2) for i in range(a, b-h, 60)]; return a + int(np.argmin(e))*60 + h//2
VARS = {"pergunta": "ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ? ", "exclam": "ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ! ", "dois": "ˈoŋtAŋ ˌaː tˈaɾʤi. depˈoɪz da ˈWlæ. ", "baixo": "ˈe, bˈoŋ. ˈe, bˈoŋ. ˈe, bˈoŋ. ˈe, bˈoŋ. "}
def gerar(ps, modo):
    if modo in VARS:
        C = VARS[modo]; w, sp, n = sint(C + ps); c = len([x for x in C if x in exp.VOCAB])
        return w[corte_min(w, sp[c-2][1]-720, sp[c-1][1]+480):]
    if modo == "atual": w, sp, n = sint(ps); return w
    if modo == "antes":
        w, sp, n = sint(ANTES + ps); c = len([x for x in ANTES if x in exp.VOCAB])
        return w[corte_min(w, sp[c-2][1]-720, sp[c-1][1]+480):]
    w, sp, n = sint(ps + DEPOIS); t = len([x for x in ps if x in exp.VOCAB])   # t-1 = "." do alvo
    return w[:corte_min(w, sp[t-2][1], sp[t][2])]
# frases do teste de "desafio" (afirmações/negações curtas e médias), sons do app
D = json.load(open("/home/claude/tamanho/fonemas.json"))
FR = ["ˈeʊ sˈA.", "ˌeli ʃe‌ɪ̆ɡˈow.", "nˌɐ̃ʊ̃ vˈow.", "eʊ nˌɐ̃ʊ̃ sˈA.", "ˈisʊ ɛ vˌeɾdˈaʤi.", "ˈeʊ vˈow kˌoŋ vosˈe ˌamaɲˈɐ̃ ʤi maɲˈɐ̃.", "a xˌeuniˈɐ̃ʊ̃ foɪ kˌɐ̃nsˌelˈada ˈoŋtAŋ ˌaː tˈaɾʤi.", "ˌeli nˌɐ̃ʊ̃ ʃe‌ɪ̆ɡˈow a tˈAmpʊ pˌaɾæ a xˌeuniˈɐ̃ʊ̃."]
for modo in ["atual", "pergunta", "exclam", "dois", "baixo"]:
    pos = []; fim = []
    for ps in FR:
        y = gerar(ps, modo); seg = tipos.segmentos(y, gap=0.3); a, b = seg[0][0], seg[-1][1]
        m = tipos.medir(y[a:b]); pos.append(m["pico"]); fim.append(m["fim"])
    print(f"{modo:7s} pico por frase: " + " ".join(f"{p:4.0%}" for p in pos) + f" | média {np.mean(pos):4.0%} | fim {np.mean(fim):+5.1f} st")
