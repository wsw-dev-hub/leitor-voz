import sys; sys.path.insert(0, "/tmp/tts-lab")
import numpy as np
from exp import fonemas, sintetiza, SR
FR = ["Nós não recebemos uma vida curta.", "Nós a tornamos curta, gastando o tempo como se ele nunca fosse acabar.",
      "Pense nisso por um instante.", "Quantas horas do seu dia foram, de fato, suas?", "O tempo não avisa quando vai embora.",
      "Ele simplesmente passa, em silêncio, enquanto adiamos aquilo que importa.", "E é justamente aí que mora o perigo.",
      "O ritmo do advogado, no táxi, parecia absurdo.", "Na porta, sob o sol da tarde, o pneu furou.", "Isso é tudo o que temos."]
def rms(x): return np.sqrt((x ** 2).mean()) if len(x) else 0
def aparar_fim(x):
    jan = SR // 100; j = len(x)
    while j > jan and rms(x[j - jan:j]) < 0.012: j -= jan
    return min(len(x), j + int(0.025 * SR))
def fim_real(x, rel=-50):
    """último ponto em que a envoltória (10 ms) está acima de rel dB do pico."""
    jan = SR // 100; env = np.array([rms(x[i:i + jan]) for i in range(0, len(x) - jan, jan // 2)])
    lim = env.max() * 10 ** (rel / 20); idx = np.where(env > lim)[0]
    return (idx[-1] * (jan // 2) + jan) if len(idx) else len(x), env
for f in FR:
    x = sintetiza(fonemas(f), "pm_santa", 0.9)
    corte = aparar_fim(x); real, env = fim_real(x)
    perdido = x[corte:real]
    print(f"{f[-24:]:>26s}  pico {np.abs(x).max():.2f}  fim do áudio {len(x)/SR:5.2f}s  aparar corta em {corte/SR:5.2f}s  "
          f"som até {real/SR:5.2f}s  perdido {max(0, real-corte)/SR*1000:4.0f} ms ({20*np.log10(rms(perdido)/rms(x)+1e-9) if len(perdido) else -99:5.1f} dB)")
