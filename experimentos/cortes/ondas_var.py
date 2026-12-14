import sys; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, tamanho
SR=24000; P=("am_michael",0.4,1.15,0.99)
exec(open("/home/claude/cortes/ondas.py").read().split("def mfcc")[0].split("PAL=")[0].replace('fon=[t["fon"] for t in json.load(open(D+"fon.json"))["trechos"]]',''))
exec("def ondas"+open("/home/claude/cortes/ondas.py").read().split("def ondas")[1].split("def mfcc")[0])
def rodar(titulo, frases, variantes):
    print("==",titulo)
    for fon,nome in variantes:
        rs=[]
        for fr in frases:
            w,sp,n=tamanho.sint(fr.replace("{X}",fon),None,*P); s="".join(c for c,_,_ in sp)
            alvo="".join(c for c in fon if c in tamanho.exp.VOCAB); i=s.find(alvo); e=i+len(alvo)
            a=sp[i][1]-960; b=(sp[e][1] if e<len(sp) else len(w))-960
            r=ondas(w[max(0,a):b]); rs.append(r)
        print(f"  {nome:34s} picos+vales {np.mean([r['n'] for r in rs]):.1f}  faixa {np.mean([r['faixa'] for r in rs]):4.1f}st  maior oscilação {np.mean([r['maior'] for r in rs]):4.1f}st   ", " ".join(str(r['n']) for r in rs))
rodar("artesão",["u {X} trˌabˈaʎæ koŋ kˈWmæ.","ˌeli ɛ ũŋ {X}.","u {X} domˈĩnæ a tˈɛkynikæ.","{X}, vˈeŋ ˈakˈi.","koŋ prudˈAŋsjæ, u {X} ˌaprˈAŋʤi."],
 [("ˌaɾtezˈɐ̃ʊ̃","ˌaɾtezˈɐ̃ʊ̃ (atual)"),("aɾtezˈɐ̃ʊ̃","sem ˌ"),("aɾtezˈɐ̃w̃","sem ˌ, ɐ̃w̃"),("ˌaɾtezˈɐ̃w̃","com ˌ, ɐ̃w̃"),("aɾtezˈɐ̃ʊ̆̃","sem ˌ, ʊ̃ curto")])
rodar("dominar",["ɛ prˌesˈizʊ {X} a tˈɛkynikæ.","ˌeli kˈɛɾ {X}.","kˈAŋ kˈɛɾ {X} ʊ kˈoɾpʊ?","{X} ɛ difˈisiʊ.","ˈeli prˈesizæ {X} ʊ mˈedʊ."],
 [("dˌominˈaɾ","dˌominˈaɾ (atual)"),("dominˈaɾ","sem ˌ")])
rodar("prudência",["a {X} ɛ xˈaɾæ.","a tˈɛkynikæ ˌezˈiʒi {X}.","ˌeli aʒˈiʊ koŋ {X}.","koŋ {X}, u aɾtezˈɐ̃ʊ̃ ˌaprˈAŋʤi.","ˈisʊ ɛ {X}?"],
 [("prˌudˈAŋsjæ","prˌudˈAŋsjæ (atual)"),("prudˈAŋsjæ","sem ˌ"),("prudˈeŋsjæ","sem ˌ, eŋ")])
rodar("técnica",["ɛ prˌesˈizʊ dˌominˈaɾ a {X}.","a {X} ˌezˈiʒi prˌudˈAŋsjæ.","ˌeli domˈĩnæ a {X}.","u ˌaɾtezˈɐ̃ʊ̃ domˈĩnæ a {X} koŋ kˈWmæ."],
 [("tˈɛkynikæ","tˈɛkynikæ (atual)"),("tˈɛkinikæ","i no apoio")])
