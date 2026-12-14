import sys; sys.path.insert(0, "/home/claude/cortes")
import tamanho, numpy as np, parselmouth, exp
from proxima2 import A, st, fim, P
for nome, B in [("atual", "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ."),
                ("vírgula antes do 'e'", "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz, i atˌɛ mˈezmʊ ʊ kˈoɾpʊ."),
                ("vírgula antes do 'e' + ponto +50%", "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz, i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.ˑ"),
                ("reticência curta antes do 'e'", "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz… i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.")]:
    ps = A + ", " + B; w, sp, n = tamanho.sint(ps, None, *P)
    c = len([x for x in A if x in exp.VOCAB]) + 1; k = sp[c][1]
    m1, f1 = st(w, 0, k); m2, f2 = st(w, k, len(w)); lo = fim(w)
    print(f"{nome:36s} 1ª {m1:4.0f} Hz {f1:4.1f} st | 2ª {m2:4.0f} Hz {f2:4.1f} st | grave no fim {lo:3.0f} Hz | {len(w)/24000:.2f}s")
