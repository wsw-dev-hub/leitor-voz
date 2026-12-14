import sys, json; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, parselmouth, tamanho
from parselmouth.praat import call
SR=24000; P=("am_michael",0.4,1.15,0.99)
INTRO="ˌepiktˈɛtʊ kˌolˈɔkæ de ũŋ lˈadʊ:"
import unicodedata
IT=["nˌɔsʊz ʒˌuwɡamˈAŋtʊs","ʊz ˌimpˈuwsʊs","ʊz dˌezˈeʒʊs","az ˌaveɾsˈõjs"]
NOME=["julgamentos","impulsos","desejos","aversões"]
def medir_item(w,a,b,Iref):
    snd=parselmouth.Sound(w[a:b],SR); f=snd.to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400).selected_array["frequency"]; v=f[f>0]
    I=snd.to_intensity(minimum_pitch=60,time_step=0.005).values[0]
    try: hnr=call(snd.to_harmonicity_cc(0.01,60,0.1,1.0),"Get mean",0,0)
    except Exception: hnr=np.nan
    return np.median(v), v.max(), np.percentile(I,90)-Iref, hnr
def junto(sep, fim="."):
    ps=INTRO+" "+(sep+" ").join(IT)+fim
    w,sp,n=tamanho.sint(ps,None,*P); s="".join(c for c,_,_ in sp); Iref=np.percentile(parselmouth.Sound(w,SR).to_intensity(minimum_pitch=60).values[0],90)
    out=[]
    for it in IT:
        alvo="".join(c for c in unicodedata.normalize("NFD",it) if c in tamanho.exp.VOCAB); i=s.find(alvo); e=i+len(alvo)
        out.append(medir_item(w,max(0,sp[i][1]-960),(sp[e][1] if e<len(sp) else len(w))-960,Iref))
    return out,n
def separado(fimItem):
    w0,_,_=tamanho.sint(INTRO.replace(":","."),None,*P); Iref=np.percentile(parselmouth.Sound(w0,SR).to_intensity(minimum_pitch=60).values[0],90)
    out=[]
    for k,it in enumerate(IT):
        w,sp,n=tamanho.sint(it+(fimItem if k<3 else "."),None,*P); out.append(medir_item(w,0,len(w),Iref))
    return out,max(len(it) for it in IT)
VAR={"atual: junto com ;":lambda: junto(";"),"junto com ,":lambda: junto(","),"junto com … ":lambda: junto("…"),
     "cada item frase própria (.)":lambda: separado("."),"cada item sozinho terminando em ,":lambda: separado(",")}
for nome,fn in VAR.items():
    out,n=fn()
    print(f"{nome:36s} "+" | ".join(f"{NOME[k]} {o[0]:.0f}Hz pico {o[1]:.0f} vol {o[2]:+.1f} HNR {o[3]:.1f}" for k,o in enumerate(out)))
