import sys; sys.path.insert(0, "/home/claude/cortes")
from epicteto2 import med
V = ["ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.", "ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.", "a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.",
     "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.", "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i ʊ kˈoɾpʊ.",
     "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ ˌumˈanʊ.", "a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ ˌestˈɐ̃ʊ̃ fˈɔɾæ dʊ nˌɔsʊ kontrˈoli.",
     "dʊ ˈowtrʊ, sˌitˈuæ ˌakˌoŋtˌesimˈAŋtʊz i kˌoŋʤisˈõjs ky nˌɐ̃ʊ̃ estˌɐ̃ʊ̃ sˈobi nˌɔsʊ dˌomˈĩnjʊ, kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ."]
import sys as _s
for v in V:
    r, m = med(v); print(f"{m['hz']:4.0f} Hz faixa {m['faixa']:4.1f} pico {m['pico']:4.0%} fim {m['fim']:+5.1f} | {v[-70:]}")
