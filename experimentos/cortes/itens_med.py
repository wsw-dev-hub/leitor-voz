# Itens da lista depois de ":" em cada variante: tom, voz limpa (HNR), volume, fim do último item.
import sys, json, unicodedata; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, librosa, tamanho
from parselmouth.praat import call
SR=24000; H=120; P=("am_michael",0.4,1.15,0.99); D="/home/claude/itens/"
def mfcc(y): return librosa.feature.mfcc(y=y.astype(np.float32),sr=SR,n_mfcc=20,hop_length=H,n_fft=1024)
def toks(x): return "".join(c for c in unicodedata.normalize("NFD",x) if c in tamanho.exp.VOCAB)
for v in sys.argv[1:]:
    tre=[t["fon"] for t in json.load(open(f"{D}fon-{v}.json"))["trechos"]]
    ya,_=sf.read(f"{D}{v}.wav")
    partes=[]; jan=[]; off=0
    for ps in tre:
        w,sp,n=tamanho.sint(ps,None,*P); s="".join(c for c,_,_ in sp)
        lista=ps.split(":")[-1].strip().rstrip(".")
        itens=[x.strip() for x in lista.split(",")]
        ult=itens[-1].split(" i "); itens=itens[:-1]+[" i ".join(ult[:-1]) if len(ult)>2 else ult[0], ult[-1]] if len(ult)>=2 else itens
        pos=s.find(toks(ps.split(":")[0]))+len(toks(ps.split(":")[0]))
        for it in itens:
            t=toks(it); i=s.find(t,pos); e=i+len(t); pos=e
            jan.append((it, off+max(0,sp[i][1]-960), off+(sp[e][1] if e<len(sp) else len(w))-960))
        partes+=[w,np.zeros(int(0.5*SR))]; off+=len(w)+int(0.5*SR)
    wm=np.concatenate(partes); Mm=mfcc(wm); _,wp=librosa.sequence.dtw(Mm,mfcc(ya)); wp=wp[::-1]; mapa=np.interp(np.arange(Mm.shape[1]),wp[:,0],wp[:,1])
    snd=parselmouth.Sound(ya,SR); pt=snd.to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400); tt=pt.xs(); f=pt.selected_array["frequency"]
    it_=snd.to_intensity(minimum_pitch=60,time_step=0.005); I=np.nan_to_num(np.array([it_.get_value(x) for x in tt],dtype=float)); Iref=np.median(I[f>0])
    print("==",v); meds=[]
    for nome,a0,b0 in jan:
        a=mapa[min(a0//H,len(mapa)-1)]*H/SR; b=mapa[min(b0//H,len(mapa)-1)]*H/SR; m=(tt>=a)&(tt<b); vv=f[m&(f>0)]
        try: hnr=call(snd.extract_part(from_time=a,to_time=b).to_harmonicity_cc(0.01,60,0.1,1.0),"Get mean",0,0)
        except Exception: hnr=np.nan
        rang=np.sum(m&(I>Iref-25)&((f==0)|(f<85)))*5
        meds.append(np.median(vv)); print(f"   {nome:22s} {a:5.2f}–{b:5.2f}s  tom {np.median(vv):3.0f} Hz  HNR {hnr:4.1f}  volume {np.median(I[m&(f>0)])-Iref:+.1f} dB  fim {np.median(vv[-5:]):3.0f} Hz  rangido/surdo {rang:3.0f} ms")
    st=12*np.log2(np.array(meds)/np.median(meds)); print(f"   variação entre itens {np.std(st):.2f} st, maior {np.max(np.abs(st)):.1f} st")
