from abertura import *
PALAVRAS = ["pegar", "morar", "colocar", "menino", "devagar", "pessoal", "correr", "beber", "terreno", "procurar"]
def f1_inicio(x, frac=0.45):
    # recorta a fala (sem silêncio) e mede F1 só no começo da palavra, onde fica a pretônica
    r = np.sqrt(np.convolve(x**2, np.ones(240)/240, "same")); idx = np.where(r > 0.03)[0]
    if len(idx) < 10: return float("nan")
    seg = x[idx[0]: idx[0] + int((idx[-1]-idx[0]) * frac)]
    return lpc_formantes(seg)[0]
print(f"{'palavra':10s} {'fechada':>8s} {'padrão':>8s} {'aberta':>8s}   fonemas (fechada → aberta)")
dif = []
for p in PALAVRAS:
    base = fonemas(p + ".")
    vals = []
    for n in [-2, 0, 1]:
        ps = ajustar_vogais(base, n)
        vals.append(f1_inicio(sintetiza(ps, "pm_alex", vel=0.9)))
    dif.append(vals[2] / vals[0] - 1)
    print(f"{p:10s} {vals[0]:8.0f} {vals[1]:8.0f} {vals[2]:8.0f}   {ajustar_vogais(base,-2)} → {ajustar_vogais(base,1)}")
print(f"\nF1 médio na vogal pretônica: aberta vs. bem fechada = {100*np.nanmean(dif):+.0f}% (mediana {100*np.nanmedian(dif):+.0f}%)")
# controle: vogal tônica aberta x fechada que o modelo já conhece
for a, b in [("pé.", "pê."), ("avó.", "avô.")]:
    fa, fb = f1_inicio(sintetiza(fonemas(a), "pm_alex", vel=0.9), 1), f1_inicio(sintetiza(fonemas(b), "pm_alex", vel=0.9), 1)
    print(f"controle {a[:-1]} ({fonemas(a)}) F1 {fa:.0f} Hz  x  {b[:-1]} ({fonemas(b)}) F1 {fb:.0f} Hz")
