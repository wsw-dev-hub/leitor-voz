# Tremulação por palavra: modulação rápida do tom e do volume, jitter, shimmer, HNR.
import sys, json, os; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, librosa, tipos, tamanho
from parselmouth.praat import call
from scipy.ndimage import uniform_filter1d
SR=24000; P=("am_michael",0.4,1.15,0.99); H=120
D="/home/claude/tremor/"
fon=[t["fon"] for t in json.load(open(D+"fon.json"))["trechos"]]
casos={c["f"].rstrip("ˑ"):c for c in json.load(open(D+"dump/casos.json"))}
PAL={"aɾtezˈɐ̃ʊ̃":"artesão","dˌominˈaɾ":"dominar","dˌominˈar":"dominar","dˌomˈĩnæ":"domina","tˈɛkynikæ":"técnica","prˌudˈAŋsjæ":"prudência",
     "vˌiɾtˈuʤi":"virtude*","prˈaʧikæ":"prática*","trˌabˈal˭jæ":"trabalha*","kˈWmæ":"calma*","prˌesˈizʊ":"preciso*","kˈoɾpʊ":"corpo*","xˈaɾæ":"rara*","ʤˈiæs":"dias*"}
def janelas(toks, ini, n):
    s="".join(toks); out=[]
    for pad,nome in PAL.items():
        i=s.find(pad)
        while i>=0:
            a=ini[i]; b=ini[i+len(pad)] if i+len(pad)<len(ini) else n
            out.append((nome,max(0,a-960),max(1,b-960))); i=s.find(pad,i+1)
    return out
def medir(y):
    snd=parselmouth.Sound(y.astype(np.float64),SR)
    p=snd.to_pitch_ac(time_step=0.0025,pitch_floor=60,pitch_ceiling=400); f=p.selected_array["frequency"]
    # modulação do tom: resíduo em semitons acima de uma tendência de 60 ms, só em trechos com voz ≥ 40 ms
    res=[]; mods=[]
    k=0
    while k<len(f):
        if f[k]>0:
            e=k
            while e<len(f) and f[e]>0: e+=1
            if e-k>=16:
                st=12*np.log2(f[k:e]/100); r=st-uniform_filter1d(st,24,mode="nearest"); res.append(r)
            k=e
        else: k+=1
    r=np.concatenate(res) if res else np.array([0.0])
    tr=float(np.sqrt(np.mean(r**2)))
    # quantas inversões de sentido por segundo (balanço) no resíduo
    sg=np.sign(np.diff(r)); inv=np.sum(sg[1:]*sg[:-1]<0)/(len(r)*0.0025) if len(r)>3 else 0
    # volume: modulação 4–15 Hz do envelope
    env=librosa.feature.rms(y=y.astype(np.float32),frame_length=480,hop_length=60)[0]+1e-6
    dB=20*np.log10(env); dt=dB-uniform_filter1d(dB,40,mode="nearest"); vol=float(np.std(dt[env>env.max()*0.1])) if np.any(env>env.max()*0.1) else 0
    try:
        pp=call(snd,"To PointProcess (periodic, cc)",60,400)
        jit=call(pp,"Get jitter (local)",0,0,0.0001,0.02,1.3)*100
        shim=call([snd,pp],"Get shimmer (local)",0,0,0.0001,0.02,1.3,1.6)*100
    except Exception: jit=shim=np.nan
    hnr=call(snd.to_harmonicity_cc(0.01,60,0.1,1.0),"Get mean",0,0)
    return dict(tr=tr,inv=inv,vol=vol,jit=jit,shim=shim,hnr=hnr)
def mfcc(y): return librosa.feature.mfcc(y=y.astype(np.float32),sr=SR,n_mfcc=20,hop_length=H,n_fft=1024)
app,_=sf.read(D+"app.wav"); seg=tipos.segmentos(app)
linhas=[]
for k,ps in enumerate(fon):
    w,sp,n=tamanho.sint(ps,None,*P); g=tipos.segmentos(w,gap=0.3); off=g[0][0]; wm=w[off:g[-1][1]]
    toks=[c for c,_,_ in sp]; iniM=[s-off for _,s,_ in sp]
    jm=janelas(toks,iniM,len(wm))
    a,b=seg[k]; ya=app[a:b]
    _,wp=librosa.sequence.dtw(mfcc(wm),mfcc(ya)); wp=wp[::-1]; mapa=np.interp(np.arange(mfcc(wm).shape[1]),wp[:,0],wp[:,1])
    c=casos.get(ps.rstrip("ˑ"))
    for nome,a0,b0 in jm:
        r={"modelo":medir(wm[a0:b0])}
        a1=int(mapa[min(a0//H,len(mapa)-1)]*H); b1=int(mapa[min(b0//H,len(mapa)-1)]*H); r["app"]=medir(ya[a1:b1])
        if c:
            x,_=sf.read(f"{D}dump/x{c['k']}.wav"); f,_=sf.read(f"{D}dump/f{c['k']}.wav")
            for tag,sig,ini in (("sozinha",f,c["inicioF"]),("contexto",x,c["inicioX"])):
                for nm,p0,p1 in janelas(c["tokens"],ini,len(sig)):
                    if nm==nome: r[tag]=medir(sig[p0:p1]); break
        linhas.append(dict(frase=k,palavra=nome,curta=bool(c),**{f"{t}.{m}":v for t,dd in r.items() for m,v in dd.items()}))
json.dump(linhas,open(D+"medidas.json","w"),default=float)
import collections
print(f"{'palavra':11s} {'versão':9s} {'tremor st':>9s} {'balanço/s':>9s} {'volume dB':>9s} {'jitter%':>8s} {'shimmer%':>8s} {'HNR':>5s}  n")
grp=collections.defaultdict(list)
for l in linhas: grp[l["palavra"]].append(l)
for nome in sorted(grp, key=lambda z:(z.endswith("*"),z)):
    for t in ["modelo","sozinha","contexto","app"]:
        ls=[l for l in grp[nome] if f"{t}.tr" in l]
        if not ls: continue
        m=lambda q: np.nanmean([l[f"{t}.{q}"] for l in ls])
        print(f"{nome:11s} {t:9s} {m('tr'):9.2f} {m('inv'):9.1f} {m('vol'):9.2f} {m('jit'):8.2f} {m('shim'):8.2f} {m('hnr'):5.1f}  {len(ls)}")
