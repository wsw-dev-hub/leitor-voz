# Gera, como o app, a frase sozinha e a frase depois do contexto (cortada), com os inícios dos sons.
import sys, json; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, tamanho
SR=24000; P=("am_michael",0.4,1.15,0.99)
CTX="ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ."
d=json.load(open("/home/claude/transf/fonemas_todos.json"))
def corte(x,a,b):
    a=max(0,round(a-720)); b=min(len(x),round(b+480)); h=240; mel=a; men=1e99
    for i in range(a,b-h+1,60):
        e=float(np.sum(x[i:i+h]**2))
        if e<men: men=e; mel=i+h//2
    return mel
out=[]
for k,it in enumerate(d):
    ps=it["ps"]
    w,sp,n=tamanho.sint(ps,None,*P)
    toks=[c for c,_,_ in sp]
    if len(toks)>=50: continue
    wc,spc,_=tamanho.sint(CTX+" "+ps,None,*P)
    c=len([ch for ch in CTX+" " if ch in tamanho.exp.VOCAB])
    ic=[s for _,s,_ in spc]
    cut=corte(wc,ic[c-2],ic[c-1])
    x=wc[cut:].copy(); r=min(120,len(x)); x[:r]*=np.arange(r)/r
    sf.write(f"/home/claude/transf/x{k}.wav",x.astype(np.float32),SR,subtype="FLOAT")
    sf.write(f"/home/claude/transf/f{k}.wav",w.astype(np.float32),SR,subtype="FLOAT")
    out.append(dict(k=k,f=it["f"],tokens=toks,inicioX=[s-cut for s in ic[c:]],inicioF=[s for _,s,_ in sp]))
json.dump(out,open("/home/claude/transf/casos.json","w"))
print(len(out),"casos")
