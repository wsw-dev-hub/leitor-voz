# Candidatas que fecham o "e" de "pec" sem prender o "c": abertura do e (0 fechado .. 1 aberto),
# soltura do k (dB acima do silêncio, por ocorrência) e vogal entre o k e o t (ms com voz: "expequi-").
import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, tamanho
src = open("/home/claude/cortes/expect_k3.py").read().split("FRASES = ")[0]; exec(src)
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s)
FRASES = ["az {X} ˌɛɾɐ̃ʊ̃ ˈWtas, dˌi kˌada xˌezuwtˈadʊ.", "nˌɐ̃ʊ̃ krˈij {X} sˈobri ʊ xˌezuwtˈadʊ, ˌɛɾɐ̃ʊ̃ sˈo {X}.", "ˌeli fˈalæ dˌi {X} kˌoŋ kˌaɫmæ, sˈɛɱ xˌezuwtˈadʊ ˈɛɾæ."]
VAR = [("hoje", "ˌespektaʧˈivæs"), ("[ɪ]", "ˌespɪktaʧˈivæs"),
       ("k aspirado", "ˌespekʰtaʧˈivæs"), ("[ɪ] + k aspirado", "ˌespɪkʰtaʧˈivæs"),
       ("apoio extracurto", "ˌespeky̆taʧˈivæs"), ("[ɪ] + apoio extracurto", "ˌespɪky̆taʧˈivæs"),
       ("apoio [ɪ] extracurto", "ˌespekɪ̆taʧˈivæs")]
def sons(sp):
    toks = [c for c, _, _ in sp]; ss = [(c, t) for t, c in enumerate(toks) if c not in "ˈˌ"]; return ss, "".join(c for c, _ in ss)
def f1(w, a, b):
    s = parselmouth.Sound(w[a:max(b, a + 1680)], SR); fo = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    t = fo.xs(); m = len(t) // 2; return np.nanmedian([fo.get_value_at_time(1, q) for q in t[max(0, m - 2): m + 3]])
def voz_ms(x):
    if len(x) < 960: return 0
    f = parselmouth.Sound(x, SR).to_pitch_ac(time_step=0.005, pitch_floor=75, pitch_ceiling=400).selected_array["frequency"]; return int((f > 0).sum()) * 5
print(f"{'':26s} abertura  soltura do k (por ocorrência)      vogal k→t")
for nome, fon in VAR:
    pos, sol, vk = [], [], []
    for fr in FRASES:
        w, sp, _ = tamanho.sint(N(fr.replace("{X}", fon)), None, *P); ss, s = sons(sp)
        tab = ss[s.find("ɛɾ")][1] if "ɛɾ" in s else ss[s.find("ɛɱ")][1]
        ab = f1(w, sp[tab - 1][1] - 960, sp[tab][2] - 960)
        tfe = ss[s.find("xez") + 1][1]; fe = f1(w, sp[tfe - 1][1] - 960, sp[tfe][2] - 960)
        ini = s.find(N("esp"))
        while ini >= 0:
            jv = ss[ini + 3][1]; jk = ss[ini + 4][1]; jt = ss[s.find("t", ini + 4)][1]; ja = ss[s.find("a", ini + 4)][1]
            pos.append((f1(w, sp[jv - 1][1] - 960, sp[jv][2] - 960) - fe) / (ab - fe))
            a = (sp[jv][1] + sp[jv][2]) // 2 - 960; b = sp[ja][1] - 960 + 480
            sol.append(soltura(w[a:b])[0])
            vk.append(voz_ms(w[sp[jk][1] - 960 + 240: sp[jt][1] - 960 + 240]))  # do k ao t (sem a vogal de pe)
            ini = s.find(N("esp"), ini + 3)
    print(f"{nome:26s} {np.mean(pos):+.2f}    {np.mean(sol):5.1f} dB  mín {min(sol):4.1f} ({', '.join(f'{q:.0f}' for q in sol)})   {np.mean(vk):3.0f} ms (máx {max(vk)})")
