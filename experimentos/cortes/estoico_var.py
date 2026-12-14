# Variantes do "ói" de estoico (réplica, persona Professor): F1 ao longo do ditongo e posição entre o ô
# de "todo" (0) e o ó de "só" (1) da mesma frase; duração. "estoicismo" não pode mudar.
import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, tamanho
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s)
FR = ["tˈodʊ {X} ɛ sˈɔ ũŋ ˈõmAŋ kˈWmʊ.", "ˌeli ɛ {X} kˌomʊ tˈodʊ sˈɔ.", "ʊz {Xs} fˈalɐ̃ʊ̃ sˈɔ dʊ tˈodʊ."]
B = "̆"; ML = "ˑ"; DB = "˸"
VAR = [("hoje: ɔˑ + ɪ extracurto", f"ˌestˈɔ{ML}ɪ{B}kʊ"), ("ɔ dobrado", f"ˌestˈɔ{DB}ɪ{B}kʊ"),
       ("ɔ + ɑ extracurto + ɪ extracurto", f"ˌestˈɔɑ{B}ɪ{B}kʊ"), ("ɔˑ + ɑ extracurto + ɪ extracurto", f"ˌestˈɔ{ML}ɑ{B}ɪ{B}kʊ"),
       ("ɔ + ɑ + ɪ extracurto", f"ˌestˈɔɑɪ{B}kʊ"), ("ɔˑ + j", f"ˌestˈɔ{ML}jkʊ"), ("ɔ˸ + ɪ (sem encurtar)", f"ˌestˈɔ{DB}ɪkʊ")]
def sons(sp):
    toks = [c for c, _, _ in sp]; ss = [(c, t) for t, c in enumerate(toks) if c not in "ˈˌ" + ML + B + DB]; return ss, "".join(c for c, _ in ss)
def traj(w, a, b, n=5):
    s = parselmouth.Sound(w[a:max(b, a + 1680)], SR); fo = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    t = fo.xs(); idx = np.linspace(0, len(t) - 1, n + 2)[1:-1].astype(int); return np.array([fo.get_value_at_time(1, t[i]) for i in idx])
def jan(sp, t0, t1): return max(0, sp[t0][1] - 960), sp[t1][2] - 960
print(f"{'':34s} posição ao longo do ditongo (0 = ô, 1 = ó)     pico   duração")
for nome, fon in VAR:
    P_, D_ = [], []
    for fr in FR:
        x = fr.replace("{Xs}", fon.replace("kʊ", "kʊs")).replace("{X}", fon)
        w, sp, _ = tamanho.sint(N(x), None, *P); ss, s = sons(sp)
        i = s.find("stɔ"); t0 = ss[i + 2][1]; k = s.find("k", i); t1 = ss[k - 1][1]
        f1 = traj(w, *jan(sp, t0 - 1, t1))
        io = s.find("tod"); fe = traj(w, *jan(sp, ss[io + 1][1] - 1, ss[io + 1][1]), 3)[1]
        isó = s.find("sɔ"); ab = traj(w, *jan(sp, ss[isó + 1][1] - 1, ss[isó + 1][1]), 3)[1]
        P_.append((f1 - fe) / (ab - fe)); D_.append((sp[t1][2] - sp[t0][1]) / SR * 1000)
    p = np.mean(P_, axis=0)
    print(f"{nome:34s} {' '.join(f'{q:+.2f}' for q in p)}   {p.max():+.2f}   {np.mean(D_):3.0f} ms")
# estoicismo: não muda (conferência)
