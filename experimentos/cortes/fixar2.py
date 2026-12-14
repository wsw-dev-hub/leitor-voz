# fixar: qualidade da vogal extra (F1/F2) com o apoio atual, e se o k continua audível sem o apoio
# (fechamento silencioso seguido de explosão antes do s).
import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, tamanho
SR=24000; P=("am_michael",0.4,1.15,0.99); N=lambda s: unicodedata.normalize("NFD",s)
CTX=["ɛ prˌesˈizʊ {X} u ol˭jˈar.","{X} a pˌostˈuɾæ ˌezˈiʒi ˌatAŋsˈɐ̃ʊ̃.","vosˌe prˌesˈizæ {X} ʊs pˈasʊs."]
for fon in ["fikysˈaɾ","fiksˈaɾ"]:
    for c in CTX:
        w,sp,_=tamanho.sint(N(c.replace("{X}",fon)),None,*P); toks=[q for q,_,_ in sp]
        i="".join(toks).find(N(fon)); jk=i+toks[i:].index("k"); js=i+toks[i:].index("s")
        a=sp[jk][1]-960; b=sp[js][2]-960
        s=parselmouth.Sound(w[a:b],SR); pt=s.to_pitch_ac(time_step=0.005,pitch_floor=60,pitch_ceiling=400); f=pt.selected_array["frequency"]
        fo=s.to_formant_burg(time_step=0.005,max_number_of_formants=5,maximum_formant=5500)
        vt=[pt.xs()[k] for k in range(len(f)) if f[k]>0]
        fm=f"F1 {np.median([fo.get_value_at_time(1,t) for t in vt]):.0f} F2 {np.median([fo.get_value_at_time(2,t) for t in vt]):.0f}" if vt else "sem vogal"
        e=np.array([np.sqrt(np.mean(w[a+k:a+k+120]**2))+1e-9 for k in range(0,b-a-120,120)]); db=20*np.log10(e/e.max())
        fech=int((db<-30).sum())*5; pico=int(np.argmax(np.diff(db)))*5 if len(db)>1 else -1
        print(f"{fon:10s} vogal entre k e s: {fm:18s} | fechamento silencioso {fech:3d} ms | maior subida de energia (explosão) a {pico} ms, +{np.max(np.diff(db)):.0f} dB")
