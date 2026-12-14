import sys, json; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, tamanho
exec("import parselmouth\nfrom scipy.signal import find_peaks\nSR=24000\ndef ondas"+open("/home/claude/cortes/ondas.py").read().split("def ondas")[1].split("def mfcc")[0])
D="/home/claude/tremor/"; fon=[t["fon"] for t in json.load(open(D+"fon.json"))["trechos"]]
PAL={"aɾtezˈɐ̃ʊ̃":"artesão","dˌominˈaɾ":"dominar","dˌominˈar":"dominar","dˌomˈĩnæ":"dominar","tˈɛkynikæ":"técnica","prˌudˈAŋsjæ":"prudência",
     "vˌiɾtˈuʤi":"controle","prˈaʧikæ":"controle","trˌabˈal":"controle","kˈWmæ":"controle","prˌesˈizʊ":"controle","kˈoɾpʊ":"controle","xˈaɾæ":"controle","ʤˈiæs":"controle"}
CONF={"Professor (michael 0,4 + tom 1,15)":("am_michael",0.4,1.15),"michael 0,4, tom 1,0":("am_michael",0.4,1.0),"Santa pura (tom 1,0)":(None,0.0,1.0),"Santa + tom 0,8":(None,0.0,0.8)}
for nome,(doa,peso,k) in CONF.items():
    res={}
    for ps in fon:
        w,sp,n=tamanho.sint(ps,None,doa,peso,k,0.99); s="".join(c for c,_,_ in sp)
        for pad,pal in PAL.items():
            i=s.find(pad)
            while i>=0:
                a=sp[i][1]-960; b=(sp[i+len(pad)][1] if i+len(pad)<len(sp) else len(w))-960
                r=ondas(w[max(0,a):b])
                if r: res.setdefault(pal,[]).append(r)
                i=s.find(pad,i+1)
    print("==",nome)
    for pal in ["artesão","dominar","técnica","prudência","controle"]:
        rs=res[pal]
        print(f"   {pal:10s} picos+vales {np.mean([r['n'] for r in rs]):.1f}  faixa {np.mean([r['faixa'] for r in rs]):4.1f}st  maior oscilação {np.mean([r['maior'] for r in rs]):4.1f}st  n={len(rs)}")
