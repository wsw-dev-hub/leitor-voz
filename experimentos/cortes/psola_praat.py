import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth, soundfile as sf
from parselmouth.praat import call
from porsom import sintetiza, SR
from psola import regiao
def hnr(z, a, b):
    snd = parselmouth.Sound(z[a:b].astype(np.float64), SR); h = snd.to_harmonicity_cc(time_step=0.01, minimum_pitch=70)
    v = h.values[h.values > -100]; return np.mean(v) if len(v) else np.nan
def vozeado(z, a, b):
    snd = parselmouth.Sound(z[a:b].astype(np.float64), SR); p = snd.to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=450)
    f = p.selected_array["frequency"]; return int(np.sum(f > 0))*5
def entonar_praat(w, tA, tP, S=7.0, queda=-1.0):
    snd = parselmouth.Sound(w.astype(np.float64), SR)
    man = call(snd, "To Manipulation", 0.005, 70, 450)
    pt = call(man, "Extract pitch tier")
    p = snd.to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=450); f = p.selected_array["frequency"]
    M = np.median(f[f > 0]); ts = p.xs()
    vz = ts[f > 0]; tE = vz[-1]
    a = tA/SR; ini = max(np.median([x for x in f[(ts >= a - 0.01) & (ts <= a + 0.03)] if x > 0] or [M]), M*2**(-2/12))
    pP = tE if tP is None else tP/SR
    # novo contorno: mantém o original até tA, depois sobe até M+S no fim da tônica e cai até M+queda no fim
    n = call(pt, "Get number of points"); novos = []
    for i in range(1, n+1):
        t = call(pt, "Get time from index", i); v = call(pt, "Get value at index", i)
        if t < a: novos.append((t, v)); continue
        if t <= pP: alvo = ini*(M*2**(S/12)/ini)**((t - a)/max(1e-3, pP - a))
        else: alvo = M*2**(S/12)*((M*2**(queda/12))/(M*2**(S/12)))**((t - pP)/max(1e-3, tE - pP))
        novos.append((t, alvo))
    call(pt, "Remove points between", 0, snd.duration)
    for t, v in novos: call(pt, "Add point", t, v)
    call([pt, man], "Replace pitch tier")
    out = call(man, "Get resynthesis (overlap-add)")
    return out.values[0].astype(np.float32), M, tE
for nome, ps in [("chegou", "ˈeli ʃeɡˈow?"), ("musica", "voʃˈe ɡˈɔstæ ʤi mˈuzikæ?"), ("amanha", "vosˈe vˈaj a pɾˈajæ ˌamɐɲˈɐ̃?"), ("verdade", "ˈisʊ ɛ veɾdˈaʤi?")]:
    w, sp = sintetiza(ps, k=1.3, vel=0.9); toks = [c for c, _, _ in sp]
    tA, tP = regiao(sp, toks)
    y, M, tE = entonar_praat(w, tA, tP)
    sf.write(f"/tmp/qp-{nome}.wav", y, SR)
    a0 = int(tA - 0.05*SR)
    for tag, z in (("antes", w), ("praat", y)):
        snd = parselmouth.Sound(z.astype(np.float64), SR); p = snd.to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=450)
        c = []
        for t in np.arange(tA/SR - 0.1, len(z)/SR, 0.04):
            v = p.get_value_at_time(t); c.append(f"{12*np.log2(v/M):+.0f}" if v == v and v > 0 else "·")
        print(f"{nome:8s} {tag:6s} HNR {hnr(z, a0, len(z)):4.1f} dB voz {vozeado(z, a0, len(z)):3d} ms | {' '.join(c)}")
    print()
