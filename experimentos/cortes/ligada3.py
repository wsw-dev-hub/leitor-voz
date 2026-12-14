import sys; sys.path.insert(0, "/home/claude/cortes")
from ligada2 import medir
CTX = ["a lˈuɪz estˌa {}.", "estˌa {}, mˈas nˌɐ̃ʊ̃ fˈuŋsjonæ.", "ˌelas sˈɐ̃ʊ̃ {}?", "estˌa {} dˈezdi sˈedʊ."]
for raiz in ["lˌiɡˈad", "kˌurtˈid", "ʃˌeɡˈad"]:
    for fim in ["æs", "as", "aˑs", "æ", "aˑ", "a"]:
        r = [medir(c.format(raiz + fim), raiz + fim) for c in CTX]
        print(f"{raiz+fim:12s}" + "".join(f" | F1 {a:4.0f} F2 {b:4.0f} {d:3.0f}ms" for a, b, d, f in r))
