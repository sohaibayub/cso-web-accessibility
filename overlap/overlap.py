#!/usr/bin/env python3
"""
Overlap between the evaluation frame and two traffic-based lists:
the Tranco top one million domains and the Chrome UX Report top one million origins.

    python overlap.py <frame_dir> <tranco top-1m.csv> <crux current.csv.gz> <public_suffix_list.dat> [out.json]
"""
import collections, csv, gzip, json, sys
from urllib.parse import urlparse
import tldextract

frame_dir, tranco_path, crux_path, psl_path = sys.argv[1:5]
ext = tldextract.TLDExtract(suffix_list_urls=("file://" + psl_path,), cache_dir=None, include_psl_private_domains=True)

def host_of(url):
    u = url.strip()
    if not u.lower().startswith("http"):
        u = "https://" + u
    h = (urlparse(u).netloc or "").lower().split("@")[-1].split(":")[0]
    return h[4:] if h.startswith("www.") else h

def regdom(host):
    e = ext(host)
    return (e.domain + "." + e.suffix).lower() if e.domain and e.suffix else host

tranco = {}
with open(tranco_path, encoding="utf-8") as f:
    for rank, dom in csv.reader(f):
        tranco[dom.lower()] = int(rank)
crux_host, crux_reg = {}, {}
with gzip.open(crux_path, "rt", encoding="utf-8") as f:
    r = csv.reader(f); next(r)
    for origin, rank in r:
        h = host_of(origin); rank = int(rank)
        crux_host[h] = min(rank, crux_host.get(h, 10**9))
        g = regdom(h); crux_reg[g] = min(rank, crux_reg.get(g, 10**9))

recs = []
for code in ["uk", "aus", "usa", "nz", "irl"]:
    seen = set()
    with open(f"{frame_dir}/{code}_orgs.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            u = row["url"]
            if not u.strip() or u in seen:
                continue
            seen.add(u)
            h = host_of(u)
            recs.append((code, h, regdom(h)))
share = collections.Counter(g for _, _, g in recs)

def summarise(rs):
    n = len(rs)
    t = [min(tranco.get(h, 10**9), tranco.get(g, 10**9)) for _, h, g in rs]
    ch = [crux_host.get(h, 10**9) for _, h, g in rs]
    cg = [crux_reg.get(g, 10**9) for _, h, g in rs]
    either = sum(1 for a, b in zip(t, cg) if a <= 10**6 or b <= 10**6)
    pct = lambda k: round(100 * k / n, 2) if n else None
    return {"records": n,
            "tranco_1m": sum(x <= 10**6 for x in t), "tranco_1m_pct": pct(sum(x <= 10**6 for x in t)),
            "tranco_100k": sum(x <= 10**5 for x in t), "tranco_100k_pct": pct(sum(x <= 10**5 for x in t)),
            "crux_1m_host": sum(x <= 10**6 for x in ch), "crux_1m_host_pct": pct(sum(x <= 10**6 for x in ch)),
            "crux_1m_domain": sum(x <= 10**6 for x in cg), "crux_1m_domain_pct": pct(sum(x <= 10**6 for x in cg)),
            "either_1m": either, "either_1m_pct": pct(either)}

own = [r for r in recs if share[r[2]] == 1]
shared = [r for r in recs if share[r[2]] > 1]
out = {"all": summarise(recs), "own_domain": summarise(own), "shared_domain": summarise(shared),
       "by_country_own_domain": {c: summarise([r for r in own if r[0] == c]) for c in ["uk", "aus", "usa", "nz", "irl"]},
       "distinct_registrable_domains": len(share),
       "most_shared_domains": share.most_common(15)}
print(json.dumps(out, indent=1))
if len(sys.argv) > 5:
    json.dump(out, open(sys.argv[5], "w"), indent=1)
