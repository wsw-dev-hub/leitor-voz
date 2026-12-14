import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, parselmouth
from porsom import sintetiza, SR
def analisa(ps, alvo_idx_desc):
    w, sp = sintetiza(ps, k=1.3, vel=0.9)
    snd = parselmouth.Sound(w.astype(np.float64), SR); fo = snd.to_formant_burg(max_number_of_formants=5, maximum_formant=5000)
    pit = snd.to_pitch(time_step=0.005); it = snd.to_intensity(time_step=0.005)
    toks = [c for c, _, _ in sp]
    out = []
    for i, (c, a, b) in enumerate(sp):
        if c in "eɨɐiɛ" and i > 0 and (toks[i-1] == "ʃ" or (toks[i-1] in "ˈˌ" and i > 1 and toks[i-2] == "ʃ")):
            # o som chega ~1 token antes: a vogal soa no span do ʃ/ˈ anterior e no seu
            a0, b0 = sp[i-1][1], sp[i][2]
            ts = np.arange(a0/SR, b0/SR, 0.005)
            vz = [t for t in ts if pit.get_value_at_time(t) == pit.get_value_at_time(t) and pit.get_value_at_time(t) > 0]
            if not vz: out.append(f"{c}: sem voz"); continue
            f1 = np.nanmedian([fo.get_value_at_time(1, t) for t in vz]); f2 = np.nanmedian([fo.get_value_at_time(2, t) for t in vz])
            out.append(f"{c}: voz {len(vz)*5} ms F1 {f1:.0f} F2 {f2:.0f} {np.nanmax([it.get_value(t) for t in vz]):.0f} dB")
        if c == "ˈ" and toks[i+1:i+3] == ["o", "w"]:
            a0, b0 = sp[i][1], sp[min(i+3, len(sp)-1)][1]
            ts = np.arange(a0/SR, b0/SR, 0.005)
            vz = [t for t in ts if pit.get_value_at_time(t) == pit.get_value_at_time(t) and pit.get_value_at_time(t) > 0]
            f1 = [fo.get_value_at_time(1, t) for t in vz]; f2 = [fo.get_value_at_time(2, t) for t in vz]
            if vz:
                n = len(vz); ini = slice(0, max(1, n//3)); fim = slice(2*n//3, n)
                out.append(f"ou: voz {n*5} ms F1/F2 início {np.nanmedian(f1[ini]):.0f}/{np.nanmedian(f2[ini]):.0f} → fim {np.nanmedian(f1[fim]):.0f}/{np.nanmedian(f2[fim]):.0f}")
    return " | ".join(out)
for ps in ["ˌeli ʃeɡˈow.", "ʃeɡˈow.", "ʃˈeɡʊ.", "ʃˈeɡæ.", "ʃˈɛɡæ.", "ʃˈiɡæ.", "ʃɨɡˈow.", "ʃiɡˈow.", "ʃˌeɡˈow.", "ʃeˑɡˈow."]:
    print(f"{ps:16s} {analisa(ps, None)}")
