import sys, json; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth
from scipy.ndimage import uniform_filter1d
import os
SR=24000; D=os.environ.get("DIR","/home/claude/transf/")
casos=json.load(open(D+"casos.json"))
ALVOS={"trAn":"treinar","udˈAŋsjæ":"prudência","tˈɛkynikæ":"técnica"}
def met(f):
    j=[12*np.log2(b/a) for a,b in zip(f[:-1],f[1:]) if a>0 and b>0]; v=f[f>0]
    if len(v)<6: return None
    st=12*np.log2(v/100); return dict(fim=np.median(st[-6:])-np.median(st), faixa=st.max()-st.min(), s1=sum(abs(x)>1 for x in j), maior=max(map(abs,j)) if j else 0, tremor=np.std(st-uniform_filter1d(st,9)), pico=v.max())
tags=sys.argv[1:]; tot={}
for c in casos:
    s="".join(c["tokens"]); ini=c["inicioX"]; linha=[]
    for tag in tags:
        y,_=sf.read(f"{D}{tag}{c['k']}.wav")
        p=parselmouth.Sound(y,SR).to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400); t=p.xs(); f=p.selected_array["frequency"]
        frase=met(f); partes=[f"frase tremor {frase['tremor']:.2f} saltos {frase['s1']} maior {frase['maior']:.1f} fim {frase['fim']:+.1f}st"]
        tot.setdefault((tag,"frase"),[]).append(frase)
        for pad,nome in ALVOS.items():
            i=s.find(pad)
            if i<0: continue
            a=ini[i]/SR-0.04; b=(ini[i+len(pad)] if i+len(pad)<len(ini) else len(y))/SR-0.04
            r=met(f[(t>=a)&(t<b)])
            if r: partes.append(f"{nome} tr {r['tremor']:.2f} s {r['s1']} m {r['maior']:.1f} pico {r['pico']:.0f}"); tot.setdefault((tag,nome),[]).append(r)
        linha.append(f"  {tag:8s} "+" | ".join(partes))
    print(c["f"]); print("\n".join(linha))
print("\nMÉDIAS")
for (tag,nome),rs in sorted(tot.items(), key=lambda z:(z[0][1],z[0][0])):
    print(f"  {nome:10s} {tag:8s} tremor {np.mean([r['tremor'] for r in rs]):.2f} saltos {np.mean([r['s1'] for r in rs]):.1f} maior {np.mean([r['maior'] for r in rs]):.1f} pico {np.mean([r['pico'] for r in rs]):.0f}")
