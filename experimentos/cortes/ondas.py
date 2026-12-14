# "Ondas" de tom dentro da palavra: picos e vales do tom suavizado (40 ms) com proeminência ≥ 1 semitom.
import sys, json; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, librosa, tipos, tamanho
from scipy.signal import find_peaks
SR=24000; P=("am_michael",0.4,1.15,0.99); H=120; D="/home/claude/tremor/"
fon=[t["fon"] for t in json.load(open(D+"fon.json"))["trechos"]]
PAL={"aɾtezˈɐ̃ʊ̃":"artesão","dˌominˈaɾ":"dominar","dˌominˈar":"dominar","dˌomˈĩnæ":"domina","tˈɛkynikæ":"técnica","prˌudˈAŋsjæ":"prudência",
     "vˌiɾtˈuʤi":"virtude*","prˈaʧikæ":"prática*","trˌabˈal":"trabalha*","kˈWmæ":"calma*","prˌesˈizʊ":"preciso*","kˈoɾpʊ":"corpo*","xˈaɾæ":"rara*","ʤˈiæs":"dias*","kˈɛr":"quer*"}
def ondas(y):
    p=parselmouth.Sound(y,SR).to_pitch_ac(time_step=0.005,pitch_floor=60,pitch_ceiling=400); f=p.selected_array["frequency"]
    v=f>0
    if v.sum()<6: return None
    st=np.full(len(f),np.nan); st[v]=12*np.log2(f[v]/100)
    idx=np.arange(len(f)); stc=np.interp(idx,idx[v],st[v])  # atravessa as consoantes surdas
    k=np.ones(8)/8; sm=np.convolve(np.pad(stc,4,mode="edge"),k,"same")[4:-4]
    sm=sm[v.argmax(): len(v)-v[::-1].argmax()]
    pk,_=find_peaks(sm,prominence=1.0); vl,_=find_peaks(-sm,prominence=1.0)
    ext=sorted(list(pk)+list(vl))
    amp=[abs(sm[b]-sm[a]) for a,b in zip(ext[:-1],ext[1:])]
    return dict(n=len(ext), faixa=sm.max()-sm.min(), maior=max(amp) if amp else 0, dur=len(sm)*0.005)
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
                r=ondas(sig[p0:p1])
                if r: res.setdefault((nome,tag),[]).append((k,r))
            i=s.find(pad,i+1)
for nome in sorted({k[0] for k in res},key=lambda z:(z.endswith("*"),z)):
    for tag in ["modelo","app"]:
        rs=[r for _,r in res.get((nome,tag),[])]
        if not rs: continue
        print(f"{nome:10s} {tag:6s} picos+vales {np.mean([r['n'] for r in rs]):.1f}  faixa {np.mean([r['faixa'] for r in rs]):4.1f}st  maior oscilação {np.mean([r['maior'] for r in rs]):4.1f}st  dur {np.mean([r['dur'] for r in rs]):.2f}s  n={len(rs)}  por frase: "+" ".join(f"{k}:{r['n']}/{r['faixa']:.0f}" for k,r in res[(nome,tag)]))
