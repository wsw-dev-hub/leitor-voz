import sys, json; sys.path.insert(0, "/home/claude/cortes")
import tamanho, tipos, numpy as np, exp
P = ("am_michael", 0.4, 1.15, 0.99)
VOG = set("aeiouɐɛɔæyʊɪAIOWYQɑ")
def med(ps):
    w, sp, n = tamanho.sint(ps, None, *P); s = tipos.segmentos(w, gap=0.3); y = w[s[0][0]:s[-1][1]]
    toks = [c for c in ps if c in exp.VOCAB]; sil = sum(1 for i, c in enumerate(toks) if c in VOG and (i == 0 or toks[i-1] not in VOG))
    m = tipos.medir(y); return sil/(len(y)/24000), m
fr = json.load(open("/home/claude/epicteto/frases.json"))
print("sílabas por segundo (sem contar sinais de acento):")
for f in fr:
    r, m = med(f["ps"]); print(f"   {r:4.1f} síl/s  {f['f'][:60]}")
print("\nvariações da frase 6:")
V = {"original": "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.",
     "sem 'Como'": "a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.",
     "'Como' tônico": "kˈomʊ a xˌepˌutasˈɐ̃ʊ̃, ʊz bˈAŋs, ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.",
     "sem vírgulas": "kˌomʊ a xˌepˌutasˈɐ̃ʊ̃ ʊz bˈAŋs ʊs kˈaɾɡʊz i atˌɛ mˈezmʊ ʊ kˈoɾpʊ.",
     "só 'até mesmo o corpo'": "atˌɛ mˈezmʊ ʊ kˈoɾpʊ.",
     "frase afirmativa com o mesmo fim": "ˌeli kwidˈow ʤi tˈudʊ, atˌɛ mˈezmʊ dʊ kˈoɾpʊ."}
for k, v in V.items():
    r, m = med(v); print(f"   {k:34s} {m['hz']:4.0f} Hz faixa {m['faixa']:4.1f} pico {m['pico']:4.0%} fim {m['fim']:+5.1f} {r:4.1f} síl/s")
