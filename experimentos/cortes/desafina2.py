import sys, json; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, tipos
from scipy.ndimage import uniform_filter1d
SR=24000
d=json.load(open("/home/claude/desafina/fonemas.json"))
def trilha(y):
    p=parselmouth.Sound(y.astype(np.float64),SR).to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400)
    return p.xs(), p.selected_array["frequency"]
def instab(t,f):
    j=[(t[i],12*np.log2(f[i+1]/f[i])) for i in range(len(f)-1) if f[i]>0 and f[i+1]>0]
    v=np.array([x for x in f if x>0]); st=12*np.log2(v/100)
    tr=np.std(st-uniform_filter1d(st,9)) if len(st)>10 else np.nan
    return sum(abs(s)>1 for _,s in j), sum(abs(s)>3 for _,s in j), tr, [(round(a,2),round(s,1)) for a,s in j if abs(s)>2]
vs=sys.argv[1:]
segs={}
for v in vs:
    x,_=sf.read(f"/home/claude/desafina/app-{v}.wav"); segs[v]=(x,tipos.segmentos(x))
for k,it in enumerate(d):
    print(it["f"])
    for v in vs:
        x,seg=segs[v]; a,b=seg[k]; t,f=trilha(x[a:b]); m=instab(t,f)
        print(f"   {v:12s} dur {(b-a)/SR:.2f}s saltos>1st {m[0]:3d} >3st {m[1]:2d} tremor {m[2]:.2f}  saltos>2st {m[3]}")
