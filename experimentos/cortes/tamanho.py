import sys, json; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth
import porsom, exp
SR = porsom.SR
VOG = set("aeiouɐɛɔæyʊɪAIOWYQɑ")
def sint(ps, n_estilo=None, doador="am_michael", peso=0.4, k=1.15, vel=0.99, l=0.5):
    import unicodedata; ps = unicodedata.normalize("NFD", ps)  # como o app: õ → o + til (o "õ" junto não existe no vocabulário e sumia)
    toks = []; fat = {}
    for c in ps:
        if c in exp.VOCAB:
            toks.append(c)
            if c == "l": fat[len(toks)-1] = l
        elif c == "ˑ": fat[len(toks)-1] = fat.get(len(toks)-1, 1) * 1.5
        elif c == "˸": fat[len(toks)-1] = fat.get(len(toks)-1, 1) * 2
        elif c == "̆": fat[len(toks)-1] = fat.get(len(toks)-1, 1) * 0.33
        elif c == "˗": fat[len(toks)-1] = fat.get(len(toks)-1, 1) * 0.5
        elif c == "˭": fat[len(toks)-1] = 1
    ids = [exp.VOCAB[c] for c in toks]; n = min(len(ids), 509); ne = n_estilo or n
    s = exp.VOZES["pm_santa"][ne].copy()
    if doador: s[128:] = (1-peso)*s[128:] + peso*exp.VOZES[doador][ne][128:]
    m = np.mean([exp.VOZES[r][ne] for r in porsom.REF], axis=0); s[128:] = m[128:] + k*(s[128:] - m[128:])
    v = np.full(len(ids) + 2, vel, np.float32)
    for i, f in fat.items(): v[i+1] = vel / f
    w, d = porsom.S.run(None, {"input_ids": np.array([[0, *ids, 0]], np.int64), "style": s[None].astype(np.float32), "speed": v})
    w = w.ravel().astype(np.float64); d = d.ravel().astype(int); ini = np.concatenate([[0], np.cumsum(d)]) * porsom.Q
    return w, [(c, int(ini[i+1]), int(ini[i+2])) for i, c in enumerate(toks)], n
def medir(item, n_estilo=None):
    ps = item["ps"]; w, sp, n = sint(ps, n_estilo); toks = [c for c, _, _ in sp]
    # tokens da palavra-alvo: k-ésima palavra (espaço é token)
    lim = [-1] + [i for i, c in enumerate(toks) if c == " "] + [len(toks)]
    a, b = lim[item["k"]] + 1, lim[item["k"]+1] - 1
    while toks[b] in ".,!?": b -= 1
    # só o trecho da palavra (com margem): Praat na frase inteira é lento
    c0 = max(0, sp[max(a-2, 0)][1] - int(0.05*SR)); c1 = min(len(w), sp[min(b+1, len(sp)-1)][2] + int(0.05*SR))
    w = w[c0:c1]; sp = [(c, x - c0, y - c0) for c, x, y in sp]
    snd = parselmouth.Sound(w, SR)
    p = snd.to_pitch_ac(time_step=0.0025, pitch_floor=50, pitch_ceiling=400); fo = snd.to_formant_burg(time_step=0.0025, max_number_of_formants=5, maximum_formant=5000)
    def intervalo(i): return sp[i-1][1]/SR, (sp[i][1] + sp[i][2])/2/SR   # som da vogal i (adiantado um símbolo)
    def f0med(t0, t1):
        v = [p.get_value_at_time(t) for t in np.arange(t0, t1, 0.0025)]; v = [x for x in v if x == x and x > 0]
        return np.median(v) if v else np.nan
    vogais = [i for i in range(max(a, 1), b+1) if toks[i] in VOG and toks[i-1] not in VOG]
    ton = next((i for i in range(a, b+1) if toks[i-1] == "ˈ" and toks[i] in VOG), None)
    if ton is None: return None
    t0, t1 = intervalo(ton)
    ts = [t for t in np.arange(t0, t1, 0.0025) if (p.get_value_at_time(t) or 0) > 0]; ts = ts[len(ts)//4: 3*len(ts)//4+1] or ts
    F1 = np.nanmedian([fo.get_value_at_time(1, t) for t in ts]) if ts else np.nan; F2 = np.nanmedian([fo.get_value_at_time(2, t) for t in ts]) if ts else np.nan
    f_ton = f0med(t0, t1); outros = [f0med(*intervalo(i)) for i in vogais if i != ton]; outros = [x for x in outros if x == x]
    prom = 12*np.log2(f_ton/np.mean(outros)) if outros and f_ton == f_ton else np.nan
    dv = {i: intervalo(i)[1] - intervalo(i)[0] for i in vogais}
    parte = dv[ton]/sum(dv.values()) if len(dv) > 1 else np.nan
    dur = (sp[b][2] - sp[max(a-1, 0)][1]) / SR
    # sotaque: centro espectral do último s/ʃ/z/ʒ da palavra (carioca: ʃ/ʒ ~ 3–4 kHz; s ~ 6–8 kHz)
    fr = [i for i in range(a, b+1) if toks[i] in "sʃzʒ"]
    cen = np.nan
    if fr:
        i = fr[-1]; z = w[sp[i-1][1]:sp[i][2]] if i > 0 else w[sp[i][1]:sp[i][2]]
        if len(z) > 256:
            Z = np.abs(np.fft.rfft(z*np.hanning(len(z))))**2; f = np.fft.rfftfreq(len(z), 1/SR); sel = f > 1500
            cen = (Z[sel]*f[sel]).sum()/Z[sel].sum()
    return dict(n=n, dur=dur*1000, F1=F1, F2=F2, prom=prom, parte=parte, cen=cen, sil=len(vogais))
if __name__ == "__main__":
    dados = json.load(open("/home/claude/tamanho/fonemas.json"))
    from multiprocessing import Pool
    NEU = {"chegou", "ligada", "autodomínio", "ameaça", "complexas", "porta", "mesmo", "verdade", "você", "sempre"}
    CAR = {"complexas", "mesmo", "porta", "depois"}
    dados = [it for it in dados if (it["sot"] == "neutro" and it["w"] in NEU) or (it["sot"] == "carioca" and it["w"] in CAR)]
    tarefas = [(it, cond, ne) for it in dados for cond, ne in [("natural", None), ("fixo40", 40)]]
    def um(t):
        it, cond, ne = t; r = medir(it, ne)
        return {**{k: it[k] for k in ("sot", "w", "molde")}, "cond": cond, **{k: float(v) for k, v in r.items()}} if r else None
    with Pool(2) as pool: res = [r for r in pool.map(um, tarefas) if r]
    json.dump(res, open("/home/claude/tamanho/medidas.json", "w"))
