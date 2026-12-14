# Desafinação por palavra: saltos de nota entre sílabas (através de consoantes), velocidade dos deslizes
# dentro da vogal, e quanto o pico da palavra se destaca da frase.
import sys, json; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, librosa, tipos, tamanho
SR=24000; P=("am_michael",0.4,1.15,0.99); H=120; D="/home/claude/tremor/"
fon=[t["fon"] for t in json.load(open(D+"fon.json"))["trechos"]]
PAL={"aɾtezˈɐ̃ʊ̃":"artesão","dˌominˈaɾ":"dominar","dˌominˈar":"dominar","dˌomˈĩnæ":"dominar","tˈɛkynikæ":"técnica","prˌudˈAŋsjæ":"prudência",
     "vˌiɾtˈuʤi":"comparação","prˈaʧikæ":"comparação","trˌabˈal":"comparação","kˈWmæ":"comparação","prˌesˈizʊ":"comparação","kˈoɾpʊ":"comparação","xˈaɾæ":"comparação","ʤˈiæs":"comparação"}
def trilha(y):
    p=parselmouth.Sound(y,SR).to_pitch_ac(time_step=0.005,pitch_floor=60,pitch_ceiling=400); f=p.selected_array["frequency"]
    return np.where(f>0,12*np.log2(np.maximum(f,1)/100),np.nan)
def medir(st, med):
    v=~np.isnan(st)
    if v.sum()<6: return None
    runs=[]; k=0
    while k<len(st):
        if v[k]:
            e=k
            while e<len(st) and v[e]: e+=1
            runs.append((k,e)); k=e
        else: k+=1
    saltos=[abs(np.median(st[b:min(b+3,e2)])-np.median(st[max(a,e1-3):e1])) for (a,e1),(b,e2) in zip(runs[:-1],runs[1:]) if b-e1<=30]
    desl=[]
    for a,e in runs:
        if e-a>=8:
            s=np.convolve(st[a:e],np.ones(6)/6,"valid"); desl.append(np.max(np.abs(np.diff(s)))/0.005)
    return dict(salto=max(saltos) if saltos else 0, desl=max(desl) if desl else 0, destaque=np.nanmax(st)-med)
def mfcc(y): return librosa.feature.mfcc(y=y.astype(np.float32),sr=SR,n_mfcc=20,hop_length=H,n_fft=1024)
app,_=sf.read(D+"app.wav"); seg=tipos.segmentos(app); res={}
for k,ps in enumerate(fon):
    w,sp,n=tamanho.sint(ps,None,*P); g=tipos.segmentos(w,gap=0.3); off=g[0][0]; wm=w[off:g[-1][1]]
    s="".join(c for c,_,_ in sp); a,b=seg[k]; ya=app[a:b]
    Mm=mfcc(wm); _,wp=librosa.sequence.dtw(Mm,mfcc(ya)); wp=wp[::-1]; mapa=np.interp(np.arange(Mm.shape[1]),wp[:,0],wp[:,1])
    stM=trilha(wm); stA=trilha(ya); medM=np.nanmedian(stM); medA=np.nanmedian(stA)
    for pad,nome in PAL.items():
        i=s.find(pad)
        while i>=0:
            a0=max(0,sp[i][1]-off-960); b0=(sp[i+len(pad)][1] if i+len(pad)<len(sp) else len(w))-off-960
            r=medir(stM[a0//H:b0//H],medM); 
            if r: res.setdefault((nome,"modelo"),[]).append(r)
            p0=int(mapa[min(a0//H,len(mapa)-1)]); p1=int(mapa[min(b0//H,len(mapa)-1)])
            r=medir(stA[p0:p1],medA)
            if r: res.setdefault((nome,"app"),[]).append(r)
            i=s.find(pad,i+1)
for nome in ["artesão","dominar","técnica","prudência","comparação"]:
    for tag in ["modelo","app"]:
        rs=res[(nome,tag)]; m=lambda q: np.mean([r[q] for r in rs])
        print(f"{nome:11s} {tag:6s} maior salto entre sílabas {m('salto'):4.1f} st | deslize mais rápido {m('desl'):4.0f} st/s | pico acima da frase {m('destaque'):4.1f} st | n={len(rs)}")
