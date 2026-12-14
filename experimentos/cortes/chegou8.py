import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np
import abertura as ab
from abertura import trecho, dist
from estilo import ESTILOS
EST = ESTILOS["laboratório (Santa madura)"]
REF = {"é": [("pˈɛdɾæ", "ɛ"), ("fˈɛstæ", "ɛ"), ("ʒˈɛtʊ", "ɛ")], "ê": [("mˈezæ", "e"), ("pˈezʊ", "e"), ("ʃˈeɡʊ", "e")], "i": [("vˈidæ", "i"), ("fˈinʊ", "i"), ("ʃˈiɡʊ", "i")]}
# (fonemas, fat {posição na palavra: fator}, nome)
VAR = [("ʃeɡˈow", {}, "app: chegou"), ("ʃɛɡˈow", {}, "chégou (é, ref)"),
       ("ʃeɪɡˈow", {2: 0.33}, "e + ɪ extracurto (×0,33)"), ("ʃeɪɡˈow", {2: 0.5}, "e + ɪ ×0,5"), ("ʃeɪɡˈow", {}, "e + ɪ inteiro (cheigou)"),
       ("ʃˌeɪɡˈow", {3: 0.33}, "ˌe + ɪ extracurto"), ("ʃejɡˈow", {2: 0.33}, "e + j extracurto")]
for pos, np_ in [(" aɡˈɔɾæ.", "meio"), (".", "fim"), ("?", "pergunta")]:
    ab.POS = pos
    R = {k: np.mean([trecho(p, p.index(c), p.index(c), EST)[0] for p, c in v], axis=0) for k, v in REF.items()}
    print(f"== {np_} da frase   (−1 = ê, +1 = é;  i: +1 = parece i)")
    for ps, fat, nome in VAR:
        i = next(k for k, c in enumerate(ps) if c in "eɛ")
        j = i + 1 if ps[i + 1] in "ɪj" else i
        e, L = trecho(ps, i, j, EST, (0, 0.6), fat)
        e2, _ = trecho(ps, i, j, EST, (0.6, 1), fat)
        dé, dê, di = dist(e, R["é"]), dist(e, R["ê"]), dist(e2, R["i"])
        print(f"  {nome:28s} {(dê - dé) / (dê + dé):+.2f}   fim parece i {(dist(e2, R['ê']) - di) / (dist(e2, R['ê']) + di):+.2f}  ({L:.0f} ms)")
