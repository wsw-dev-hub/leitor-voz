import sys, json; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, parselmouth, librosa
from tipos import segmentos, medir
SR = 24000
fr = json.load(open("/home/claude/epicteto/frases.json"))
VOG = set("aeiouɐɛɔæyʊɪAIOWYQɑ")
def feats(y, ps):
    snd = parselmouth.Sound(y, SR); p = snd.to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=400); f = p.selected_array["frequency"]; v = f[f > 0]
    stv = 12*np.log2(v/100); m = medir(y)
    sil = sum(1 for i, c in enumerate(ps) if c in VOG and (i == 0 or ps[i-1] not in VOG))
    mf = librosa.feature.mfcc(y=y.astype(np.float32), sr=SR, n_mfcc=20, n_fft=1024, hop_length=240)[1:]
    vz = librosa.feature.rms(y=y.astype(np.float32), frame_length=1024, hop_length=240)[0] > 0.01
    hnr = snd.to_harmonicity_cc(0.01, 60, 0.1, 1.0).values; hnr = hnr[hnr > -100].mean()
    Y = np.abs(np.fft.rfft(y))**2; fq = np.fft.rfftfreq(len(y), 1/SR); tilt = 10*np.log10(Y[(fq > 1000) & (fq < 4000)].sum()/Y[fq < 1000].sum())
    # inclinação da melodia (declinação): reta em semitons por segundo
    t = np.nonzero(f > 0)[0]*0.01; incl = np.polyfit(t, stv, 1)[0]
    # pico médio das tônicas: percentil 90
    return dict(f0=np.median(v), p10=np.percentile(stv, 10), p90=np.percentile(stv, 90), faixa=m["faixa"], incl=incl, taxa=sil/m["dur"],
                rms=20*np.log10(np.sqrt(np.mean(y**2))), hnr=hnr, tilt=tilt, mfcc=mf[:, vz[:mf.shape[1]]].mean(1))
for arq in sys.argv[1:]:
    x, _ = sf.read(arq); x = x.astype(np.float64); s = segmentos(x, gap=0.35)
    F = [feats(x[a:b], f["ps"]) for (a, b), f in zip(s, fr)]
    print(arq.split("/")[-1])
    print(f"   {'frase':6s} {'tom med':>8s} {'p10–p90 (st)':>13s} {'faixa':>6s} {'declinação':>11s} {'síl/s':>6s} {'volume':>7s} {'HNR':>5s} {'agudos':>7s}")
    for i, g in enumerate(F):
        print(f"   {i+1:<6d} {g['f0']:6.0f} Hz {g['p10']:5.1f}–{g['p90']:5.1f} {g['faixa']:6.1f} {g['incl']:+8.1f} st/s {g['taxa']:6.1f} {g['rms']:6.1f} {g['hnr']:5.1f} {g['tilt']:+6.1f}")
    print("   timbre (distância MFCC entre frases vizinhas):", " ".join(f"{i+1}-{i+2}: {np.linalg.norm(F[i]['mfcc']-F[i+1]['mfcc']):.1f}" for i in range(len(F)-1)))
