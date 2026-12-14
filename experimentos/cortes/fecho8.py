import sys; sys.path.insert(0, "/home/claude/cortes")
import tamanho, numpy as np, parselmouth, re
SR = 24000
P = ("am_michael", 0.4, 1.15, 0.99)
def fim(ps):
    w, sp, n = tamanho.sint(ps, None, *P)
    p = parselmouth.Sound(w, SR).to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=400); f = p.selected_array["frequency"]
    idx = np.nonzero(f > 0)[0]; M = np.median(f[idx]); last = idx[-1]
    return 12*np.log2(np.median(f[[i for i in idx if i > last - 6]])/M), len(w)/SR
FR = ["kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.",
      "ʊ vˈAŋtʊ xˌevˈɔɑ̆ʊ˗vi a ˌaɾˈAæ i ʊ mˈar xˌevˈɔʊtʊ ˌasˈustaˑ.ˑ",
      "ʊ fˈil˭jʊ dʊ vˈɛl˭jʊ trˌabˌal˭jadˈoɾ ol˭jˈow a pˈal˭jæ i ʊ mˈil˭jʊ na kˌol˭jˈAtaˑ.ˑ",
      "ˌeli nˌɐ̃ʊ̃ ʃe‌ɪ̆ɡˈow a tˈAmpʊ pˌaɾæ a xˌeuniˈɐ̃ʊ̃.",
      "a tˈɔsi i ʊ tˈAmpʊ frˈiʊ tˌomˈaɾɐ̃ʊ̃ tˈoda a kˌoŋvˈɛɾsæ."]
for ps in FR:
    base = re.sub(r"[.ˑ˸]+$", "", ps); temˑ = ps.endswith("ˑ.ˑ")
    out = []
    for nome, q in [("atual", ps), ("ponto +50%", base + ".ˑ" if not temˑ else base[:-1] + "ˑ.˸"), ("ponto ×2", (base + ".˸") if not temˑ else base[:-1] + "˸.˸")]:
        a, d = fim(q); out.append(f"{nome}: {a:+5.1f} st {d:4.2f}s")
    print(" | ".join(out), "|", ps[-35:])
