import numpy as np, soundfile as sf
D="/home/claude/fixar/"; fr=open(D+"frases.txt").read().splitlines(); SR=24000
sil=np.zeros(int(0.6*SR)); partes=[]; t=0.0; L=[]
for i,f in enumerate(fr,1):
    for tag,nome in (("antes","antes"),("depois","depois")):
        x,sr=sf.read(f"{D}{tag}/f{i}.wav"); assert sr==SR
        L.append(f"{t:5.1f}s  {nome:7s} {f}"); partes+=[x,sil]; t+=(len(x)+len(sil))/SR
sf.write("/home/claude/fixar-app-antes-depois.wav",np.concatenate(partes),SR)
open("/home/claude/fixar-app-transcricao.txt","w").write('"fixar" e outras palavras com x de "ks", gravadas no app (persona Professor de dança), antes e depois da correção\n\n'+"\n".join(L)+"\n")
print("\n".join(L))
