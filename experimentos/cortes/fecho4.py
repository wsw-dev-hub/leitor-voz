import sys, json; sys.path.insert(0, "/home/claude/cortes")
from fecho import tonica_final
d = json.load(open("/tmp/corpus.json"))["trechos"]
for t in d:
    ps = t["fon"].split(" | ")[-1]
    if "?" in ps or "!" in ps[-3:]: continue
    try: a, b, c = tonica_final(ps)
    except Exception as e: continue
    print(f"{b-a:+6.1f} (pré {a:+5.1f} tônica {b:+5.1f}) | {ps[-55:]}", flush=True)
