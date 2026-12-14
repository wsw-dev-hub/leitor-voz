import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np
import abertura as ab
from abertura import trecho, dist
from estilo import ESTILOS
EST = ESTILOS["laboratório (Santa madura)"]
REF = {"é": [("pˈɛdɾæ", "ɛ"), ("fˈɛstæ", "ɛ"), ("ʒˈɛtʊ", "ɛ")], "ê": [("mˈezæ", "e"), ("pˈezʊ", "e"), ("ʃˈeɡʊ", "e")], "i": [("vˈidæ", "i"), ("fˈinʊ", "i"), ("ʃˈiɡʊ", "i")]}
VAR = [("ʃeɡˈow", "app: chegou"), ("ʃɛɡˈow", "chégou (é, ref)"), ("ʃiɡˈow", "chigou (i, carioca)"), ("ʃˌeɡˈow", "chêgou (ˌ)"), ("ʃeɪɡˈow", "cheigou"),
       ("ʃyɡˈow", "ʃy"), ("ʃɪɡˈow", "ʃɪ"), ("pˌeɡˈow", "pegou"), ("lˌevˈow", "levou")]
for pos, np_ in [(" aɡˈɔɾæ.", "meio"), (".", "fim"), ("?", "pergunta")]:
    ab.POS = pos
    R = {k: np.mean([trecho(p, p.index(c), p.index(c), EST)[0] for p, c in v], axis=0) for k, v in REF.items()}
    print(f"== {np_} da frase   (−1 = ê, +1 = é;  i: quanto se parece com i)")
    for ps, nome in VAR:
        i = next(k for k, c in enumerate(ps) if c in "eɛiyɪ")
        e, L = trecho(ps, i, i, EST)
        dé, dê, di = dist(e, R["é"]), dist(e, R["ê"]), dist(e, R["i"])
        print(f"  {nome:22s} {(dê - dé) / (dê + dé):+.2f}   i {(dê - di) / (dê + di):+.2f}  ({L:.0f} ms)")
