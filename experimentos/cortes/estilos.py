import sys, json; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, tamanho
from variantes import qualidade
D="/home/claude/tremor/"
fon=[t["fon"] for t in json.load(open(D+"fon.json"))["trechos"]]
PAL={"aɾtezˈɐ̃ʊ̃":"artesão","dˌominˈaɾ":"dominar","dˌominˈar":"dominar","dˌomˈĩnæ":"dominar","tˈɛkynikæ":"técnica","prˌudˈAŋsjæ":"prudência",
     "vˌiɾtˈuʤi":"controle","prˈaʧikæ":"controle","trˌabˈal":"controle","kˈWmæ":"controle","prˌesˈizʊ":"controle","kˈoɾpʊ":"controle","xˈaɾæ":"controle","ʤˈiæs":"controle"}
CONF={"Professor (michael 0,4 + tom 1,15)":("am_michael",0.4,1.15),"Santa pura (tom 1,0)":(None,0.0,1.0),"Santa + tom 1,15":(None,0.0,1.15),"michael 0,4, tom 1,0":("am_michael",0.4,1.0),"Santa + tom 1,3":(None,0.0,1.3)}
for nome,(doa,peso,k) in CONF.items():
    res={}
    for ps in fon:
        w,sp,n=tamanho.sint(ps,None,doa,peso,k,0.99); s="".join(c for c,_,_ in sp)
        for pad,pal in PAL.items():
            i=s.find(pad)
            while i>=0:
                a=sp[i][1]-960; b=(sp[i+len(pad)][1] if i+len(pad)<len(sp) else len(w))-960
                res.setdefault(pal,[]).append(qualidade(w[max(0,a):b])); i=s.find(pad,i+1)
    print("==",nome)
    for pal in ["artesão","dominar","técnica","prudência","controle"]:
        rs=res[pal]; m=lambda q: np.nanmean([r[q] for r in rs])
        print(f"   {pal:10s} oscil {m('osc'):.2f}st  jitter {m('jit'):.2f}%  shimmer {m('shim'):5.1f}%  HNR {m('hnr'):5.1f}dB  n={len(rs)}")
