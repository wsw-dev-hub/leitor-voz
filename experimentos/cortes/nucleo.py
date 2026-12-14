# Núcleo vocálico mais longo da palavra: oscilação do tom (resíduo de uma parábola), extremos por 100 ms,
# jitter/shimmer/HNR só no núcleo, subharmônicos (voz dupla: energia em F0/2).
import numpy as np, parselmouth
from parselmouth.praat import call
SR=24000
def nucleo(y):
    snd=parselmouth.Sound(y.astype(np.float64),SR)
    p=snd.to_pitch_ac(time_step=0.0025,pitch_floor=60,pitch_ceiling=400); f=p.selected_array["frequency"]; t=p.xs()
    it=snd.to_intensity(minimum_pitch=80,time_step=0.0025); I=np.nan_to_num(np.array([it.get_value(x) for x in t],dtype=float),nan=0.0)
    best=(0,0); k=0
    while k<len(f):
        if f[k]>0 and I[k]>I.max()-15:
            e=k
            while e<len(f) and f[e]>0 and I[e]>I.max()-15: e+=1
            if e-k>best[1]-best[0]: best=(k,e)
            k=e
        else: k+=1
    a,b=best
    if b-a<12: return None
    st=12*np.log2(f[a:b]/100); x=np.arange(len(st)); r=st-np.polyval(np.polyfit(x,st,2),x)
    d=np.diff(np.sign(np.diff(r))); ext=np.sum(d!=0)/((b-a)*0.0025/0.1)
    seg=snd.extract_part(from_time=t[a],to_time=t[b-1])
    try:
        pp=call(seg,"To PointProcess (periodic, cc)",60,400)
        jit=call(pp,"Get jitter (local)",0,0,0.0001,0.02,1.3)*100; shim=call([seg,pp],"Get shimmer (local)",0,0,0.0001,0.02,1.3,1.6)*100
    except Exception: jit=shim=np.nan
    try: hnr=call(seg.to_harmonicity_cc(0.01,60,0.1,1.0),"Get mean",0,0)
    except Exception: hnr=np.nan
    # subharmônico: energia na metade de F0 relativa a F0
    yy=y[int(t[a]*SR):int(t[b-1]*SR)]; F=np.median(f[a:b])
    X=np.abs(np.fft.rfft(yy*np.hanning(len(yy)),n=8192)); fr=np.fft.rfftfreq(8192,1/SR)
    pk=lambda c: X[(fr>c*0.9)&(fr<c*1.1)].max()
    sub=20*np.log10(pk(F/2)/pk(F)+1e-9)
    return dict(dur=(b-a)*2.5, f0=F, osc=float(np.sqrt(np.mean(r**2))), ext=ext, jit=jit, shim=shim, hnr=hnr, sub=sub)
