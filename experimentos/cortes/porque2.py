import sys; sys.path.insert(0, "/home/claude/cortes")
from porque import silabas
for cn, c in [("pergunta", "poɾ {} vosˌe foɪ?"), ("meio", "eʊ nˌɐ̃ʊ̃ sˈA poɾ {} ˌeli saˈiʊ."), ("fim", "ˌeli eʃplikˈow poɾ {} ʊ plˈɐ̃nʊ mudˈow.")]:
    for v in ["ke", "ki", "ky"]:
        ps = c.format(v); r = silabas(ps, "poɾ " + v)
        a, b = r[0], r[1]
        print(f"{cn:9s} {v}: por {a['dur']:3.0f} ms {a['f0']:4.0f} Hz {a['db']:5.1f} dB | que {b['dur']:3.0f} ms {b['f0']:4.0f} Hz {b['db']:5.1f} dB F1 {b['F1']:4.0f} F2 {b['F2']:4.0f}")
