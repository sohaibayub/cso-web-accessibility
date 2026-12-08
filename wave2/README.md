# Second audit wave, December 2026

Re-audit of the full five-country frame (161,220 organizations, 161,083 distinct URLs) with the same checker as the first wave (`ward/ward_civil_chunk_json.py`, unchanged). The first wave ran in June and July 2026; this wave ran on 8 December 2026 between about 15:05 and 17:25 UTC.

## Contents

| Path | What it holds |
|---|---|
| `results/results_<country>_orgs.json.gz` | One record per URL within each country, same file names and record format as `results/` at the top level |
| `wave_comparison.json` | First wave against second wave, per country and overall |
| `run_once.sh` | One timed pass over the shuffled shards, repeated until all were complete |
| `merge_wave.py` | Builds the per-country result files from the shard results |
| `compare_waves.py` | Produces `wave_comparison.json` using the definitions of `replicate_tables.py` |

The frame is the one in `frame/`. To recompute the comparison from the repository root:

```
python wave2/compare_waves.py results wave2/results replicate_tables.py
```

`python replicate_tables.py --results wave2/results` prints the second-wave value of every figure next to the first-wave value from the paper.

## How it was run

The distinct URLs of the five frames were shuffled (seed 20261208) and split into four shards, so that requests to the same host are spread out. Each shard ran in its own process with 60 threads, timeout 20 seconds, three attempts per site, and no added delay. The run was resumable and was repeated in passes of about three minutes until every shard was complete. It ran on a four-core Linux virtual machine on the laptop.

## Differences from the first wave to keep in mind

- Seven sites needed more than three minutes for their three attempts and could not finish inside a pass. They are recorded as `Timeout`: slcc.me, boltonmethodistmission.co.uk, oclgroup.co.nz, ysjournal.com, northcotetennis.com, arkansasnonprofits.org, and soffad.com.
- Malformed host names are reported by the newer HTTP library as `Error: Failed to parse: Host...`, where the first wave reported a connection error. Both count as unreachable, but they fall under "other" in the error breakdown.
- Concurrency was higher than in the first wave. HTTP 403 responses rose from 3,614 to 4,727, and part of that rise may come from bot protection reacting to the run and not from a change in the sites.

## Headline comparison

| Measure | Wave 1 | Wave 2 |
|---|---|---|
| Frame | 161,220 | 161,220 |
| Audited | 135,604 | 133,297 |
| Unreachable | 15.89% | 17.32% |
| WCAG 2.1 AA violations | 1,325,591 | 1,267,587 |
| Mean per audited site | 9.78 | 9.51 |
| Sites with no detectable violation | 1.36% | 1.73% |
| Mean under WCAG 2.2 accounting | 8.54 | 8.33 |

Of the 130,389 sites audited in both waves, 66.45% have the same violation count, 16.60% have fewer, and 16.95% have more. Between the waves 5,215 sites went from audited to unreachable and 2,908 came back.
