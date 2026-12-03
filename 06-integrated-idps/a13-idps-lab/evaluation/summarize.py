#!/usr/bin/env python3
"""Recompute selected run metrics; no network, agents, or raw logs are required."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

def summarize(rows):
    groups = defaultdict(list)
    seen = set()
    for row in rows:
        rid = row['run_id']
        if rid in seen:
            raise ValueError('Duplicate run_id: ' + rid)
        seen.add(rid)
        if row['cell'] not in ('TP', 'FP', 'FN', 'TN'):
            raise ValueError('Unsupported evaluation cell: ' + row['cell'])
        groups[(row['focus'], row['purpose'], row['baseline_id'])].append(row)
    result = []
    for (focus, purpose, baseline), runs in sorted(groups.items()):
        c = Counter(r['cell'] for r in runs)
        tp, fp, fn, tn = (c[k] for k in ('TP','FP','FN','TN'))
        ratio = lambda n, d: n / d if d else None
        result.append(dict(focus=focus, purpose=purpose, baseline_id=baseline,
                           runs=len(runs), TP=tp, FP=fp, FN=fn, TN=tn,
                           precision=ratio(tp,tp+fp), recall=ratio(tp,tp+fn),
                           f1=ratio(2*tp,2*tp+fp+fn), fpr=ratio(fp,fp+tn)))
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=Path(__file__).parent/'data/selected-runs.json')
    parser.add_argument('--format', choices=['json','csv'], default='json')
    args = parser.parse_args()
    result = summarize(json.loads(args.input.read_text(encoding='utf-8')))
    if args.format == 'json':
        print(json.dumps(result,indent=2))
    else:
        import sys
        writer = csv.DictWriter(sys.stdout, fieldnames=list(result[0]) if result else ['focus'])
        writer.writeheader()
        writer.writerows(result)
if __name__ == '__main__':
    main()
