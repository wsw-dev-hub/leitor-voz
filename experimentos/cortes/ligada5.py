import sys; sys.path.insert(0, "/home/claude/cortes")
from ligada4 import final
CTX = ["a lˈuɪz estˌa {}", "ˈele kontˈow ˈa vˈida {}", "ˈisʊ ɛ {}", "ˈela ɛ {}"]
for raiz in ["lˌiɡˈa", "ʃˌeɡˈa", "tˌomˈa", "nˈa", "kˌurtˈi"]:
    for fim in ["dæ.", "da.", "da.ˑ", "da.ˑˑ", "dˑa.", "dæ.ˑ"]:
        r = [final(c.format(raiz + fim), raiz + fim.replace(".", "")) for c in CTX]
        print(f"{raiz+fim:14s}" + "".join(f" | {d:4.0f}ms F1 {f:4.0f}" for d, f in r))
