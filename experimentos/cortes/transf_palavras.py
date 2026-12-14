import sys, json, os; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf
exec(open("/home/claude/cortes/desafino.py").read().split("def mfcc")[0].replace('fon=[t["fon"] for t in json.load(open(D+"fon.json"))["trechos"]]',''))
PAL.update({"trAn":"treinar"})
D2=os.environ["DIR"]; casos=json.load(open(D2+"casos.json"))
for tag in sys.argv[1:]:
    res={}; saltos3=[]
    for c in casos:
        y,_=sf.read(f"{D2}{tag}{c['k']}.wav"); st=trilha(y); med=np.nanmedian(st); s="".join(c["tokens"]); ini=c["inicioX"]
        for i in range(len(st)-1):
            if st[i]==st[i] and st[i+1]==st[i+1] and abs(st[i+1]-st[i])>3: saltos3.append((c["k"],round(i*0.005,3),round(st[i+1]-st[i],1)))
        for pad,nome in PAL.items():
            i=s.find(pad)
            while i>=0:
                a0=max(0,ini[i]-960); b0=(ini[i+len(pad)] if i+len(pad)<len(ini) else len(y))-960
                r=medir(st[a0//H:b0//H],med)
                if r: res.setdefault(nome,[]).append(r["salto"])
                i=s.find(pad,i+1)
    print(f"{tag:6s} "+"  ".join(f"{n}: {np.mean(v):.1f}" for n,v in sorted(res.items()))+f"   saltos>3st: {saltos3}")
