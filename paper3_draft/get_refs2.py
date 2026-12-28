"""The references that were refused for asking too fast: one request every 6 s."""
import sys, time; sys.argv = ["x", "nul"]; src = open("paper3_draft/get_refs.py", encoding="utf-8").read().split("with ThreadPoolExecutor(4)")[0]; exec(src)
D = {}
for k, q in FIND.items():
    if k != "weitzman1974": time.sleep(6); r = find((k, q)); print(k, *r[1], sep="\n   ", flush=True)
for k, d in {**{a: DOI[a] for a in ("moehring2003", "cawosched2025")}, "weitzman1974": "10.2307/2296698"}.items(): time.sleep(6); D[k] = bib(k, d); print(D[k], flush=True)
open("paper3_draft/refs_raw2.bib", "w", encoding="utf-8").write("\n".join(D.values()) + "\n")
