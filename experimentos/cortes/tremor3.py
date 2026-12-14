import sys, json; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, librosa, tipos, tamanho, nucleo
SR=24000; P=("am_michael",0.4,1.15,0.99); H=120; D="/home/claude/tremor/"
fon=[t["fon"] for t in json.load(open(D+"fon.json"))["trechos"]]
PAL={"aɾtezˈɐ̃ʊ̃":"artesão","dˌominˈaɾ":"dominar","dˌominˈar":"dominar","dˌomˈĩnæ":"domina","tˈɛkynikæ":"técnica","prˌudˈAŋsjæ":"prudência",
     "vˌiɾtˈuʤi":"virtude*","prˈaʧikæ":"prática*","trˌabˈal˭jæ":"trabalha*","kˈWmæ":"calma*","prˌesˈizʊ":"preciso*","kˈoɾpʊ":"corpo*","xˈaɾæ":"rara*","ʤˈiæs":"dias*"}
def mfcc(y): return librosa.feature.mfcc(y=y.astype(np.float32),sr=SR,n_mfcc=20,hop_length=H,n_fft=1024)
app,_=sf.read(D+"app.wav"); seg=tipos.segmentos(app); res={}
for k,ps in enumerate(fon):
    w,sp,n=tamanho.sint(ps,None,*P); g=tipos.segmentos(w,gap=0.3); off=g[0][0]; wm=w[off:g[-1][1]]
    s="".join(c for c,_,_ in sp); a,b=seg[k]; ya=app[a:b]
    Mm=mfcc(wm); _,wp=librosa.sequence.dtw(Mm,mfcc(ya)); wp=wp[::-1]; mapa=np.interp(np.arange(Mm.shape[1]),wp[:,0],wp[:,1])
    for pad,nome in PAL.items():
        i=s.find(pad)
        while i>=0:
            a0=max(0,sp[i][1]-off-960); b0=(sp[i+len(pad)][1] if i+len(pad)<len(sp) else len(w))-off-960
            for tag,sig,(p0,p1) in (("modelo",wm,(a0,b0)),("app",ya,(int(mapa[min(a0//H,len(mapa)-1)]*H),int(mapa[min(b0//H,len(mapa)-1)]*H)))):
                r=nucleo.nucleo(sig[p0:p1])
                if r: res.setdefault((nome,tag),[]).append(r)
            i=s.find(pad,i+1)
print(f"{'palavra':11s} {'versão':7s} {'núcleo ms':>9s} {'F0':>4s} {'oscil st':>8s} {'extr/100ms':>10s} {'jitter%':>7s} {'shim%':>6s} {'HNR':>5s} {'sub dB':>6s}")
for nome in sorted({k[0] for k in res},key=lambda z:(z.endswith("*"),z)):
    for tag in ["modelo","app"]:
        rs=res.get((nome,tag),[]); m=lambda q: np.nanmean([r[q] for r in rs])
        print(f"{nome:11s} {tag:7s} {m('dur'):9.0f} {m('f0'):4.0f} {m('osc'):8.2f} {m('ext'):10.1f} {m('jit'):7.2f} {m('shim'):6.1f} {m('hnr'):5.1f} {m('sub'):6.1f}  n={len(rs)}")
