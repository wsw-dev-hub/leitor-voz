from abertura import *
T = "O menino colocou o caderno no colégio. Vamos devagar, pessoal: pegar, beber, morar e correr fazem parte da aula de dança."
base = fonemas(T)
ROT = {-2: "bem fechada", -1: "fechada", 0: "padrão", 1: "aberta", 2: "bem aberta"}
print("Fonemas por nível:")
for n in [-2, -1, 0, 1, 2]:
    print(f"  {ROT[n]:12s}", ajustar_vogais(base, n))
print("\nMedições (voz pm_alex):")
ref = None
for n in [-2, 0, 2]:
    ps = ajustar_vogais(base, n)
    x = sintetiza(ps, "pm_alex", vel=0.95)
    f1, f2, q = lpc_formantes(x)
    ref = ref or f1
    print(f"  vogais {ROT[n]:12s} F1 {f1:5.0f} Hz ({100*(f1/ref-1):+.0f}% vs. bem fechada)  F2 {f2:5.0f} Hz  quadros {q}")
    salvar(f"vogais-{ROT[n].replace(' ','-')}.wav", x)
# Timbre sobre a versão padrão
x0 = sintetiza(base, "pm_alex", vel=0.95)
print()
for n, nome in [(-1, "fechado"), (0, "neutro"), (1, "aberto")]:
    y = timbre(x0.astype(np.float64), n)
    print(f"  timbre {nome:8s} centroide espectral {centroide(y):5.0f} Hz")
    salvar(f"timbre-{nome}.wav", y)
