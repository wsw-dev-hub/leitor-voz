import sys, unicodedata; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, parselmouth, tamanho
SR=24000; P=("am_michael",0.4,1.15,0.99); N=lambda s: unicodedata.normalize("NFD",s)
CTX=["aʒˈir koŋ {X} ˌezˈiʒi trˈAnʊ.","a {X} ˌAŋsˈĩnæ a aʒˈir.","koŋ {X}, u ˌaɾtezˈɐ̃ʊ̃ ˌaprˈAŋʤi.","ˌeli aʒˈiʊ koŋ {X} tˈodʊz ʊz ʤˈiæs."]
VAR=[("vˌiɾtˈuʤi","virtude (controle)"),("pˌasiˈAŋsjæ","paciência (controle)"),("kˌoɾˈaʒAŋ","coragem (controle)"),("prˌudˈAŋsjæ","A+ŋ (atual, 'êin')"),("prˌudˈẽsjæ","ẽ (ê nasal)"),("prˌudˈeŋsjæ","e+ŋ"),("prˌudˈẽjsjæ","ẽ+j"),("prudˈẽsjæ","ẽ, sem acento secundário")]
for fon,nome in VAR:
    out=[]
    for c in CTX:
        ps=N(c.replace("{X}",fon)); w,sp,n=tamanho.sint(ps,None,*P); toks=[t for t,_,_ in sp]; s="".join(toks)
        alvo="".join(ch for ch in N(fon) if ch in tamanho.exp.VOCAB); i=s.find(alvo); kA=i+alvo.find("ˈ"); kd=kA-1
        p=parselmouth.Sound(w,SR).to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400); t=p.xs(); f=p.selected_array["frequency"]; med=np.median(f[f>0])
        a=(sp[kd-1][1]-960)/SR; b=(sp[min(kA+3,len(sp)-1)][1]-960)/SR; seg=f[(t>=a)&(t<b)]; v=seg[seg>0]
        vale=np.min(v[:max(1,len(v)//2)]); pico=np.max(v)
        st=12*np.log2(v); vel=np.max(np.abs(np.diff(np.convolve(st,np.ones(4)/4,"valid"))))/0.005 if len(st)>6 else 0
        out.append((12*np.log2(pico/vale),12*np.log2(pico/med),vel))
    r=np.array(out); print(f"{nome:28s} subida até o pico {r[:,0].mean():4.1f} st  pico acima da frase {r[:,1].mean():4.1f} st  deslize máx {r[:,2].mean():4.0f} st/s")
