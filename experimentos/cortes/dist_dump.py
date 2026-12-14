import sys, json; sys.path.insert(0, "/home/claude/cortes")
import numpy as np, soundfile as sf
from porsom import sintetiza, SR
from psola import regiao
from psola_praat import entonar_praat
fr = json.load(open("/tmp/dist-frases.json")); casos = {}
for i, (w, ps) in enumerate(fr):
    x, sp = sintetiza(ps, k=1.3, vel=0.9)
    nome = f"d{i:02d}"
    sf.write(f"/tmp/{nome}-sem.wav", x, SR, subtype="FLOAT")
    toks = [c for c, _, _ in sp]; ini = [int(a) for _, a, _ in sp]
    tA, tP = regiao(sp, toks)
    try:
        z, _, _ = entonar_praat(x, tA, tP, S=8.0)
        sf.write(f"/tmp/{nome}-praat.wav", z, SR, subtype="FLOAT")
    except Exception as e:
        print("praat falhou", nome, e)
    # início das 3 últimas palavras: depois do 3º espaço contando do fim (ignorando a pontuação final)
    esp = [k for k, c in enumerate(toks) if c == " "]
    k3 = esp[-3] + 1 if len(esp) >= 3 else 0
    casos[nome] = {"frase": w, "tokens": toks, "inicio": ini, "ini3": ini[k3]}
json.dump(casos, open("/tmp/dist-casos.json", "w"), ensure_ascii=False)
print(len(casos), "casos")
