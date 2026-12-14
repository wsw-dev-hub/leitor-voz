import sys; sys.path.insert(0, "/home/claude/cortes")
import numpy as np
exec(open("/home/claude/cortes/desafio.py").read().split("CFG = {")[0])
for persona, peso, atual in [("infantil", 0.5, "am_puck"), ("locutor", 0.45, "am_fenrir")]:
    print("==", persona, "peso", peso)
    for doa in [atual, "am_michael", "em_santa", "am_adam"]:
        m = []
        for i in range(10):
            ps = D["frases"][i][1]; w, sp = sint(ps, doa, peso, 1.15, 0.99); m.append(medidas(ps, w, sp))
        a = lambda k: np.nanmean([x[k] for x in m])
        print(f"  {doa:12s} pico {a('pos'):4.0%}  cedo {sum(1 for x in m if x['pos'] <= 0.35)}/10  síl/s {a('taxa'):4.1f}  faixa {a('faixa'):4.1f}  final {a('fin'):+5.1f}")
