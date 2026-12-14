import sys, json; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, librosa, tipos, tamanho
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
SR=24000; P=("am_michael",0.4,1.15,0.99); H=120; D="/home/claude/tremor/"
fon=[t["fon"] for t in json.load(open(D+"fon.json"))["trechos"]]
app,_=sf.read(D+"app.wav"); seg=tipos.segmentos(app)
pedidos=[(6,"prˌudˈAŋsjæ","prudência"),(2,"dˌominˈaɾ","dominar"),(5,"dˌominˈar","dominar."),(1,"aɾtezˈɐ̃ʊ̃","artesão"),(2,"tˈɛkynikæ","técnica"),(9,"vˌiɾtˈuʤi","virtude (controle)"),(0,"kˈWmæ","calma (controle)"),(10,"trˌabˈal","trabalha (controle)")]
def mfcc(y): return librosa.feature.mfcc(y=y.astype(np.float32),sr=SR,n_mfcc=20,hop_length=H,n_fft=1024)
fig,axs=plt.subplots(len(pedidos),1,figsize=(9,2.3*len(pedidos)))
for ax,(k,pad,nome) in zip(axs,pedidos):
    ps=fon[k]; w,sp,n=tamanho.sint(ps,None,*P); g=tipos.segmentos(w,gap=0.3); off=g[0][0]; wm=w[off:g[-1][1]]
    s="".join(c for c,_,_ in sp); i=s.find(pad)
    a0=max(0,sp[i][1]-off-960-1200); b0=(sp[i+len(pad)][1] if i+len(pad)<len(sp) else len(w))-off-960+1200
    a,b=seg[k]; ya=app[a:b]; Mm=mfcc(wm); _,wp=librosa.sequence.dtw(Mm,mfcc(ya)); wp=wp[::-1]; mapa=np.interp(np.arange(Mm.shape[1]),wp[:,0],wp[:,1])
    p0=int(mapa[min(a0//H,len(mapa)-1)]*H); p1=int(mapa[min(b0//H,len(mapa)-1)]*H)
    if p1-p0<2400: r=len(ya)/len(wm); p0,p1=int(a0*r),int(b0*r)
    print(nome,a0,b0,p0,p1,len(wm),len(ya)); y=ya[p0:p1]
    S=librosa.amplitude_to_db(np.abs(librosa.stft(y.astype(np.float32),n_fft=2048,hop_length=60)),ref=np.max)
    t=np.arange(S.shape[1])*60/SR; fr=np.fft.rfftfreq(2048,1/SR)
    ax.pcolormesh(t,fr[fr<1500],S[fr<1500],vmin=-60,cmap="magma",shading="auto")
    pt=parselmouth.Sound(y,SR).to_pitch_ac(time_step=0.0025,pitch_floor=50,pitch_ceiling=400); f=pt.selected_array["frequency"]; f[f==0]=np.nan
    for h in (1,2,3): ax.plot(pt.xs(),f*h,"c",lw=0.6)
    I=parselmouth.Sound(y,SR).to_intensity(minimum_pitch=80,time_step=0.0025); ax2=ax.twinx(); ax2.plot(I.xs(),I.values[0],"w",lw=0.8); ax2.set_yticks([])
    ax.set_title(f"{nome}  —  {ps}",fontsize=8); ax.set_ylabel("Hz",fontsize=7)
plt.tight_layout(); plt.savefig(D+"espectros.png",dpi=90)
