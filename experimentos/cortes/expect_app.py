# App (persona padrão, Santa), antes e depois: F1/F2 do "e" de "pec", soltura do k e vogal entre k e t.
# Posições vindas da réplica (fonemas de cada versão) levadas ao áudio do app por DTW.
import sys, json, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf, librosa, parselmouth, tipos, tamanho
exec(open("/home/claude/cortes/expect_k3.py").read().split("FRASES = ")[0])
SR = 24000; P = ("am_michael", 0.4, 1.15, 0.99); N = lambda s: unicodedata.normalize("NFD", s); H = 120
D = "/home/claude/expect"; fon = json.load(open(f"{D}/fon.json")); frases = open(f"{D}/frases.txt").read().splitlines()
def mf(y): return librosa.feature.mfcc(y=y.astype(np.float32), sr=SR, n_mfcc=20, hop_length=H, n_fft=1024)
def formantes(y):
    s = parselmouth.Sound(y, SR); fo = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    t = fo.xs(); m = len(t) // 2; sel = t[max(0, m - 2): m + 3]
    return np.nanmedian([fo.get_value_at_time(1, q) for q in sel]), np.nanmedian([fo.get_value_at_time(2, q) for q in sel])
def voz_ms(y):
    if len(y) < 960: return 0
    f = parselmouth.Sound(y, SR).to_pitch_ac(time_step=0.005, pitch_floor=75, pitch_ceiling=400).selected_array["frequency"]; return int((f > 0).sum()) * 5
for i, (fr, ps_depois) in enumerate(zip(frases, fon), 1):
    print(f"{i}. {fr}")
    for tag, ps in (("antes", ps_depois.replace("eky̆t", "ekt")), ("depois", ps_depois)):
        w, sp, _ = tamanho.sint(N(ps), None, *P); g = tipos.segmentos(w, gap=0.3); off = g[0][0]; wm = w[off:g[-1][1]]
        toks = [c for c, _, _ in sp]; ss = [(c, t) for t, c in enumerate(toks) if c not in "ˈˌ"]; s = "".join(c for c, _ in ss)
        ie = s.find("ek", s.find(N("esp"))); jv = ss[ie][1]; jk = ss[ie + 1][1]; jt = ss[s.find("t", ie)][1]; ja = ss[s.find("a", ie)][1]
        x, _ = sf.read(f"{D}/{tag}/f{i}.wav"); ga = tipos.segmentos(x, gap=0.3); ya = x[ga[0][0]:ga[-1][1]]
        Mm = mf(wm); _, wp = librosa.sequence.dtw(Mm, mf(ya)); wp = wp[::-1]; mapa = np.interp(np.arange(Mm.shape[1]), wp[:, 0], wp[:, 1])
        q = lambda smp: int(mapa[min(max(0, smp - off) // H, len(mapa) - 1)]) * H
        va, vb = q(sp[jv - 1][1] - 960), q(sp[jv][2] - 960)
        f1, f2 = formantes(ya[va:max(vb, va + 1680)])
        sol, _ = soltura(ya[q((sp[jv][1] + sp[jv][2]) // 2 - 960): q(sp[ja][1] - 960) + 480])
        vk = voz_ms(ya[q(sp[jk][1] - 720): q(sp[jt][1] - 720)])
        print(f"   {tag:6s} e de 'pec': F1 {f1:4.0f} F2 {f2:5.0f} Hz | soltura do c {sol:4.1f} dB | vogal entre c e t {vk:3d} ms")
