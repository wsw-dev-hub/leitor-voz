# Quanto o tom de cada versão segue o da frase sozinha (objetivo da cópia): mediana |Δ| em semitons
import sys, json; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth
import os
SR=24000; D=os.environ.get("DIR","/home/claude/transf/")
casos=json.load(open(D+"casos.json"))
def tr(y):
    p=parselmouth.Sound(y,SR).to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400); return p.xs(), p.selected_array["frequency"]
tot={}
for c in casos:
    fs,_=sf.read(f"{D}f{c['k']}.wav"); tf,ff=tr(fs)
    iX=np.array(c["inicioX"]+[10**9]); iF=np.array(c["inicioF"]+[len(fs)])
    linha=[]
    for tag in sys.argv[1:]:
        y,_=sf.read(f"{D}{tag}{c['k']}.wav"); t,f=tr(y)
        ds=[]
        for tt,v in zip(t,f):
            s=tt*SR; i=np.searchsorted(iX,s,side="right")-1
            if i<0 or i>=len(c["inicioX"]) or v<=0: continue
            b=iX[i+1] if i+1<len(c["inicioX"]) else len(y)
            m=iF[i]+(s-iX[i])/max(1,b-iX[i])*(iF[i+1]-iF[i])
            g=ff[min(len(ff)-1,max(0,int(round(m/SR/0.005))))]
            if g>0: ds.append(abs(12*np.log2(v/g)))
        md=np.median(ds); tot.setdefault(tag,[]).append(md); linha.append(f"{tag} {md:.2f}")
    print(f"{c['f'][:40]:40s}", "  ".join(linha))
print("MÉDIA", "  ".join(f"{k} {np.mean(v):.2f}" for k,v in tot.items()))
