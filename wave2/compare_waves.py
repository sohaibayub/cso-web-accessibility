#!/usr/bin/env python3
"""
Compares two audit waves of the same frame, using the definitions of
replicate_tables.py (frame, audited, WCAG 2.1 AA set, WCAG 2.2 set).

    python compare_waves.py <wave1_results_dir> <wave2_results_dir> <path/to/replicate_tables.py> [out.json]
"""
import collections, importlib.util, json, statistics, sys

w1_dir, w2_dir, rt_path = sys.argv[1:4]
spec = importlib.util.spec_from_file_location("rt", rt_path)
rt = importlib.util.module_from_spec(spec); spec.loader.exec_module(rt)

def summarise(recs):
    tested = [r for r in recs if r["status"] == "tested"]
    c21 = [len(rt.set21(r)) for r in tested]
    c22 = [len(rt.set22(r)) for r in tested]
    errs = collections.Counter(rt.classify(r.get("error")) for r in recs if r["status"] != "tested")
    return {"frame": len(recs), "audited": len(tested), "unreachable": len(recs) - len(tested),
            "unreachable_pct": round(100 * (len(recs) - len(tested)) / len(recs), 2),
            "errors": dict(errs), "total21": sum(c21), "mean21": round(statistics.mean(c21), 2),
            "median21": statistics.median(c21), "zero21_pct": round(100 * sum(x == 0 for x in c21) / len(c21), 2),
            "total22": sum(c22), "mean22": round(statistics.mean(c22), 2)}

out = {"countries": {}, "all": {}}
all1, all2, pairs = [], [], []
for code, name in rt.COUNTRIES:
    a, b = rt.load(w1_dir, code), rt.load(w2_dir, code)
    all1 += a; all2 += b
    bmap = {r["url"]: r for r in b}
    cp = [(r, bmap[r["url"]]) for r in a if r["url"] in bmap]
    pairs += cp
    out["countries"][code] = {"wave1": summarise(a), "wave2": summarise(b), "paired": len(cp)}

def transitions(pairs):
    t = collections.Counter()
    d = []
    crit = collections.Counter()
    for a, b in pairs:
        ka = "audited" if a["status"] == "tested" else "unreachable"
        kb = "audited" if b["status"] == "tested" else "unreachable"
        t[ka + "->" + kb] += 1
        if ka == kb == "audited":
            d.append(len(rt.set21(b)) - len(rt.set21(a)))
    n = len(d)
    return {"transitions": dict(t), "both_audited": n,
            "same_count_pct": round(100 * sum(x == 0 for x in d) / n, 2),
            "fewer_pct": round(100 * sum(x < 0 for x in d) / n, 2),
            "more_pct": round(100 * sum(x > 0 for x in d) / n, 2),
            "mean_change": round(statistics.mean(d), 3), "median_change": statistics.median(d)}

out["all"] = {"wave1": summarise(all1), "wave2": summarise(all2), "paired": transitions(pairs)}
print(json.dumps(out, indent=1))
if len(sys.argv) > 4:
    json.dump(out, open(sys.argv[4], "w"), indent=1)
