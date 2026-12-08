#!/bin/bash
# one timed pass over all shards; safe to repeat, each shard resumes from its own results file
cd "$(dirname "$0")"
SECS=${1:-160}; WORKERS=${2:-100}
for i in 0 1 2 3; do
  timeout $SECS python3 ward_civil_chunk_json.py shard_$i.csv --workers $WORKERS --delay 0 > log_$i.txt 2>&1 &
done
wait
cat shard_*_results.jsonl 2>/dev/null | wc -l
