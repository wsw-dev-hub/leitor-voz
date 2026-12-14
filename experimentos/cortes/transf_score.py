import sys, json, os; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth
from scipy.ndimage import uniform_filter1d
SR=24000; D=os.environ.get("DIR")
casos=json.load(open(D+"casos.json"))
for tag in sys.argv[1:]:
    tr=[];g3=0;g2=0;mx=[]
    for c in casos:
        y,_=sf.read(f"{D}{tag}{c['k']}.wav"); f=parselmouth.Sound(y,SR).to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400).selected_array["frequency"]
        j=[abs(12*np.log2(b/a)) for a,b in zip(f[:-1],f[1:]) if a>0 and b>0]; v=f[f>0]; st=12*np.log2(v/100)
        tr.append(np.std(st-uniform_filter1d(st,9))); g3+=sum(x>3 for x in j); g2+=sum(x>2 for x in j); mx.append(max(j))
    print(f"{tag:10s} tremor {np.mean(tr):.2f}  saltos>2st {g2:3d}  >3st {g3:3d}  maior médio {np.mean(mx):.1f}")
