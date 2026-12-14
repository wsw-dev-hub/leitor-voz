import sys; sys.path.insert(0, "/home/claude/cortes")
import abertura as ab
from abertura import medir
VAR = [("ʃeɡˈow", "app: chegou"), ("ʃeɡˈo", "chegô"), ("ʃeɡˈou", "chegôu (u cheio)"), ("ʃeɡˈoʊ", "chegôʊ"), ("ʃeɡˈO", "O (go inglês)"),
       ("ʃeɡˈʊw", "ʊw"), ("ʃeɡˈɔw", "chegóu (aberto, ref)"), ("ʃeɡˈɔ", "chegó (aberto, ref)"), ("tˈodʊ", "todo (ô, ref)"), ("fˈow", "fou"), ("sˈow", "sou")]
for pos, nome_pos in [(" aɡˈɔɾæ.", "meio da frase"), (".", "fim da frase")]:
    ab.POS = pos; ab._R.clear()
    print(f"== {nome_pos}  (abertura: −1 = ô, +1 = ó)")
    for ps, nome in VAR:
        i = ps.index("ˈ") + 1
        r = medir(ps, i, i, "laboratório (Santa madura)")
        r2 = medir(ps, i, min(i + 1, len(ps) - 1), "laboratório (Santa madura)") if i + 1 < len(ps) else r
        print(f"  {nome:22s} vogal {r[0]:+.2f}   vogal+glide {r2[0]:+.2f}   ({r[2]:.0f} ms)")
