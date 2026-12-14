from abertura import *
PALAVRAS = ["noite", "leite", "telefone", "pente", "tarde", "gente", "sete", "parte"]
def f2_fim(x, frac=0.3):
    r = np.sqrt(np.convolve(x**2, np.ones(240)/240, "same")); idx = np.where(r > 0.03)[0]
    seg = x[idx[-1] - int((idx[-1]-idx[0]) * frac): idx[-1]]
    return lpc_formantes(seg)[1]
res = {"y": [], "ɪ": [], "i": []}
for p in PALAVRAS:
    base = fonemas(p + ".")
    linha = []
    for alvo in ["y", "ɪ", "i"]:
        ps = re.sub(r"y([.,!?]?)$", alvo + r"\1", base) if base.rstrip(".").endswith("y") else base
        v = f2_fim(sintetiza(ps, "pm_alex", vel=0.9)); res[alvo].append(v); linha.append(f"{v:5.0f}")
    print(f"{p:9s} {base:14s} F2 final: y {linha[0]}  ɪ {linha[1]}  i {linha[2]}")
for k, v in res.items(): print(f"média F2 com '{k}': {np.mean(v):.0f} Hz")
print("(referência: [i] brasileiro tem F2 alto, por volta de 2000–2300 Hz em voz masculina; o [ɨ] europeu fica bem mais baixo, ~1400–1600 Hz)")
