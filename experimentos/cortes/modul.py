# Espectro de modulação do volume (envelope) e do tom numa janela: energia em 4–12 Hz (tremor lento)
# e 15–40 Hz (vibração rápida, como um r vibrante), relativa à energia total de modulação 1–60 Hz.
import numpy as np, parselmouth
from scipy.signal import hilbert, butter, sosfiltfilt
SR=24000
def envelope(y):
    e=np.abs(hilbert(y)); sos=butter(4,80,fs=SR,output="sos"); e=sosfiltfilt(sos,e)
    return np.maximum(e[::60],1e-6)  # 400 Hz
def bandas(sig, fs):
    sig=sig-np.mean(sig); n=max(len(sig),256); X=np.abs(np.fft.rfft(sig*np.hanning(len(sig)),n=4*n))**2; fr=np.fft.rfftfreq(4*n,1/fs)
    tot=X[(fr>=1)&(fr<=60)].sum()+1e-12
    return X[(fr>=4)&(fr<12)].sum()/tot, X[(fr>=15)&(fr<=40)].sum()/tot, fr[(fr>=4)&(fr<=60)][np.argmax(X[(fr>=4)&(fr<=60)])]
def modul(y):
    e=20*np.log10(envelope(y)); m=e>e.max()-30
    v=bandas(np.where(m,e,e.max()-30),400)
    return dict(vol_lento=v[0],vol_rapido=v[1],vol_pico=v[2])
