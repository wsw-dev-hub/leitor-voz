import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, tamanho, soundfile as sf
SR=24000; P=("am_michael",0.4,1.15,0.99); N=lambda s: unicodedata.normalize("NFD",s)
CTX=[("É preciso fixar o olhar.","ɛ prˌesˈizʊ {X} u ol˭jˈar."),("Fixar a postura exige atenção.","{X} a pˌostˈuɾæ ˌezˈiʒi ˌatAŋsˈɐ̃ʊ̃."),("Você precisa fixar os passos.","vosˌe prˌesˈizæ {X} ʊs pˈasʊs.")]
VAR=[("hoje (apoio curto)","fikysˈaɾ"),("sem o apoio","fiksˈaɾ")]
sil=np.zeros(int(0.6*SR)); partes=[]; t=0.0; linhas=[]
for txt,c in CTX:
    for nome,fon in VAR:
        w,_,_=tamanho.sint(N(c.replace("{X}",fon)),None,*P); w=w/np.max(np.abs(w))*0.8
        linhas.append(f"{t:5.1f}s  {nome:20s}  {txt}   [{fon}]"); partes+= [w,sil]; t+=(len(w)+len(sil))/SR
sf.write("/home/claude/fixar-antes-sem-apoio.wav",np.concatenate(partes),SR)
open("/home/claude/fixar-transcricao.txt","w").write("Amostras de \"fixar\" (mesmo modelo, voz e ajustes da persona Professor de dança)\n\n"+"\n".join(linhas)+"\n")
print("\n".join(linhas))
