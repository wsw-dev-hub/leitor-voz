import sys, json; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, tamanho, tipos, librosa
from scipy.ndimage import uniform_filter1d
SR=24000; P=("am_michael",0.4,1.15,0.99); H=120  # 5 ms
d=json.load(open("/home/claude/desafina/fonemas.json"))
ALVOS={"trAn":"treinar","udˈAŋsjæ":"prudência","tˈɛkynikæ":"técnica"}
def f0(y):
    p=parselmouth.Sound(y,SR).to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400)
    return p.xs(), p.selected_array["frequency"]
def mfcc(y): return librosa.feature.mfcc(y=y.astype(np.float32),sr=SR,n_mfcc=20,hop_length=H,n_fft=1024)
def met(t,f,t0,t1):
    m=(t>=t0)&(t<t1); g=f[m]
    j=[12*np.log2(b/a) for a,b in zip(g[:-1],g[1:]) if a>0 and b>0]
    v=g[g>0]
    if len(v)<6: return None
    st=12*np.log2(v/100); tr=np.std(st-uniform_filter1d(st,9))
    return dict(faixa=st.max()-st.min(), s1=sum(abs(x)>1 for x in j), maior=max(abs(x) for x in j) if j else 0, tremor=tr, pico=v.max())
vs=sys.argv[1:]; aud={}
for v in vs:
    x,_=sf.read(f"/home/claude/desafina/app-{v}.wav"); aud[v]=(x,tipos.segmentos(x))
res={}
for k,it in enumerate(d):
    w,sp,n=tamanho.sint(it["ps"],None,*P); g=tipos.segmentos(w,gap=0.3); off=g[0][0]; wm=w[off:g[-1][1]]
    s="".join(c for c,_,_ in sp)
    janelas=[]
    for pad,nome in ALVOS.items():
        i=s.find(pad)
        while i>=0:
            a=sp[i][1]-off; b=sp[i+len(pad)-1][2]-off
            # som adiantado ~1 token: recua 40 ms
            janelas.append((nome,max(0,a-960),max(1,b-960))); i=s.find(pad,i+1)
    if not janelas: continue
    Mm=mfcc(wm)
    print(it["f"])
    for v in vs:
        x,seg=aud[v]; a,b=seg[k]; y=x[a:b]
        _,wp=librosa.sequence.dtw(Mm,mfcc(y)); wp=wp[::-1]
        mapa=np.interp(np.arange(Mm.shape[1]), wp[:,0], wp[:,1])
        t,f=f0(y)
        out=[]
        for nome,a0,b0 in janelas:
            t0=mapa[min(a0//H,len(mapa)-1)]*H/SR; t1=mapa[min(b0//H,len(mapa)-1)]*H/SR
            r=met(t,f,t0,t1)
            out.append(f"{nome}: " + (f"faixa {r['faixa']:4.1f}st pico {r['pico']:3.0f}Hz saltos>1st {r['s1']:2d} maior {r['maior']:3.1f} tremor {r['tremor']:.2f}" if r else "-"))
            res.setdefault((nome,v),[]).append(r)
        print(f"   {v:11s}", " || ".join(out))
print("\nMÉDIAS POR PALAVRA (todas as frases)")
for nome in ALVOS.values():
    for v in vs:
        rs=[r for r in res.get((nome,v),[]) if r]
        print(f"  {nome:10s} {v:11s} faixa {np.mean([r['faixa'] for r in rs]):4.1f}st  saltos>1st {np.mean([r['s1'] for r in rs]):4.1f}  maior {np.mean([r['maior'] for r in rs]):3.1f}st  tremor {np.mean([r['tremor'] for r in rs]):.2f}")
