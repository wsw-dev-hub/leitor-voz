# Mesma lista de 4 formas: app hoje, modelo junto, itens separados, janela deslizante (com medidas por item).
import sys, unicodedata; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, tamanho
from parselmouth.praat import call
SR=24000; P=("am_michael",0.4,1.15,0.99)
N=lambda s: unicodedata.normalize("NFD",s)
INTRO=N("ˌepiktˈɛtʊ kˌolˈɔkæ de ũŋ lˈadʊ")
IT=[N(x) for x in ["nˌɔsʊz ʒˌuwɡamˈAŋtʊs","ʊz ˌimpˈuwsʊs","ʊz dˌezˈeʒʊs","az ˌaveɾsˈõjs"]]
NOME=["julgamentos","impulsos","desejos","aversões"]
seq=[INTRO]+IT
def toks(x): return "".join(c for c in x if c in tamanho.exp.VOCAB)
def corte(w,a,b):
    a=max(0,a); b=min(len(w),b); h=240; best=a; men=1e99
    for i in range(a,max(a+1,b-h),60):
        e=float(np.sum(w[i:i+h]**2))
        if e<men: men=e; best=i+h//2
    return best
def medir(y):
    snd=parselmouth.Sound(y,SR); f=snd.to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400).selected_array["frequency"]; v=f[f>0]
    try: hnr=call(snd.to_harmonicity_cc(0.01,60,0.1,1.0),"Get mean",0,0)
    except Exception: hnr=np.nan
    return np.median(v), np.median(v[-6:]), hnr
def janela(k):
    viz=([seq[k-1]] if k>0 else [])+[seq[k]]+([seq[k+1]] if k+1<len(seq) else [])
    w,sp,n=tamanho.sint(", ".join(viz)+".",None,*P); s="".join(c for c,_,_ in sp)
    pos=0; ini=[]
    for v in viz:
        i=s.find(toks(v),pos); ini.append(i); pos=i+len(toks(v))
    j=1 if k>0 else 0
    a=0 if j==0 else corte(w, sp[ini[j]-2][1], sp[ini[j]][1])
    b=len(w) if j+1>=len(ini) else corte(w, sp[ini[j+1]-2][1], sp[ini[j+1]][1])
    y=w[a:b].copy(); r=min(120,len(y)); y[:r]*=np.linspace(0,1,r); y[-r:]*=np.linspace(1,0,r)
    return y
partes=[janela(k) for k in range(len(seq))]
for k in range(1,5):
    m=medir(partes[k]); print(f"janela deslizante  {NOME[k-1]:12s} tom {m[0]:.0f} Hz  fim {m[1]:.0f} Hz  HNR {m[2]:.1f}")
jan=np.concatenate(partes)
junto,_,_=tamanho.sint(INTRO+": "+"; ".join(IT)+".",None,*P)
sep=np.concatenate([np.concatenate([tamanho.sint(x+".",None,*P)[0],np.zeros(int(0.15*SR))]) for x in seq])
app,_=sf.read("/home/claude/listas/app-p0.wav"); sil=np.zeros(int(1.0*SR))
sf.write("/home/claude/listas/listas-alternativas.wav",np.concatenate([app,sil,junto,sil,sep,sil,jan]).astype(np.float32),SR)
