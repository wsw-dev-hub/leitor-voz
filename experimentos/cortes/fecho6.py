import sys; sys.path.insert(0, "/home/claude/cortes")
import tamanho, numpy as np, parselmouth
SR = 24000
P = ("am_michael", 0.4, 1.15, 0.99)
BASE = "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ "
for v in ["kˈoɾpʊ.", "kˈoɾpʊˑ.ˑ", "kˈoɾpʊ˸.˸", "kˈoɾpu.", "kˈoɾpuˑ.ˑ", "kˈoɾpʊ.ˑ"]:
    w, sp, n = tamanho.sint(BASE + v, None, *P)
    p = parselmouth.Sound(w, SR).to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=400); f = p.selected_array["frequency"]
    idx = np.nonzero(f > 0)[0]; M = np.median(f[idx]); last = idx[-1]
    # tom audível do fim: últimos 60 ms com voz
    fim = np.median(f[[i for i in idx if i > last - 6]])
    print(f"{v:12s} fim audível {fim:4.0f} Hz ({12*np.log2(fim/M):+5.1f} st da mediana) | últimos quadros: " + " ".join(f"{q:3.0f}" for q in f[last-30:last+1:2]))
