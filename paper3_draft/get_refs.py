"""Fetch BibTeX for the references from doi.org / arXiv, so that no entry is typed from memory. usage: get_refs.py OUT.bib"""
import re, sys, urllib.parse, urllib.request, json
from concurrent.futures import ThreadPoolExecutor
UA = {"User-Agent": "bibliography-check/1.0"}
def get(u, h={}): return urllib.request.urlopen(urllib.request.Request(u, headers={**UA, **h}), timeout=40).read().decode("utf-8", "replace")
DOI = dict(moehring2003="10.1287/mnsc.49.3.330.12737", cawosched2025="10.1145/3754598.3754673", ruparel2026="10.1186/s13677-026-00904-7")
FIND = dict(weitzman1974="Weitzman Prices vs. Quantities 1974 Review of Economic Studies", hu2022="Fast Rates for Contextual Linear Optimization Management Science Hu Kallus Mao", sukprasert2024="On the Limitations of Carbon-Aware Temporal and Spatial Workload Shifting in the Cloud EuroSys", balseiro2023="The Best of Many Worlds: Dual Mirror Descent for Online Allocation Problems Operations Research", yang2024="Yang Computers & Operations Research 168 106706 carbon scheduling", li2024="Uncertainty-Aware Decarbonization for Datacenters")
AX = dict(cwm2026="2605.27652", gar2026="2605.11603", tsco2025="2508.04015", hall2024="2410.21510", pcaps2025="2502.09717", dagbound2025="2512.07799", tariff2026="2601.06542", wfcarbon2025="2508.14625", carbonscaler="2302.08681")
def bib(k, d):
    try: s = get("https://doi.org/" + d, {"Accept": "application/x-bibtex"}).strip(); return re.sub(r"@(\w+)\{[^,]+,", lambda m: f"@{m[1]}{{{k},", s, 1)
    except Exception as e: return f"% {k} {d}: {e}"
def find(a):
    k, q = a
    try: it = json.loads(get("https://api.crossref.org/works?rows=3&query.bibliographic=" + urllib.parse.quote(q)))["message"]["items"]; return k, [(x["DOI"], (x.get("title") or ["?"])[0][:110], (x.get("container-title") or ["?"])[0][:60], x.get("issued", {}).get("date-parts", [[0]])[0][0]) for x in it]
    except Exception as e: return k, [str(e)]
def ax(a):
    k, i = a
    try: s = get(f"https://export.arxiv.org/api/query?id_list={i}"); e = s.split("<entry>")[1]; T = re.sub(r"\s+", " ", re.search(r"<title>(.*?)</title>", e, re.S)[1]); A = re.findall(r"<name>(.*?)</name>", e); return f"@misc{{{k}, title={{{{{T}}}}}, author={{{' and '.join(A)}}}, year={{{re.search(r'<published>(\d+)', e)[1]}}}, note={{arXiv:{i}}}}}"
    except Exception as x: return f"% {k} {i}: {x}"
with ThreadPoolExecutor(4) as ex: B = list(ex.map(lambda a: bib(*a), DOI.items())); F = list(ex.map(find, FIND.items())); X = list(ex.map(ax, AX.items()))
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(B + X) + "\n"); print("\n".join(B + X)); [print(k, *v, sep="\n   ") for k, v in F]
