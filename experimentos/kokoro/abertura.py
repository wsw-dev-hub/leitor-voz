# Experimento: abertura das vogais (regras nos fonemas) e timbre (equalização), com medições.
import re, wave, numpy as np
from exp import fonemas, sintetiza, VOCAB, SR

VOG = "aeiouɐɛɔæyʊɪ"
NASAL_SEG = "mnŋ"

def ajustar_vogais(ipa: str, nivel: int) -> str:
    """nivel: -2 bem fechada, -1 fechada, 0 padrão, +1 aberta, +2 bem aberta.
    Mexe só nas vogais ÁTONAS ANTES da sílaba tônica (pretônicas) e na vogal final -a."""
    if nivel == 0: return ipa
    palavras = ipa.split(" ")
    out = []
    for w in palavras:
        p = w.find("ˈ")
        cs = list(w)
        limite = p if p >= 0 else 0  # sem acento marcado (monossílabo): não mexe nas pretônicas
        for i in range(limite):
            c = cs[i]
            prox = cs[i+1] if i+1 < len(cs) else ""
            prox2 = cs[i+2] if i+2 < len(cs) else ""
            if prox == "̃": continue                     # vogal nasal (ã, ẽ…)
            if prox in NASAL_SEG and (prox2 == "" or prox2 not in VOG + "ˈˌ"): continue  # vogal + m/n antes de consoante
            if prox in "ɪʊjwIWA": continue                     # ditongo
            if nivel > 0:
                cs[i] = {"e": "ɛ", "o": "ɔ"}.get(c, c)
                if nivel > 1 and c == "ɐ": cs[i] = "a"
            else:
                cs[i] = {"ɛ": "e", "ɔ": "o"}.get(c, c)
                if nivel < -1: cs[i] = {"e": "i", "o": "u"}.get(cs[i], cs[i])
        w2 = "".join(cs)
        # vogal final -a átona: aberta [a] / fechada [ɐ]
        m = re.search(r"æ([,.!?:;]*)$", w2)
        if m and p >= 0 and w2.rfind("ˈ") < m.start():
            w2 = w2[:m.start()] + ("a" if nivel > 1 else "ɐ" if nivel < 0 else "æ") + m.group(1)
        out.append(w2)
    return " ".join(out)

def lpc_formantes(x, sr=SR, ordem=14):
    """F1/F2 médios dos quadros com voz (LPC), para comparar abertura das vogais."""
    y = np.append(x[0], x[1:] - 0.63 * x[:-1])
    q, hop = int(0.025*sr), int(0.01*sr)
    f1s, f2s = [], []
    win = np.hamming(q)
    for i in range(0, len(y)-q, hop):
        fr = y[i:i+q] * win
        if np.sqrt((x[i:i+q]**2).mean()) < 0.03: continue
        r = np.correlate(fr, fr, "full")[q-1:q+ordem]
        if r[0] <= 0: continue
        a = np.zeros(ordem+1); a[0] = 1; e = r[0]
        for k in range(1, ordem+1):          # Levinson-Durbin
            acc = r[k] + np.dot(a[1:k], r[k-1:0:-1])
            kk = -acc / e
            a[1:k] = a[1:k] + kk * a[k-1:0:-1]; a[k] = kk; e *= (1 - kk*kk)
        raizes = [z for z in np.roots(a) if np.imag(z) > 0.01]
        fr_hz = sorted(np.angle(raizes) * sr / (2*np.pi))
        bw = [-0.5*sr/(2*np.pi)*np.log(abs(z)) for z in raizes]
        cand = sorted(f for f, b in zip(np.angle(raizes)*sr/(2*np.pi), bw) if 200 < f < 3500 and b < 400)
        if len(cand) >= 2: f1s.append(cand[0]); f2s.append(cand[1])
    return float(np.median(f1s)), float(np.median(f2s)), len(f1s)

def biquad(x, b, a):
    y = np.zeros_like(x); x1=x2=y1=y2=0.0
    for n, v in enumerate(x):
        o = b[0]*v + b[1]*x1 + b[2]*x2 - a[1]*y1 - a[2]*y2
        x2, x1, y2, y1 = x1, v, y1, o; y[n] = o
    return y

def coef_shelf(fc, ganho_db, sr=SR, agudo=True):
    A = 10**(ganho_db/40); w = 2*np.pi*fc/sr; al = np.sin(w)/2*np.sqrt(2); c = np.cos(w); s = 2*np.sqrt(A)*al
    if agudo:
        b = [A*((A+1)+(A-1)*c+s), -2*A*((A-1)+(A+1)*c), A*((A+1)+(A-1)*c-s)]; a = [(A+1)-(A-1)*c+s, 2*((A-1)-(A+1)*c), (A+1)-(A-1)*c-s]
    else:
        b = [A*((A+1)-(A-1)*c+s), 2*A*((A-1)-(A+1)*c), A*((A+1)-(A-1)*c-s)]; a = [(A+1)+(A-1)*c+s, -2*((A-1)+(A+1)*c), (A+1)+(A-1)*c-s]
    return [v/a[0] for v in b], [1, a[1]/a[0], a[2]/a[0]]

def coef_pico(fc, ganho_db, q=1.0, sr=SR):
    A = 10**(ganho_db/40); w = 2*np.pi*fc/sr; al = np.sin(w)/(2*q); c = np.cos(w)
    b = [1+al*A, -2*c, 1-al*A]; a = [1+al/A, -2*c, 1-al/A]
    return [v/a[0] for v in b], [1, a[1]/a[0], a[2]/a[0]]

def timbre(x, nivel):
    """nivel -1 = fechado/escuro (menos agudos, mais corpo), +1 = aberto/brilhante (mais presença)."""
    if nivel == 0: return x
    if nivel > 0:
        x = biquad(x, *coef_pico(3000, 4.0 * nivel, 0.9)); x = biquad(x, *coef_pico(350, -2.5 * nivel, 1.0))
    else:
        n = -nivel
        x = biquad(x, *coef_shelf(2500, -6.0 * n, agudo=True)); x = biquad(x, *coef_pico(300, 3.0 * n, 0.9))
    pico = np.abs(x).max(); return x * (0.9 / pico if pico > 0 else 1)

def centroide(x, sr=SR):
    X = np.abs(np.fft.rfft(x * np.hanning(len(x)))); f = np.fft.rfftfreq(len(x), 1/sr)
    return float((f*X).sum() / X.sum())

def salvar(nome, x, sr=SR):
    x = x / max(np.abs(x).max(), 1e-6) * 0.9
    w = wave.open(nome, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
