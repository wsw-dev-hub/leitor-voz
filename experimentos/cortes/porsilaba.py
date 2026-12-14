# Tom por símbolo dentro da palavra (mediana), nas etapas do caminho de frases curtas.
import sys, json, unicodedata; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, tipos
SR=24000; D=sys.argv[1]
N=lambda s: unicodedata.normalize("NFD",s)
casos=[c for c in json.load(open(D+"dump/casos.json")) if not c["f"].endswith("ˑ")]
app,_=sf.read(D+"app.wav"); seg=tipos.segmentos(app)
txt=[N(t["fon"]).rstrip("ˑ") for t in json.load(open(D+"fon.json"))["trechos"]]
def tr(y):
    p=parselmouth.Sound(y,SR).to_pitch_ac(time_step=0.005,pitch_floor=50,pitch_ceiling=400); return p.xs(),p.selected_array["frequency"]
for pal in sys.argv[2:]:
    pal=N(pal)
    for c in casos:
        s="".join(c["tokens"]); i=s.find(pal)
        if i<0: continue
        k=txt.index(N(c["f"]).rstrip("ˑ")) if N(c["f"]).rstrip("ˑ") in txt else None
        print(c["f"])
        sinais=[("sozinha",sf.read(f"{D}dump/f{c['k']}.wav")[0],c["inicioF"],0),("contexto",sf.read(f"{D}dump/x{c['k']}.wav")[0],c["inicioX"],0)]
        if k is not None:
            a,b=seg[k]; ya=app[a:b]; x=sinais[1][1]; n=min(len(x),len(ya),36000)
            cc=np.correlate(ya[:n],x[:n],"full"); lag=int(np.argmax(cc))-(n-1); sinais.append(("app",ya,c["inicioX"],lag))
        ini0=max(0,i-2); fim=min(len(c["tokens"]),i+len(pal)+1)
        for tag,y,ini,lag in sinais:
            t,f=tr(y); med=np.median(f[f>0]); linha=[]
            for j in range(ini0,fim):
                t0=(ini[j]-960+lag)/SR; t1=((ini[j+1] if j+1<len(ini) else len(y))-960+lag)/SR; v=f[(t>=t0)&(t<t1)&(f>0)]
                linha.append(f"{c['tokens'][j]}:{np.median(v):.0f}" if len(v) else f"{c['tokens'][j]}:-")
            print(f"   {tag:8s} (mediana {med:.0f})  "+"  ".join(linha))
