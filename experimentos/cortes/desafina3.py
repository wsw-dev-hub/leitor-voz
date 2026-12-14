import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, tamanho
from scipy.ndimage import uniform_filter1d
SR=24000; P=("am_michael",0.4,1.15,0.99)
def medir(ps, alvo):
    w,sp,n=tamanho.sint(ps,None,*P); toks=[c for c,_,_ in sp]
    s="".join(toks); i=s.find(alvo); a,b=i,i+len(alvo)-1
    c0,c1=sp[a][1],sp[b][2]
    # o som sai ~1 token antes: janela da palavra deslocada meio token para trás
    d=int(0.04*SR); c0=max(0,c0-d); c1=max(c0+1,c1-d)
    snd=parselmouth.Sound(w[c0:c1],SR)
    f=snd.to_pitch_ac(time_step=0.0025,pitch_floor=50,pitch_ceiling=400).selected_array["frequency"]
    v=f[f>0]; st=12*np.log2(v/100)
    j=[abs(12*np.log2(y/x)) for x,y in zip(f[:-1],f[1:]) if x>0 and y>0]
    tr=np.std(st-uniform_filter1d(st,9)) if len(st)>10 else np.nan
    fo=snd.to_formant_burg(time_step=0.005,max_number_of_formants=5,maximum_formant=5000)
    return dict(f0=f"{v.min():.0f}-{v.max():.0f}", faixa=round(st.max()-st.min(),1), saltos=sum(x>1 for x in j), maior=round(max(j),1) if j else 0, tremor=round(tr,2))
casos={
 "prudência":[("prudˈAŋsjæ","A + ŋ (atual, 'prudêincia')"),("prudˈeŋsjæ","e + ŋ"),("prudˈẽsjæ","ẽ"),("prudˈeɪ̆ŋsjæ","e+ɪ curto+ŋ")],
 "treinar":[("trAnˈaɾ","A (atual)"),("trejnˈaɾ","e + j"),("trenˈaɾ","e")],
 "técnica":[("tˈɛkynikæ","y curto (atual)"),("tˈɛkinikæ","i"),("tˈɛknikæ","sem apoio")],
}
frases={
 "prudência":["a prˌu{X} ɛ ˌumæ vˌiɾtˈuʤi.","ˌeli aʒˈiʊ koŋ prˌu{X}.","trAnˈaɾ ˌezˈiʒi tˈɛkynikæ i prˌu{X}."],
 "treinar":["ɛ prˌesˈizʊ {X}.","trAnˈaɾ ˌezˈiʒi tˈɛkynikæ i prˌudˈAŋsjæ.".replace("trAnˈaɾ","{X}"),"vosˌe vI {X}?"],
 "técnica":["a {X} ˌezˈiʒi prˈaʧikæ.","ˌeli dˌomˈĩnæ a {X}."],
}
for pal,alts in casos.items():
    print("==",pal)
    for fon,nome in alts:
        alvo=fon.replace("prud","ud") if pal=="prudência" else fon
        rs=[]
        for fr in frases[pal]:
            ps=fr.replace("{X}",fon if pal!="prudência" else fon[4:] if False else fon.replace("prud","dˈ"[0:0]+"d",1)) if False else fr.replace("{X}", fon if pal!="prudência" else fon[3:])
            try: rs.append(medir(ps, fon if pal!="prudência" else fon[3:]))
            except Exception as e: rs.append(str(e)[:40])
        print(f"  {nome:28s}", " | ".join(f"faixa {r['faixa']}st saltos {r['saltos']} maior {r['maior']} tremor {r['tremor']}" if isinstance(r,dict) else r for r in rs))
