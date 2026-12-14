import sys, numpy as np, soundfile as sf, parselmouth
SR = 24000
def segmentos(x, gap=0.5):
    h = int(SR*0.01); e = np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0, len(x)-h, h)])
    fala = e > e.max()*10**(-45/20); seg = []; ini = None; sil = 0
    for i, f in enumerate(fala):
        if f:
            if ini is None: ini = i
            sil = 0; fim = i
        elif ini is not None:
            sil += 1
            if sil > gap*100: seg.append((ini*h, (fim+1)*h)); ini = None
    if ini is not None: seg.append((ini*h, (fim+1)*h))
    return seg
def medir(y):
    p = parselmouth.Sound(y, SR).to_pitch_ac(time_step=0.01, pitch_floor=55, pitch_ceiling=400, voicing_threshold=0.45, octave_jump_cost=0.6)
    f = p.selected_array["frequency"]
    from scipy.signal import medfilt
    f = np.where(f > 0, medfilt(f, 5), 0); vz = np.nonzero(f > 0)[0]
    s = 12*np.log2(f[vz]/100); med = np.median(s); L = vz[-1]-vz[0]+1; rel = (vz-vz[0])/L
    from scipy.ndimage import uniform_filter1d
    k = np.argmax(uniform_filter1d(s, 5))
    ini = np.percentile(s[rel < 0.4], 90) - med if (rel < 0.4).any() else np.nan
    nuc = np.percentile(s[rel >= 0.6], 90) - med if (rel >= 0.6).any() else np.nan
    fim = np.median(s[rel >= 0.88]) - med
    return dict(dur=len(y)/SR, pico=rel[k], ini=ini, nuc=nuc, fim=fim, faixa=np.percentile(s,95)-np.percentile(s,5), hz=np.median(f[vz]))
if __name__ == "__main__":
    linhas = [l.rstrip("\n").split("\t") for l in open("/home/claude/tipos/frases.tsv")]
    for arq in sys.argv[1:]:
        x, sr = sf.read(arq); x = (x if x.ndim == 1 else x.mean(1)).astype(np.float64)
        seg = segmentos(x); print(arq, "segmentos", len(seg), "esperados", len(linhas))
        if len(seg) != len(linhas): continue
        for (t, tam, fr), (a, b) in zip(linhas, seg):
            m = medir(x[a:b])
            print(f"{t:17s}{tam:6s} pico {m['pico']:4.0%} | início {m['ini']:+5.1f} | núcleo {m['nuc']:+5.1f} | fim {m['fim']:+6.1f} | faixa {m['faixa']:4.1f} | {m['dur']:4.1f}s | {fr[:46]}")
