import sys, json; sys.path.insert(0, "/home/claude/cortes")
from tamanho import sint
import numpy as np, exp, tipos, parselmouth, soundfile as sf
from parselmouth.praat import call
from scipy.ndimage import uniform_filter1d
SR = 24000
CTX = "ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ. "
VOG = set("aeiouɐɛɔæyʊɪAIOWYQɑ")
def corte_min(w, a, b):
    h = 240; e = [np.sum(w[i:i+h]**2) for i in range(a, b-h, 60)]; return a + int(np.argmin(e))*60 + h//2
def f0(y, step=0.005):
    p = parselmouth.Sound(y, SR).to_pitch_ac(time_step=step, pitch_floor=50, pitch_ceiling=400)
    return p.xs(), p.selected_array["frequency"]
def gerar(ps, modo):
    w0, s0, _ = sint(ps)
    if modo == "atual": return w0, s0
    w1, s1, _ = sint(CTX + ps); c = len([x for x in CTX if x in exp.VOCAB])
    k = corte_min(w1, s1[c-2][1]-720, s1[c-1][1]+480); y = w1[k:]; sp = [(t, a-k, b-k) for t, a, b in s1[c:]]
    if modo == "contexto": return y, sp
    # transfere o contorno de tom da frase sozinha, token a token
    tx, fy = f0(y); t0x, f00 = f0(w0)
    def mapa(t):
        n = t*SR
        for (tok, a, b), (_, a0, b0) in zip(sp, s0):
            if a <= n < b: return (a0 + (n-a)/(b-a)*(b0-a0))/SR if b > a else a0/SR
        return np.nan
    alvo = np.array([np.interp(mapa(t), t0x, np.where(f00 > 0, f00, np.nan)) if mapa(t) == mapa(t) else np.nan for t in tx])
    ok = (fy > 0) & np.isfinite(alvo) & (alvo > 0)
    d = np.full(len(tx), np.nan); d[ok] = 12*np.log2(alvo[ok]/fy[ok])
    idx = np.arange(len(d)); v = np.isfinite(d)
    if v.sum() < 3: return y, sp
    d = np.interp(idx, idx[v], d[v]); d = uniform_filter1d(d, 11)   # ±25 ms
    DESL.append(np.abs(d[fy > 0]))
    snd = parselmouth.Sound(y, SR); man = call(snd, "To Manipulation", 0.005, 50, 400)
    pt = call(man, "Extract pitch tier"); call(pt, "Remove points between", 0, len(y)/SR)
    for t, f, dd in zip(tx, fy, d):
        if f > 0: call(pt, "Add point", t, f*2**(dd/12))
    call([pt, man], "Replace pitch tier"); z = call(man, "Get resynthesis (overlap-add)")
    return z.values[0], sp
FR = ["ˈeʊ sˈA.", "ˌeli ʃe‌ɪ̆ɡˈow.", "nˌɐ̃ʊ̃ vˈow.", "eʊ nˌɐ̃ʊ̃ sˈA.", "ˈisʊ ɛ vˌeɾdˈaʤi.", "ˈeʊ vˈow kˌoŋ vosˈe ˌamaɲˈɐ̃ ʤi maɲˈɐ̃.", "a xˌeuniˈɐ̃ʊ̃ foɪ kˌɐ̃nsˌelˈada ˈoŋtAŋ ˌaː tˈaɾʤi.", "ˌeli nˌɐ̃ʊ̃ ʃe‌ɪ̆ɡˈow a tˈAmpʊ pˌaɾæ a xˌeuniˈɐ̃ʊ̃."]
DESL = []
if __name__ == "__main__":
    todos = {}
    for modo in ["atual", "contexto", "transferido"]:
        pos = []; fim = []; aud = []
        for ps in FR:
            y, sp = gerar(ps, modo); seg = tipos.segmentos(y, gap=0.3); a, b = seg[0][0], seg[-1][1]
            m = tipos.medir(y[a:b]); pos.append(m["pico"]); fim.append(m["fim"]); aud += [y[a:b], np.zeros(7200)]
        sf.write(f"/home/claude/tamanho/transfere-{modo}.wav", np.concatenate(aud), SR)
        print(f"{modo:12s} pico: " + " ".join(f"{p:4.0%}" for p in pos) + f" | média {np.mean(pos):4.0%} | fim {np.mean(fim):+5.1f} st")
    a = np.concatenate(DESL); print("deslocamento |st| nos quadros com voz: mediana", np.median(a).round(2), "p90", np.percentile(a, 90).round(2), "máx", a.max().round(1))
