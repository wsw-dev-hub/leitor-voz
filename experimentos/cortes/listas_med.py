# Itens de lista × as mesmas palavras em frases comuns, no app (voz Santa, persona padrão).
import sys, json; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, librosa, tamanho
from parselmouth.praat import call
PREF=sys.argv[1] if len(sys.argv)>1 else "app"
SR=24000; H=120; P=("am_michael",0.4,1.15,0.99); D="/home/claude/listas/"
tre=[t["fon"] for t in json.load(open(D+"fon.json"))["trechos"]]
# trechos de cada parágrafo, na ordem do fon.json
par=[[0],[1],[2],[3,4,5,6],[7,8,9,10],[11,12,13,14]]
import unicodedata
PAL={"ʒˌuwɡamˈAŋtʊ":"julgamentos","ˌimpˈuwsʊ":"impulsos","dˌezˈeʒʊ":"desejos","ˌaveɾsˈõjs":"aversões",
     "xˌepˌutasˈɐ̃ʊ̃":"reputação","bˈAŋs":"bens","kˈaɾɡʊ":"cargos","kˈoɾpʊ":"corpo",
     "pˌasiˈAŋsjæ":"paciência","ʤˌisiplˈĩnæ":"disciplina","kˌoɾˈaʒAŋ":"coragem","ˌumiʊdˈaʤi":"humildade"}
PAL={unicodedata.normalize("NFD",k):v for k,v in PAL.items()}
def mfcc(y): return librosa.feature.mfcc(y=y.astype(np.float32),sr=SR,n_mfcc=20,hop_length=H,n_fft=1024)
res={}
for ip,ids in enumerate(par):
    ya,_=sf.read(f"{D}{PREF}-p{ip}.wav")
    partes=[]; janelas=[]; off=0
    for t in ids:
        w,sp,n=tamanho.sint(tre[t],None,*P); s="".join(c for c,_,_ in sp)
        for pad,nome in PAL.items():
            i=s.find(pad)
            if i>=0:
                e=i+len(pad); janelas.append((nome,off+max(0,sp[i][1]-960),off+(sp[e][1] if e<len(sp) else len(w))-960,n))
        partes+= [w, np.zeros(int(0.5*SR))]; off+=len(w)+int(0.5*SR)
    wm=np.concatenate(partes); Mm=mfcc(wm); _,wp=librosa.sequence.dtw(Mm,mfcc(ya)); wp=wp[::-1]; mapa=np.interp(np.arange(Mm.shape[1]),wp[:,0],wp[:,1])
    snd=parselmouth.Sound(ya,SR); pt=snd.to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400); tt=pt.xs(); f=pt.selected_array["frequency"]
    it=snd.to_intensity(minimum_pitch=60,time_step=0.005); I=np.nan_to_num(np.array([it.get_value(x) for x in tt],dtype=float))
    Iref=np.median(I[f>0])
    for nome,a0,b0,n in janelas:
        a=mapa[min(a0//H,len(mapa)-1)]*H/SR; b=mapa[min(b0//H,len(mapa)-1)]*H/SR
        m=(tt>=a)&(tt<b); v=f[m&(f>0)]
        if len(v)<5: continue
        st=12*np.log2(v/100)
        seg=snd.extract_part(from_time=a,to_time=b)
        try: hnr=call(seg.to_harmonicity_cc(0.01,60,0.1,1.0),"Get mean",0,0)
        except Exception: hnr=np.nan
        tipo="lista" if ip<3 else "frase"
        res.setdefault(nome,{})[tipo]=dict(f0=np.median(v),faixa=st.max()-st.min(),pico=v.max(),vol=np.median(I[m&(f>0)])-Iref,dur=(b-a)*1000,hnr=hnr,n=n,fim=np.median(v[-4:]))
print(f"{'palavra':12s} {'':6s} {'F0 med':>6s} {'pico':>5s} {'faixa st':>8s} {'volume dB':>9s} {'dur ms':>6s} {'HNR':>5s} {'fim Hz':>6s} {'sons na frase':>13s}")
agg={"lista":[],"frase":[]}
for nome,d in res.items():
    for tipo in ["lista","frase"]:
        if tipo in d:
            r=d[tipo]; agg[tipo].append(r)
            print(f"{nome:12s} {tipo:6s} {r['f0']:6.0f} {r['pico']:5.0f} {r['faixa']:8.1f} {r['vol']:+9.1f} {r['dur']:6.0f} {r['hnr']:5.1f} {r['fim']:6.0f} {r['n']:13d}")
for tipo,rs in agg.items():
    m=lambda q: np.nanmean([r[q] for r in rs])
    print(f"MÉDIA {tipo:6s} F0 {m('f0'):.0f} Hz  pico {m('pico'):.0f}  faixa {m('faixa'):.1f} st  volume {m('vol'):+.1f} dB  duração {m('dur'):.0f} ms  HNR {m('hnr'):.1f}  fim {m('fim'):.0f} Hz")
