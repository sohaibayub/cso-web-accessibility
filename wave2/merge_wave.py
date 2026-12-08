#!/usr/bin/env python3
"""
Builds one results_<country>_orgs.json.gz per country from the shard result
files, in frame order, one record per URL within each country (first
occurrence kept), in the same format as the first-wave results.

    python merge_wave.py <frame_dir> <shard_dir> <out_dir>
"""
import csv, gzip, json, os, sys

frame_dir, shard_dir, out_dir = sys.argv[1:4]
os.makedirs(out_dir, exist_ok=True)
lines = {}
for name in sorted(os.listdir(shard_dir)):
    if name.endswith("_results.jsonl"):
        with open(os.path.join(shard_dir, name), encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    url = json.loads(line)["url"]
                except (json.JSONDecodeError, KeyError):
                    continue
                lines.setdefault(url, line)
print("records loaded", len(lines))
for code in ["irl", "nz", "usa", "aus", "uk"]:
    seen, n, missing = set(), 0, 0
    out = os.path.join(out_dir, f"results_{code}_orgs.json.gz")
    with open(os.path.join(frame_dir, f"{code}_orgs.csv"), encoding="utf-8") as f, \
            gzip.open(out, "wt", encoding="utf-8", compresslevel=6) as g:
        g.write("[")
        for row in csv.DictReader(f):
            url = row["url"]
            if not url.strip() or url in seen:
                continue
            seen.add(url)
            if url not in lines:
                missing += 1
                continue
            rec = json.loads(lines[url])
            rec["organization"] = row["name"]
            rec["country"] = row["country"]
            g.write(("," if n else "") + json.dumps(rec))
            n += 1
        g.write("]")
    print(code, "records", n, "missing", missing)
