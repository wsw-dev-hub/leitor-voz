# Voz rangida (creak) no fim da palavra: tempo com som forte (intensidade > máx−25 dB) mas tom < 90 Hz
# ou sem tom medido (pulsos irregulares), depois do último trecho de voz normal.
import sys, json; sys.path.insert(0,"/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, tipos
SR=24000; D="/home/claude/tremor/"
txt=[l for l in open(D+"texto.txt").read().split("\n") if l.strip()]
def rangido(y):
    snd=parselmouth.Sound(y,SR); p=snd.to_pitch_ac(time_step=0.005,pitch_floor=40,pitch_ceiling=400)
    t=p.xs(); f=p.selected_array["frequency"]; it=snd.to_intensity(minimum_pitch=60,time_step=0.005)
    I=np.nan_to_num(np.array([it.get_value(x) for x in t],dtype=float))
    forte=I>I.max()-25
    ok=(f>=90)&forte
    last=np.nonzero(ok)[0][-1] if ok.any() else 0
    cauda=forte[last+1:]; fc=f[last+1:]
    r=np.sum(cauda & ((fc<90)))*5   # ms com voz rangida medida
    s=np.sum(cauda & (fc==0))*5      # ms forte sem tom (pulsos irregulares ou consoante surda)
    return r,s,f[last] if ok.any() else 0
for v in sys.argv[1:]:
    x,_=sf.read(v); seg=tipos.segmentos(x)
    print(v)
    for k,(a,b) in enumerate(seg):
        r,s,fl=rangido(x[a:b]); print(f"   {txt[k][:60]:60s} rangido {r:4.0f} ms  forte-sem-tom {s:4.0f} ms  último tom normal {fl:.0f} Hz")
