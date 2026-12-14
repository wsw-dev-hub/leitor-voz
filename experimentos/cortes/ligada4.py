import sys; sys.path.insert(0, "/home/claude/cortes")
from ligada2 import sint, SR
import numpy as np, parselmouth, exp
from ligada2 import sint, SR
def final(ps, alvo, doador="am_michael"):
    w, sp = sint(ps, doador); toks = [c for c, _, _ in sp]; s = "".join(toks)
    base = "".join(c for c in alvo if c in exp.VOCAB); j = s.index(base) + len(base) - 1
    while toks[j] not in "aæɐ": j -= 1
    a = sp[j-1][1]; b = len(w)
    snd = parselmouth.Sound(w.astype(np.float64), SR)
    # energia abaixo de 2,5 kHz (vogal) por quadro de 5 ms
    from scipy.signal import butter, sosfiltfilt
    lo = sosfiltfilt(butter(4, [80, 2500], "bandpass", fs=SR, output="sos"), w.astype(np.float64))
    h = 120; e = np.array([10*np.log10(np.mean(lo[i:i+h]**2)+1e-12) for i in range(0, len(lo)-h, h)])
    ref = e.max(); i0, i1 = a//h, b//h
    seg = [k for k in range(i0, min(i1, len(e))) if e[k] > ref - 30]
    # pula a oclusão do d/t: começa no primeiro quadro forte depois do mínimo
    if not seg: return 0, np.nan
    kmin = i0 + int(np.argmin(e[i0:i0+max(2, (sp[j][1]-a)//h + 2)]))
    seg = [k for k in seg if k > kmin]
    if not seg: return 0, np.nan
    fo = snd.to_formant_burg(time_step=0.0025, max_number_of_formants=5, maximum_formant=5000)
    ts = [(k*h + h/2)/SR for k in seg]; ts = ts[len(ts)//5: 4*len(ts)//5 + 1]
    return len(seg)*h/SR*1000, np.nanmedian([fo.get_value_at_time(1, t) for t in ts])
if __name__ == "__main__":
  pass
CTX0 = ["a lˈuɪz estˌa {}.", "ˈele kontˈow ˈa vˈida {}.", "ˈisʊ ɛ {}."]
if __name__ == '__main__':
    for raiz in ["lˌiɡˈad", "kˌurtˈid", "ʃˌeɡˈad", "tˌomˈad", "nˈad", "lˈat"]:
        for fim in ["æ", "a", "aˑ"]:
            r = [final(c.format(raiz + fim), raiz + fim) for c in CTX0]
            print(f"{raiz+fim:12s}" + "".join(f" | {d:4.0f}ms F1 {f:4.0f}" for d, f in r))
