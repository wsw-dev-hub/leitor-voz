# Variantes de fonemas no modelo puro (parâmetros do Professor): qualidade da voz na parte de interesse da palavra.
import sys; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, parselmouth, tamanho, modul
from parselmouth.praat import call
from scipy.ndimage import uniform_filter1d
SR=24000; P=("am_michael",0.4,1.15,0.99)
def qualidade(y):
    snd=parselmouth.Sound(y.astype(np.float64),SR)
    f=snd.to_pitch_ac(time_step=0.0025,pitch_floor=60,pitch_ceiling=400).selected_array["frequency"]
    res=[]; k=0
    while k<len(f):
        if f[k]>0:
            e=k
            while e<len(f) and f[e]>0: e+=1
            if e-k>=12: st=12*np.log2(f[k:e]/100); res.append(st-uniform_filter1d(st,12,mode="nearest"))
            k=e
        else: k+=1
    osc=float(np.sqrt(np.mean(np.concatenate(res)**2))) if res else np.nan
    voz=np.mean(f>0)
    try:
        pp=call(snd,"To PointProcess (periodic, cc)",60,400)
        jit=call(pp,"Get jitter (local)",0,0,0.0001,0.02,1.3)*100; shim=call([snd,pp],"Get shimmer (local)",0,0,0.0001,0.02,1.3,1.6)*100
    except Exception: jit=shim=np.nan
    try: hnr=call(snd.to_harmonicity_cc(0.005,60,0.1,1.0),"Get mean",0,0)
    except Exception: hnr=np.nan
    m=modul.modul(y)
    return dict(osc=osc,jit=jit,shim=shim,hnr=hnr,rap=m["vol_rapido"],voz=voz)
def rodar(titulo, frases, variantes, ini_rel, fim_rel=None):
    """frases com {X}; variantes [(fon, nome)]; ini_rel: subcadeia da palavra onde começa a parte medida"""
    print("==",titulo)
    for fon,nome in variantes:
        rs=[]
        for fr in frases:
            ps=fr.replace("{X}",fon)
            try: w,sp,n=tamanho.sint(ps,None,*P)
            except Exception as e: continue
            toks=[c for c,_,_ in sp]; s="".join(toks)
            alvo="".join(c for c in fon if c in tamanho.exp.VOCAB); i=s.find(alvo)
            if i<0: continue
            j=i+alvo.find(ini_rel) if ini_rel and ini_rel in alvo else i
            e=i+len(alvo) if not fim_rel else i+alvo.find(fim_rel)
            a=sp[j][1]-960; b=(sp[e][1] if e<len(sp) else len(w))-960
            rs.append(qualidade(w[max(0,a):b]))
        m=lambda q: np.nanmean([r[q] for r in rs])
        print(f"  {nome:30s} oscil {m('osc'):.2f}st  jitter {m('jit'):.2f}%  shimmer {m('shim'):5.1f}%  HNR {m('hnr'):5.1f}dB  vibração 15–40Hz {m('rap'):.2f}  voz {m('voz'):.2f}  n={len(rs)}")
