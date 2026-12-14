import sys; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, tipos
from scipy.ndimage import uniform_filter1d
SR=24000
txt=[l for l in open("/home/claude/desafina/texto.txt").read().split("\n") if l.strip()]+[l for l in open("/home/claude/transf/extras.txt").read().split("\n") if l.strip()]
A={v:sf.read(f"/home/claude/desafina/app-{v}.wav")[0] for v in sys.argv[1:]}
S={v:tipos.segmentos(x) for v,x in A.items()}
for k,t in enumerate(txt):
    out=[]
    for v in sys.argv[1:]:
        a,b=S[v][k]; y=A[v][a:b]
        p=parselmouth.Sound(y,SR).to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400); tt=p.xs(); f=p.selected_array["frequency"]
        j=[(tt[i],12*np.log2(f[i+1]/f[i])) for i in range(len(f)-1) if f[i]>0 and f[i+1]>0]
        v_=f[f>0]; st=12*np.log2(v_/100); tr=np.std(st-uniform_filter1d(st,9))
        big=[f"{a_:.2f}:{s:+.1f}" for a_,s in j if abs(s)>2.5]
        out.append(f"{v} tr {tr:.2f} dur {(b-a)/SR:.2f} {big}")
    print(f"{t[:34]:34s} | "+" | ".join(out))
