# A regra candidata em outras palavras: "e" antes de k + t/ʧ, antes da tônica -> k com apoio extracurto.
import sys, unicodedata; sys.path.insert(0, "/home/claude/cortes")
import numpy as np
src = open("/home/claude/cortes/expect_k4.py").read().split("print(f\"{'':26s}")[0]; exec(src)
PAL = [("expectativas", "ˌespektaʧˈivæs", "ˌespeky̆taʧˈivæs", "esp"), ("expectante", "ˌespektˈɐ̃ŋʧi", "ˌespeky̆tˈɐ̃ŋʧi", "esp"),
       ("espectador", "ˌespˌektadˈor", "ˌespˌeky̆tadˈor", "esp"), ("respectivo", "xˌespekʧˈivʊ", "xˌespeky̆ʧˈivʊ", "esp"),
       ("perspectiva", "pˌeɾspekʧˈivæ", "pˌeɾspeky̆ʧˈivæ", "spe"), ("detectar", "dˌetektˈar", "dˌeteky̆tˈar", "tek"),
       ("conectado", "kˌonektˈadʊ", "kˌoneky̆tˈadʊ", "nek")]
print(f"{'':14s} {'':6s} abertura  soltura do k  vogal k→t")
for nome, hoje, regra, pad in PAL:
    for tag, fon in (("hoje", hoje), ("regra", regra)):
        pos, sol, vk = [], [], []
        for fr in FRASES[:2]:
            w, sp, _ = tamanho.sint(N(fr.replace("{X}", fon)), None, *P); ss, s = sons(sp)
            tab = ss[s.find("ɛɾ")][1]; ab = f1(w, sp[tab - 1][1] - 960, sp[tab][2] - 960)
            tfe = ss[s.find("xez") + 1][1]; fe = f1(w, sp[tfe - 1][1] - 960, sp[tfe][2] - 960)
            alvo = "".join(c for c in N(fon) if c not in "ˈˌ̆")
            i0 = s.find(alvo)
            while i0 >= 0:
                ie = s.find("ek", i0) ; jv = ss[ie][1]; jk = ss[ie + 1][1]
                nxt = ie + 2 + (1 if s[ie + 2] == "y" else 0); jt = ss[nxt][1]
                pos.append((f1(w, sp[jv - 1][1] - 960, sp[jv][2] - 960) - fe) / (ab - fe))
                b = sp[ss[nxt + 1][1]][1] - 960 + 480; a = (sp[jv][1] + sp[jv][2]) // 2 - 960
                sol.append(soltura(w[a:b])[0]); vk.append(voz_ms(w[sp[jk][1] - 720: sp[jt][1] - 720]))
                i0 = s.find(alvo, i0 + 3)
        print(f"{nome:14s} {tag:6s} {np.mean(pos):+.2f}     {np.mean(sol):5.1f} dB (mín {min(sol):4.1f})   {np.mean(vk):3.0f} ms")
