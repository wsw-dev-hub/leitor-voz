import sys, json; sys.path.insert(0, "/home/claude/cortes")
import tamanho, tipos, numpy as np, exp
fr = json.load(open("/home/claude/epicteto/frases.json"))
P = ("am_michael", 0.4, 1.15, 0.99)
def med(ps, ne=None):
    w, sp, n = tamanho.sint(ps, ne, *P); s = tipos.segmentos(w, gap=0.3); y = w[s[0][0]:s[-1][1]]
    m = tipos.medir(y); return n, len(y)/24000, m
print(f"{'':52s} {'natural':>34s} | {'estilo fixo (70)':>34s}")
for f in fr:
    n, d, m = med(f["ps"]); _, d2, m2 = med(f["ps"], 70)
    print(f"{f['f'][:50]:50s} n{n:3d} | {n/d:5.1f} sons/s {m['hz']:4.0f} Hz faixa {m['faixa']:4.1f} fim {m['fim']:+5.1f} | {n/d2:5.1f} sons/s {m2['hz']:4.0f} Hz faixa {m2['faixa']:4.1f} fim {m2['fim']:+5.1f}")
