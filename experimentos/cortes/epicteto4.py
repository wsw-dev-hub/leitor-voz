import sys; sys.path.insert(0, "/home/claude/cortes")
import tamanho, tipos, numpy as np, soundfile as sf
P = ("am_michael", 0.4, 1.15, 0.99)
def s(ps):
    w, sp, n = tamanho.sint(ps, None, *P); g = tipos.segmentos(w, gap=0.3); return w[g[0][0]:g[-1][1]]
inteira = s("kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.")
a = s("kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs,"); b = s("ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.")
partida = np.concatenate([a, np.zeros(int(0.25*24000)), b])
for nome, y in [("inteira (atual)", inteira), ("partida na última vírgula", partida)]:
    m = tipos.medir(y); import parselmouth
    f = parselmouth.Sound(y, 24000).to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=400).selected_array["frequency"]; v = f[f > 0]
    print(f"{nome:28s} {m['hz']:4.0f} Hz faixa {m['faixa']:4.1f} fim {m['fim']:+5.1f} | tom mais grave nos últimos 300 ms: {v[-30:].min() if len(v) else 0:4.0f} Hz | {len(y)/24000:.2f}s")
sf.write("/home/claude/epicteto/lista-inteira.wav", inteira, 24000); sf.write("/home/claude/epicteto/lista-partida.wav", partida, 24000)
