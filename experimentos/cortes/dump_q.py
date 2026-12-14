import sys, json; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf
from porsom import sintetiza, SR
casos = {}
for nome, ps in [("chegou", "ˈeli ʃeɡˈow?"), ("musica", "voʃˈe ɡˈɔstæ ʤi mˈuzikæ?"), ("amanha", "vosˈe vˈaj a pɾˈajæ ˌamɐɲˈɐ̃?"), ("verdade", "ˈisʊ ɛ veɾdˈaʤi?"), ("cancelada", "a ˌxewnˈjɐ̃ʊ̃ fˈoj kˌɐ̃selˈadæ?"), ("longa1", open("/tmp/longas-q.txt").read().split("\n")[0]), ("longa2", open("/tmp/longas-q.txt").read().split("\n")[1])]:
    w, sp = sintetiza(ps, k=1.3, vel=0.9)
    sf.write(f"/tmp/q-{nome}-antes.wav", w, SR, subtype="FLOAT")
    casos[nome] = {"tokens": [c for c, _, _ in sp], "inicio": [int(a) for _, a, _ in sp]}
json.dump(casos, open("/tmp/q-casos.json", "w"), ensure_ascii=False)
