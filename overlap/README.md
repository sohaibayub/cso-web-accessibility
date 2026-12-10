# Overlap with traffic-based lists

How much of the evaluation frame also appears in the lists that traffic-based accessibility studies draw their sites from.

## Result

| Group | Records | In Tranco top 1M | In CrUX top 1M | In either |
|---|---|---|---|---|
| Whole frame | 161,220 | 8.70% | 4.53% | 8.93% |
| Organizations on their own domain | 152,178 | 4.98% | 2.11% | 5.19% |
| Organizations on a shared domain | 9,042 | 71.30% | 45.28% | 71.95% |

A shared domain is a registrable domain used by more than one organization in the frame, for example a hosting platform or a parent body. These match because the platform is popular, not the organization. For organizations on their own domain, the share in either list is 22.15 percent in the United States frame and between 1.12 and 3.57 percent in the other four countries. `overlap.json` holds all figures, including the breakdown by country.

## Method

Each frame record is reduced to its host (without a leading `www.`) and to its registrable domain, using the Public Suffix List with private suffixes included. A record counts as present in Tranco when its host or its registrable domain is in the list, and as present in the Chrome UX Report (CrUX) list when its registrable domain matches the registrable domain of a listed origin. The frame is deduplicated by exact URL within each country, as elsewhere in this repository.

## Lists used

| List | Version |
|---|---|
| Tranco top one million domains | daily list downloaded on 8 December 2026 from https://tranco-list.eu |
| CrUX top one million origins | November 2026 (`202611`), from https://github.com/zakird/crux-top-lists |
| Public Suffix List | downloaded on 8 December 2026 from https://publicsuffix.org |

The lists are not stored here. Later versions will give slightly different figures.

## Running it

```
pip install tldextract
python overlap/overlap.py frame top-1m.csv current.csv.gz /full/path/to/public_suffix_list.dat overlap/overlap.json
```

`top-1m.csv` is the unzipped Tranco list and `current.csv.gz` is the CrUX file `data/global/current.csv.gz`. The path to the Public Suffix List must be absolute.
