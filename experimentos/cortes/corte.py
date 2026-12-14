import sys, json; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf
from tamanho import sint
import exp
CTX = "ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ. "
d = json.load(open("/home/claude/tamanho/fonemas.json"))
c = len([ch for ch in CTX if ch in exp.VOCAB])
saida = []
for w in ["mesmo", "você", "verdade", "autodomínio", "chegou", "ligada"]:
    for m in (0, 1):
        x = next(i for i in d if i["w"] == w and i["molde"] == m and i["sot"] == "neutro")
        wv, sp, n = sint(CTX + x["ps"])
        a = sp[c-2][1] - 720; b = sp[c-1][1] + 480   # span do "." (com margem)
        h = 240; e = [np.sqrt(np.mean(wv[i:i+h]**2)) for i in range(a, b - h, 60)]
        k = int(np.argmin(e)); corte = a + k*60 + h//2
        mx = np.max(np.abs(wv)); rms_corte = 20*np.log10(e[k]/mx + 1e-12)
        # silêncio antes do 1º som do alvo e quanto do áudio do contexto sobra
        alvo = wv[corte:]; w0, sp0, _ = sint(x["ps"])
        ee = np.array([np.sqrt(np.mean(alvo[i:i+120]**2)) for i in range(0, 4800, 120)]); forte = np.nonzero(ee > mx*10**(-35/20))[0]
        # o contexto vaza? energia nos 300 ms antes do corte que pertencem ao alvo (deve ser só silêncio/ponto)
        print("   1º som forte do alvo a", (forte[0]*5 if len(forte) else -1), "ms do corte; primeiro símbolo do alvo:", x["ps"][:3])
        print(f"{w:12s} m{m}  sons {n:3d}  corte {corte/24000:5.2f}s  nível no corte {rms_corte:6.1f} dB  | alvo {len(alvo)/24000:4.2f}s (sem contexto {len(w0)/24000:4.2f}s)")
        saida.append(alvo); saida.append(np.zeros(9600))
sf.write("/home/claude/tamanho/corte-teste.wav", np.concatenate(saida), 24000)
