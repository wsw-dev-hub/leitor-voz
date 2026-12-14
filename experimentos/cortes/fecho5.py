import sys; sys.path.insert(0, "/home/claude/cortes")
import porsom
import numpy as np, parselmouth, exp
SR = 24000
VOG = set("aeiouɐɛɔæyʊɪAIOWYQɑ")
def sint(ps, np_=None, doador="am_michael", peso=0.4, k=1.15, vel=0.99, l=0.5):
    toks = []; fat = {}
    for c in ps:
        if c in exp.VOCAB:
            toks.append(c)
            if c == "l": fat[len(toks)-1] = l
        elif c == "ˑ": fat[len(toks)-1] = fat.get(len(toks)-1, 1) * 1.5
        elif c == "˸": fat[len(toks)-1] = fat.get(len(toks)-1, 1) * 2
        elif c == "̆": fat[len(toks)-1] = fat.get(len(toks)-1, 1) * 0.33
    ids = [exp.VOCAB[c] for c in toks]; n = min(len(ids), 509); m_ = np_ or n
    s = exp.VOZES["pm_santa"][n].copy(); s[128:] = exp.VOZES["pm_santa"][m_][128:]      # timbre do tamanho real, entonação de outro
    s[128:] = (1-peso)*s[128:] + peso*exp.VOZES[doador][m_][128:]
    m = np.mean([exp.VOZES[r][m_] for r in porsom.REF], axis=0); s[128:] = m[128:] + k*(s[128:] - m[128:])
    v = np.full(len(ids) + 2, vel, np.float32)
    for i, f in fat.items(): v[i+1] = vel / f
    w, d = porsom.S.run(None, {"input_ids": np.array([[0, *ids, 0]], np.int64), "style": s[None].astype(np.float32), "speed": v})
    w = w.ravel().astype(np.float64); d = d.ravel().astype(int); ini = np.concatenate([[0], np.cumsum(d)]) * porsom.Q
    return w, [(c, int(ini[i+1]), int(ini[i+2])) for i, c in enumerate(toks)], n
def subida(ps, np_=None):
    w, sp, n = sint(ps, np_); toks = [c for c, _, _ in sp]
    k = max(i for i, c in enumerate(toks) if c == "ˈ"); j = k + 1
    while j < len(toks) and toks[j] in VOG: j += 1
    pv = k - 1
    while pv > 0 and toks[pv] not in VOG: pv -= 1
    p = parselmouth.Sound(w, SR).to_pitch_ac(time_step=0.005, pitch_floor=50, pitch_ceiling=400); f = p.selected_array["frequency"]; t = p.xs()
    M = np.median(f[f > 0])
    def win(a, b, q): v = [x for x, y in zip(f, t) if a <= y*SR < b and x > 0]; return 12*np.log2(np.percentile(v, q)/M) if v else np.nan
    pre = win(sp[pv-1][1], sp[pv+1][1], 50); ton = win(sp[k-1][1], sp[j][1] if j < len(sp) else len(w), 75)
    idx = np.nonzero(f > 0)[0]; lo = min(f[i] for i in idx if i > idx[-1] - 80)
    return n, pre, ton, 12*np.log2(lo/M)
FR = {"corpo": "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.",
      "k1": "a ˌespektaʧˈivæ ˈɛɾæ ɡrˈɐ̃ŋʤi, mIz ʊ xˌezuwtˈadʊ sˌupeɾˈow tˈodaz az ˌespektaʧˈivæs.",
      "u1": "tˈudʊ ʊ ky eʊ ˌestˈudʊ fˈikæ ɡwˌaɾdˈadʊ nʊ meʊ kˌadˈɛɾnʊ."}
for nome, ps in FR.items():
    n = len([c for c in ps if c in exp.VOCAB]); out = []
    for np_ in [None, n-30, n-15, n+15, n+30, n+60]:
        _, pre, ton, lo = subida(ps, np_); out.append(f"{'n' if np_ is None else np_}: {ton-pre:+5.1f} (grave {lo:+5.1f})")
    print(f"{nome:6s} " + " | ".join(out))
