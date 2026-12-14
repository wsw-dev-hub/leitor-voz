import sys; sys.path.insert(0,"/home/claude/cortes")
from duracoes import duracoes
import numpy as np
V=(("pm_santa",1.3),("pm_santa",1.0),("pm_alex",1.0))
PRE="ˈeli dʒˈisi "
def toks(ps):
    r=[duracoes(PRE+ps+" aɡˈɔɾæ.",v,0.9,k) for v,k in V]
    med=np.mean([[d for _,d in x] for x in r],axis=0); pre=len(PRE)
    return [c for c,_ in r[0]][pre:pre+len(ps)], [int(m) for m in med[pre:pre+len(ps)]]
def silaba(ps, ini, fim):
    """duração de ps[ini:fim] (índices de caractere) e da tônica (de ˈ até o fim)"""
    c, d = toks(ps); t = ps.index("ˈ")
    return sum(d[ini:fim]), sum(d[t:]), sum(d), " ".join(f"{a}{b}" for a,b in zip(c,d))
