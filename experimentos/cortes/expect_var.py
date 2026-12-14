# Variantes de fonemas para o "e" de "pec": posição entre o e fechado e o é aberto da mesma voz
# (referências da própria frase: "eram" é aberto, "resultado" e fechado), volume e tom contra "ti".
import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, tamanho
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s)
FRASE = "az {X} ˌɛɾɐ̃ʊ̃ ˈWtas, dˌi kˌada xˌezuwtˈadʊ."
def sons_de(sp):
    toks = [c for c, _, _ in sp]; sons = [(c, t) for t, c in enumerate(toks) if c not in "ˈˌ"]; return sons, "".join(c for c, _ in sons)
def jan(sp, t):
    a = max(0, sp[t - 1][1] - 960); b = sp[t][2] - 960
    return a, max(b, a + 1680)  # pelo menos 70 ms
def vogal(w, a, b):
    s = parselmouth.Sound(w[a:b], SR); fo = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    t = fo.xs(); m = len(t) // 2; sel = t[max(0, m - 2): m + 3]
    f = s.to_pitch_ac(time_step=0.005, pitch_floor=75, pitch_ceiling=400).selected_array["frequency"]; f = f[f > 0]
    return (np.nanmedian([fo.get_value_at_time(1, q) for q in sel]), np.nanmedian([fo.get_value_at_time(2, q) for q in sel]),
            12 * np.log2(np.median(f) / 100) if len(f) else np.nan, 20 * np.log10(np.sqrt(np.mean(w[a:b] ** 2)) + 1e-9))
def medir(palavra, alvo_pad, d_alvo, tonica_pad):
    w, sp, _ = tamanho.sint(N(FRASE.replace("{X}", palavra)), None, *P); sons, s = sons_de(sp)
    i = s.find(N(alvo_pad)); t_alvo = sons[i + d_alvo][1]
    t_ton = sons[s.find(N(tonica_pad), i) + 1][1]
    t_ab = sons[s.find("ɛɾ")][1]; t_fe = sons[s.find("xez") + 1][1]
    v = vogal(w, *jan(sp, t_alvo)); tn = vogal(w, *jan(sp, t_ton)); ab = vogal(w, *jan(sp, t_ab)); fe = vogal(w, *jan(sp, t_fe))
    return (v[0] - fe[0]) / (ab[0] - fe[0]), v[0], v[1], v[2] - tn[2], v[3] - tn[3]
CASOS = [
    ("expectativas, atual", "ˌespektaʧˈivæs", "pek", 1, "ʧi"),
    ("acento secundário no pec", "ˌespˌektaʧˈivæs", "pek", 1, "ʧi"),
    ("sem acento no es", "espektaʧˈivæs", "pek", 1, "ʧi"),
    ("vogal [ɪ] em pec", "ˌespɪktaʧˈivæs", "pɪk", 1, "ʧi"),
    ("sem o k", "ˌespetaʧˈivæs", "pet", 1, "ʧi"),
    ("k extracurto", "ˌespek̆taʧˈivæs", "pek", 1, "ʧi"),
    ("perspectiva, atual", "pˌeɾspekʧˈivæ", "spek", 2, "ʧi"),
    ("respectivo, atual", "xˌespektʃˈivʊ", "pek", 1, "ʃi"),
    ("expectante, atual", "ˌespektˈɐ̃ŋʧi", "pek", 1, "tɐ̃"),
    ("espectador, atual", "ˌespˌektadˈor", "pek", 1, "do"),
    ("pescador (e sem k)", "pˌeskadˈor", "pes", 1, "do"),
]
print(f"{'':28s} posição  F1    F2    tom−tônica  volume−tônica")
for nome, pal, alvo, d, ton in CASOS:
    r = [medir(pal, alvo, d, ton) for _ in range(1)]
    pos, f1, f2, dt, dv = r[0]
    print(f"{nome:28s} {pos:+.2f}   {f1:4.0f}  {f2:5.0f}   {dt:+5.1f} st     {dv:+5.1f} dB")
