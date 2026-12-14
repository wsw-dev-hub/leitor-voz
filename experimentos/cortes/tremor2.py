import sys, json; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, librosa, tipos, tamanho, modul
SR=24000; P=("am_michael",0.4,1.15,0.99); H=120; D="/home/claude/tremor/"
exec(open("/home/claude/cortes/tremor.py").read().split("def medir")[0].split("D=\"/home/claude/tremor/\"")[1].replace("fon=","FON=").split("casos=")[0]) if False else None
fon=[t["fon"] for t in json.load(open(D+"fon.json"))["trechos"]]
PAL={"aɾtezˈɐ̃ʊ̃":"artesão","dˌominˈaɾ":"dominar","dˌominˈar":"dominar(r)","dˌomˈĩnæ":"domina","tˈɛkynikæ":"técnica","prˌudˈAŋsjæ":"prudência",
     "vˌiɾtˈuʤi":"virtude*","prˈaʧikæ":"prática*","trˌabˈal˭jæ":"trabalha*","kˈWmæ":"calma*","prˌesˈizʊ":"preciso*","kˈoɾpʊ":"corpo*","xˈaɾæ":"rara*","kˈɛr":"quer(r)"}
res={}
for k,ps in enumerate(fon):
    w,sp,n=tamanho.sint(ps,None,*P); toks=[c for c,_,_ in sp]; s="".join(toks)
    for pad,nome in PAL.items():
        i=s.find(pad)
        while i>=0:
            a=sp[i][1]-960; b=(sp[i+len(pad)][1] if i+len(pad)<len(sp) else len(w))-960
            res.setdefault(nome,[]).append(modul.modul(w[max(0,a):b])); i=s.find(pad,i+1)
for nome in sorted(res,key=lambda z:(z.endswith("*"),z)):
    rs=res[nome]; print(f"{nome:12s} n={len(rs)}  volume 4–12 Hz {np.mean([r['vol_lento'] for r in rs]):.2f}   15–40 Hz {np.mean([r['vol_rapido'] for r in rs]):.2f}   pico {np.mean([r['vol_pico'] for r in rs]):.0f} Hz")
