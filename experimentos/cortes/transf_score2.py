# Desafinação no áudio do caminho de frases curtas: saltos entre quadros, saltos de nota entre sílabas,
# tremor e fidelidade ao tom da frase sozinha. Uso: DIR=... python3 transf_score2.py tag1 tag2 ...
import sys, json, os
import numpy as np, soundfile as sf, parselmouth
from scipy.ndimage import uniform_filter1d
SR=24000; D=os.environ["DIR"]; casos=json.load(open(D+"casos.json"))
def tr(y):
    p=parselmouth.Sound(y,SR).to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400); return p.xs(),p.selected_array["frequency"]
fontes={c["k"]:tr(sf.read(f"{D}f{c['k']}.wav")[0]) for c in casos}
for tag in sys.argv[1:]:
    j2=j3=s3=0; trs=[]; sil=[]; fid=[]
    for c in casos:
        y,_=sf.read(f"{D}{tag}{c['k']}.wav"); t,f=tr(y)
        st=np.where(f>0,12*np.log2(np.maximum(f,1)/100),np.nan)
        for a,b in zip(st[:-1],st[1:]):
            if a==a and b==b: j2+=abs(b-a)>2; j3+=abs(b-a)>3
        v=st[~np.isnan(st)]; trs.append(np.std(v-uniform_filter1d(v,9)))
        # saltos de nota através de consoantes (vão sem voz de até 150 ms)
        runs=[]; k=0
        while k<len(st):
            if st[k]==st[k]:
                e=k
                while e<len(st) and st[e]==st[e]: e+=1
                runs.append((k,e)); k=e
            else: k+=1
        mx=0
        for (a,e1),(b,e2) in zip(runs[:-1],runs[1:]):
            if b-e1<=30 and e1-a>=3 and e2-b>=3:
                sj=abs(np.median(st[b:b+3])-np.median(st[e1-3:e1])); s3+=sj>4; mx=max(mx,sj)
        sil.append(mx)
        # fidelidade: |Δ| mediano até a fonte (mapa por símbolo)
        tf,ff=fontes[c["k"]]; iX=np.array(c["inicioX"]); iF=np.array(c["inicioF"]); n=min(len(iX),len(iF)); ds=[]
        for tt,fv in zip(t,f):
            if fv<=0: continue
            sx=tt*SR; i=np.searchsorted(iX[:n],sx,side="right")-1
            if i<0 or i>=n-1: continue
            m=iF[i]+(sx-iX[i])/max(1,iX[i+1]-iX[i])*(iF[i+1]-iF[i]); g=ff[min(len(ff)-1,int(round(m/SR/0.005)))]
            if g>0: ds.append(abs(12*np.log2(fv/g)))
        if ds: fid.append(np.median(ds))
    print(f"{tag:10s} saltos>2st {j2:3d} >3st {j3:3d} | saltos de nota >4st {s3:3d} maior/frase {np.mean(sil):4.2f} | tremor {np.mean(trs):.2f} | distância da fonte {np.mean(fid):.2f}")
