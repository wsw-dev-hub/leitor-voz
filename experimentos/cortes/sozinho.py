# Qualidade da 1ª vogal de "sozinho" (F1/F2 no meio da vogal) em variantes de fonema, no modelo puro,
# comparada com vogais de referência do próprio modelo: ô de "todos", ó de "só", u de "tudo".
import sys, unicodedata; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, parselmouth, tamanho
SR=24000; P=("am_michael",0.4,1.15,0.99); N=lambda s: unicodedata.normalize("NFD",s)
def formantes(w, a, b):
    s=parselmouth.Sound(w[max(0,a):b],SR); fo=s.to_formant_burg(time_step=0.005,max_number_of_formants=5,maximum_formant=5000)
    t=fo.xs(); m=len(t)//2; sel=t[max(0,m-2):m+3]
    f1=np.nanmedian([fo.get_value_at_time(1,x) for x in sel]); f2=np.nanmedian([fo.get_value_at_time(2,x) for x in sel])
    return f1,f2
def vogal(ps, alvo, k_vogal):
    """alvo: trecho de fonemas; k_vogal: índice (dentro do alvo) do símbolo da vogal"""
    ps=N(ps); alvo=N(alvo)
    w,sp,n=tamanho.sint(ps,None,*P); s="".join(c for c,_,_ in sp); i=s.find("".join(c for c in alvo if c in tamanho.exp.VOCAB))
    j=i+k_vogal
    # a vogal soa adiantada ~1 símbolo: janela do início do símbolo anterior ao fim do símbolo da vogal, menos 40 ms
    a=sp[j-1][1]-960; b=sp[j][2]-960
    return formantes(w,a,b)
CTX=["ˌeli prˌefˈɛɾi fikˈar {X}.","{X}, niŋɡˈAŋ ˌaprˈAŋʤi.","vosˌe estˌa {X}?","ˌeli vˈiv {X} nˈesæ kˈazæ."]
VAR=[("sˌozˈĩɲʊ","sˌo (atual)",2),("sozˈĩɲʊ","so sem acento",1),("sˌɔzˈĩɲʊ","sˌɔ (ó aberto)",2),("sɔzˈĩɲʊ","sɔ sem acento",1),("sˈɔzˈĩɲʊ","sˈɔ acento forte",2),("sˌuzˈĩɲʊ","sˌu (u, referência)",2)]
for fon,nome,kv in VAR:
    r=[vogal(c.replace("{X}",fon),fon,kv) for c in CTX]
    print(f"{nome:22s} F1 {np.mean([x[0] for x in r]):4.0f} Hz  F2 {np.mean([x[1] for x in r]):5.0f} Hz   ("+", ".join(f"{a:.0f}/{b:.0f}" for a,b in r)+")")
for ps,alvo,kv,nome in [("ˌeli fˈoj tˈodʊz ʊz ʤˈiæs.","tˈodʊz",2,"ô de 'todos'"),("ˌeli fikˈow sˈɔ.","sˈɔ",2,"ó de 'só'"),("ˌeli fˈes tˈudʊ.","tˈudʊ",2,"u de 'tudo'"),("u kˈoɾpʊ ɛ bˈoŋ.","kˈoɾpʊ",2,"ô de 'corpo'")]:
    f1,f2=vogal(ps,alvo,kv); print(f"{nome:22s} F1 {f1:4.0f} Hz  F2 {f2:5.0f} Hz")
