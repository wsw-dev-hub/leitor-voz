import sys; sys.path.insert(0, "/home/claude/cortes")
from tamanho import sint
import numpy as np, parselmouth, exp, soundfile as sf
SR = 24000
FR = "a asˈɐ̃ʊ̃ estˌa {} xˌespˌoŋsˌabˌilidˈaʤi dʊ ˌiŋʤivˈiduʊ."
VAR = {"V2 ligada ˌaː (vogal de volta)": "lˌiɡˈada ˌaː", "V5 ligada a": "lˌiɡˈada a", "V6 ligada aː": "lˌiɡˈada aː", "V7 ligada ˌa": "lˌiɡˈada ˌa", "V8 ligadaˑ a": "lˌiɡˈadaˑ a"}
aud = []
for nome, v in VAR.items():
    ps = FR.format(v); w, sp, n = sint(ps); toks = [c for c, _, _ in sp]
    s = "".join(toks); i0 = s.index("lˌiɡˈa"); jx = s.index("xˌesp")
    kd = i0 + len("lˌiɡˈa") + (1 if s[i0 + len("lˌiɡˈa")] == " " else 0)   # o d (ou ʤ) de "ligada"
    a, b = sp[kd-1][1], sp[jx][1]            # do som do d (adiantado) até o x de "responsabilidade"
    y = w[a:b]; snd = parselmouth.Sound(w, SR)
    fo = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    p = snd.to_pitch_ac(time_step=0.005, pitch_floor=50, pitch_ceiling=400)
    ts = np.arange(a/SR, b/SR, 0.005); vz = [t for t in ts if (p.get_value_at_time(t) or 0) > 0]
    F1 = np.array([fo.get_value_at_time(1, t) for t in vz]); F2 = np.array([fo.get_value_at_time(2, t) for t in vz])
    # trecho com cara de "i": F1 < 380 e F2 > 1750
    ii = np.sum((F1 < 380) & (F2 > 1750)) * 5
    aa = np.sum((F1 > 480) & (F2 < 1600)) * 5
    # fricção de "dj": energia acima de 3 kHz em relação ao total, máximo em janelas de 10 ms
    h = 240; fr = []
    for k in range(0, len(y) - h, 120):
        Z = np.abs(np.fft.rfft(y[k:k+h]*np.hanning(h)))**2; f = np.fft.rfftfreq(h, 1/SR); fr.append(Z[f > 3000].sum()/(Z.sum()+1e-12))
    traj = " ".join(f"{a_:.0f}/{b_:.0f}" for a_, b_ in zip(F1[::3], F2[::3]))
    fr = fr[:9]
    print(f"{nome:36s} trecho {len(y)/SR*1000:4.0f} ms | com som de i {ii:3d} ms | com som de a {aa:3d} ms | fricção máx (100 ms após o d) {max(fr):.2f}\n      F1/F2 a cada 15 ms: {traj}")
    aud += [w, np.zeros(9600)]
sf.write("/home/claude/tamanho/crase-variantes2.wav", np.concatenate(aud), SR)
