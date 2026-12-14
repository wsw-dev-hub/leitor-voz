import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, soundfile as sf
from porsom import sintetiza, SR
V = set("aeiouɐɛɔæyʊɪWAIOYQ")
def f0_track(x, sr, hop):
    """autocorrelação normalizada em janelas de 30 ms (o que vai para o TS)"""
    n = int(0.03*sr); l0, l1 = sr//400, sr//70; f = np.zeros(len(x)//hop + 1)
    for k in range(len(f)):
        i = k*hop - n//2
        if i < 0 or i + n + l1 > len(x): continue
        s = x[i:i+n] - x[i:i+n].mean(); e0 = np.dot(s, s)
        if e0 < 1e-6: continue
        best, bl = 0, 0
        for L in range(l0, l1):
            a = s[:-L]; b = x[i+L:i+n] - x[i+L:i+n].mean() if False else s[L:]
            c = np.dot(a, b) / np.sqrt(np.dot(a, a)*np.dot(b, b) + 1e-12)
            if c > best: best, bl = c, L
        if best > 0.5: f[k] = sr / bl
    return f
def regiao(sp, toks):
    k = max(i for i, c in enumerate(toks) if c == "ˈ")
    tA = sp[k][1]
    # pós-tônicas: núcleos vocálicos depois da vogal tônica (e do seu glide) até o fim da palavra
    j = k + 1
    while j < len(toks) and toks[j] in V: j += 1   # vogal tônica + glide
    nucleos = 0; prev = False
    for c in toks[j:]:
        if c in " .?!,": break
        if c in V and not prev: nucleos += 1
        prev = c in V
    tP = sp[j-1][2] if nucleos else None
    return tA, tP
def entonar(x, sr, tA, tP, S=7.0, queda=0.0):
    hop = sr//200; f = f0_track(x, sr, hop)
    st = np.where(f > 0, 12*np.log2(np.maximum(f, 1)/100), np.nan)
    # fim da fala vozeada
    vz = np.nonzero(f > 0)[0]; tE = vz[-1]*hop
    kA = tA//hop; M = np.nanmedian(st)
    ini = max(np.nanmedian(st[max(0, kA-2):kA+6]), M - 2)
    tPk = tE if tP is None else tP
    alvo = np.full(len(f), np.nan)
    for k in range(len(f)):
        t = k*hop
        if t < tA: continue
        if t <= tPk: alvo[k] = ini + (M + S - ini)*(t - tA)/max(1, tPk - tA)
        elif t <= tE: alvo[k] = M + S + (M + queda - (M + S))*(t - tPk)/max(1, tE - tPk)
    desl = np.where(np.isnan(alvo) | np.isnan(st), 0, np.clip(alvo - st, -4, 14))
    # suaviza o deslocamento (30 ms)
    desl = np.convolve(desl, np.ones(6)/6, mode="same")
    # marcas de período no original (voz)
    marcas = []; i = 0
    while i < len(x):
        k = i//hop
        if k < len(f) and f[k] > 0:
            T = int(sr/f[k]); seg = x[i:i+T]
            if len(seg) < T: break
            m = i + int(np.argmax(seg)) if not marcas or i - marcas[-1] > 1.5*T else marcas[-1] + T - T//4 + int(np.argmax(x[marcas[-1]+T-T//4: marcas[-1]+T+T//4]))
            marcas.append(m); i = m + T - T//4 if False else m + int(0.75*T) + 1
            continue
        i += hop
    marcas = np.array(sorted(set(marcas)))
    y = x.copy(); out = np.zeros(len(x)); peso = np.zeros(len(x)); masc = np.zeros(len(x))
    r0 = int(tA - 0.03*sr)
    to = marcas[marcas >= r0][0] if np.any(marcas >= r0) else None
    while to is not None and to < len(x):
        k = min(len(f)-1, to//hop)
        if f[k] <= 0:
            nx = marcas[marcas > to]
            if not len(nx): break
            to = nx[0]; continue
        T = sr/f[k]; a = 2**(desl[k]/12)
        m = marcas[np.argmin(np.abs(marcas - to))]; Ta = int(T)
        if m - Ta < 0 or m + Ta > len(x) or to - Ta < 0 or to + Ta > len(x): break
        w = np.hanning(2*Ta)
        out[to-Ta:to+Ta] += x[m-Ta:m+Ta]*w; peso[to-Ta:to+Ta] += w; masc[to-Ta:to+Ta] = 1
        to = int(round(to + T/a))
    ola = np.where(peso > 1e-3, out/np.maximum(peso, 1e-3), 0)
    # transição suave (5 ms) entre o original e o resultado
    ms = np.convolve(masc, np.ones(int(0.005*sr))/int(0.005*sr), mode="same")
    ms[:r0] = 0
    y = ms*ola + (1 - ms)*x
    return y, desl, alvo, M, hop
if __name__ == "__main__":
    for nome, ps in [("chegou", "ˈeli ʃeɡˈow?"), ("musica", "voʃˈe ɡˈɔstæ ʤi mˈuzikæ?"), ("amanha", "vosˈe vˈaj a pɾˈajæ ˌamɐɲˈɐ̃?"), ("verdade", "ˈisʊ ɛ veɾdˈaʤi?")]:
        w, sp = sintetiza(ps, k=1.3, vel=0.9); toks = [c for c, _, _ in sp]
        tA, tP = regiao(sp, toks)
        y, d, alvo, M, hop = entonar(w, SR, tA, tP)
        sf.write(f"/tmp/q-{nome}-antes.wav", w, SR); sf.write(f"/tmp/q-{nome}-depois.wav", y, SR)
        linhas = []
        for tag, z in (("antes", w), ("depois", y)):
            snd = parselmouth.Sound(z.astype(np.float64), SR); p = snd.to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=450)
            c = []
            for t in np.arange(tA/SR - 0.1, len(z)/SR, 0.04):
                v = p.get_value_at_time(t); c.append(f"{12*np.log2(v/100) - M:+.0f}" if v == v and v > 0 else "·")
            linhas.append(f"{tag:6s} " + " ".join(c))
        c = []
        for t in np.arange(tA/SR - 0.1, len(w)/SR, 0.04):
            k = int(t*SR)//hop; v = alvo[k] if k < len(alvo) else np.nan
            c.append(f"{v - M:+.0f}" if v == v else "·")
        linhas.append("alvo   " + " ".join(c))
        print(f"{nome} (tA {tA/SR:.2f}s, tP {('%.2f' % (tP/SR)) if tP else 'oxítona'})"); print("\n".join(linhas)); print()
