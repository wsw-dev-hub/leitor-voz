import sys, json, os
import numpy as np, soundfile as sf, parselmouth
from scipy.ndimage import uniform_filter1d
SR=24000; D=os.environ["DIR"]
for c in json.load(open(D+"casos.json")):
    out=[]
    for tag in sys.argv[1:]:
        y,_=sf.read(f"{D}{tag}{c['k']}.wav"); f=parselmouth.Sound(y,SR).to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400).selected_array["frequency"]
        j=[abs(12*np.log2(b/a)) for a,b in zip(f[:-1],f[1:]) if a>0 and b>0]; v=f[f>0]; st=12*np.log2(v/100)
        # buracos de voz curtos (5–20 ms) no meio de trecho com voz: sinal de PSOLA ligando/desligando
        z=(f>0).astype(int); bur=0; k=0
        while k<len(z):
            if z[k]==0:
                e=k
                while e<len(z) and z[e]==0: e+=1
                if 0<k and e<len(z) and e-k<=4: bur+=1
                k=e
            else: k+=1
        out.append(f"{tag} tr {np.std(st-uniform_filter1d(st,9)):.2f} m {max(j):.1f} bur {bur}")
    print(f"{c['f'][:34]:34s} | "+" | ".join(out))
