import sys; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, tipos
from scipy.ndimage import uniform_filter1d
SR=24000
txt=[l for l in open("/home/claude/tremor/todas.txt").read().split("\n") if l.strip()]
A={v:sf.read(f"/home/claude/tremor/app-{v}.wav")[0] for v in sys.argv[1:]}; S={v:tipos.segmentos(x) for v,x in A.items()}
print({v:len(s) for v,s in S.items()}, len(txt))
tot={v:[0,0,[],[]] for v in A}
for k,t in enumerate(txt):
    out=[]; vals=[]
    for v in A:
        a,b=S[v][k]; y=A[v][a:b]
        f=parselmouth.Sound(y,SR).to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400).selected_array["frequency"]
        st=np.where(f>0,12*np.log2(np.maximum(f,1)/100),np.nan)
        j=[abs(b_-a_) for a_,b_ in zip(st[:-1],st[1:]) if a_==a_ and b_==b_]
        runs=[];i=0
        while i<len(st):
            if st[i]==st[i]:
                e=i
                while e<len(st) and st[e]==st[e]: e+=1
                runs.append((i,e)); i=e
            else: i+=1
        sl=[abs(np.median(st[b2:b2+3])-np.median(st[e1-3:e1])) for (a1,e1),(b2,e2) in zip(runs[:-1],runs[1:]) if b2-e1<=30 and e1-a1>=3 and e2-b2>=3]
        v_=st[~np.isnan(st)]; tr=np.std(v_-uniform_filter1d(v_,9))
        r=(sum(x>2.5 for x in j), max(sl) if sl else 0, tr, len(y)); vals.append(r)
        tot[v][0]+=r[0]; tot[v][1]+=sum(x>4 for x in sl); tot[v][2].append(r[1]); tot[v][3].append(tr)
    mud=" " if np.array_equal(A[list(A)[0]][S[list(A)[0]][k][0]:S[list(A)[0]][k][1]], A[list(A)[1]][S[list(A)[1]][k][0]:S[list(A)[1]][k][1]]) else "*"
    print(f"{mud} {t[:40]:40s} | "+" | ".join(f"{v}: saltos>2,5 {r[0]} maior salto de nota {r[1]:.1f} tremor {r[2]:.2f}" for v,r in zip(A,vals)))
for v,a in tot.items(): print(f"TOTAL {v}: saltos>2,5st {a[0]}  saltos de nota>4st {a[1]}  maior salto médio {np.mean(a[2]):.2f}  tremor {np.mean(a[3]):.2f}")
