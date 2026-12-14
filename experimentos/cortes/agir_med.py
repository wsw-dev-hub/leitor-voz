# Desafinação por palavra nas etapas: modelo puro, frase sozinha, contexto (sem cópia de tom) e app.
import sys, json, unicodedata; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, librosa, tipos, tamanho
SR=24000; P=("am_michael",0.4,1.15,0.99); H=120; D="/home/claude/agir/"
N=lambda s: unicodedata.normalize("NFD",s)
fon=[N(t["fon"]) for t in json.load(open(D+"fon.json"))["trechos"]]
PAL={N(k):v for k,v in {"aʒˈir":"agir","aʒˈiɾ":"agir","dˌominˈaɾ":"dominar","dˌominˈar":"dominar","trAnˈar":"treinar","trAnˈaɾ":"treinar",
     "prˌudˈAŋsjæ":"prudência","sˌozˈĩɲʊ":"sozinho","prˌesˈizʊ":"(preciso)","kˈWmæ":"(calma)","mˈedʊ":"(medo)","vˌiɾtˈuʤi":"(virtude)","prˈaʧikæ":"(prática)","ʤˈiæs":"(dias)","sˈabi":"(sabe)","tˈɛkynikæ":"(técnica)"}.items()}
def trilha(y):
    s=parselmouth.Sound(y,SR); f=s.to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400).selected_array["frequency"]
    g=s.to_pitch_cc(time_step=0.005,pitch_floor=50,pitch_ceiling=400).selected_array["frequency"]
    n=min(len(f),len(g)); return np.where(f>0,12*np.log2(np.maximum(f,1)/100),np.nan), f[:n], g[:n]
def medir(st,f,g,med):
    v=~np.isnan(st)
    if v.sum()<6: return None
    runs=[];k=0
    while k<len(st):
        if v[k]:
            e=k
            while e<len(st) and v[e]: e+=1
            runs.append((k,e)); k=e
        else: k+=1
    leaps=[abs(np.median(st[b:min(b+3,e2)])-np.median(st[max(a,e1-3):e1])) for (a,e1),(b,e2) in zip(runs[:-1],runs[1:]) if b-e1<=30]
    salto5=max([abs(st[i+1]-st[i]) for i in range(len(st)-1) if v[i] and v[i+1]] or [0])
    desl=0
    for a,e in runs:
        if e-a>=8: s=np.convolve(st[a:e],np.ones(6)/6,"valid"); desl=max(desl,np.max(np.abs(np.diff(s)))/0.005)
    # tom incerto: os dois métodos de medida discordam (> 3 st) em quadros com voz
    inc=sum(1 for a,b in zip(f,g) if a>0 and b>0 and abs(12*np.log2(a/b))>3)*5
    return dict(leap=max(leaps) if leaps else 0, salto=salto5, desl=desl, pico=np.nanmax(st)-med, inc=inc)
def mfcc(y): return librosa.feature.mfcc(y=y.astype(np.float32),sr=SR,n_mfcc=20,hop_length=H,n_fft=1024)
app,_=sf.read(D+(sys.argv[1] if len(sys.argv)>1 else "app.wav")); seg=tipos.segmentos(app)
casos={N(c["f"]).rstrip("ˑ"):c for c in json.load(open(D+"dump/casos.json")) if not c["f"].endswith("ˑ")}
res={}
def janelas(s,ini,n):
    out=[]
    for pad,nome in PAL.items():
        i=s.find(pad)
        while i>=0:
            out.append((nome,max(0,ini[i]-960),(ini[i+len(pad)] if i+len(pad)<len(ini) else n)-960)); i=s.find(pad,i+1)
    return out
for k,ps in enumerate(fon):
    w,sp,n=tamanho.sint(ps,None,*P); g=tipos.segmentos(w,gap=0.3); off=g[0][0]; wm=w[off:g[-1][1]]
    s="".join(c for c,_,_ in sp); iniM=[x-off for _,x,_ in sp]
    a,b=seg[k]; ya=app[a:b]
    Mm=mfcc(wm); _,wp=librosa.sequence.dtw(Mm,mfcc(ya)); wp=wp[::-1]; mapa=np.interp(np.arange(Mm.shape[1]),wp[:,0],wp[:,1])
    stM,fM,gM=trilha(wm); stA,fA,gA=trilha(ya)
    for nome,a0,b0 in janelas(s,iniM,len(wm)):
        r=medir(stM[a0//H:b0//H],fM[a0//H:b0//H],gM[a0//H:b0//H],np.nanmedian(stM))
        if r: res.setdefault((nome,"modelo"),[]).append(r)
        p0=int(mapa[min(a0//H,len(mapa)-1)]); p1=int(mapa[min(b0//H,len(mapa)-1)])
        r=medir(stA[p0:p1],fA[p0:p1],gA[p0:p1],np.nanmedian(stA))
        if r: res.setdefault((nome,"app"),[]).append(r)
    c=casos.get(ps.rstrip("ˑ").replace("ˑ",""))
    if c:
        for tag,arq,ini in (("sozinha",f"{D}dump/f{c['k']}.wav",c["inicioF"]),("contexto",f"{D}dump/x{c['k']}.wav",c["inicioX"])):
            y,_=sf.read(arq); st,f,g=trilha(y)
            for nome,a0,b0 in janelas("".join(c["tokens"]),ini,len(y)):
                r=medir(st[a0//H:b0//H],f[a0//H:b0//H],g[a0//H:b0//H],np.nanmedian(st))
                if r: res.setdefault((nome,tag),[]).append(r)
print(f"{'palavra':11s} {'etapa':9s} {'salto entre sílabas':>19s} {'salto em 5 ms':>13s} {'deslize st/s':>12s} {'pico acima':>10s} {'tom incerto ms':>14s}  n")
for nome in ["agir","dominar","treinar","prudência","sozinho"]+sorted({k[0] for k in res if k[0].startswith("(")}):
    for tag in ["modelo","sozinha","contexto","app"]:
        rs=res.get((nome,tag),[])
        if not rs: continue
        m=lambda q: np.mean([r[q] for r in rs])
        print(f"{nome:11s} {tag:9s} {m('leap'):19.1f} {m('salto'):13.1f} {m('desl'):12.0f} {m('pico'):10.1f} {m('inc'):14.0f}  {len(rs)}")
