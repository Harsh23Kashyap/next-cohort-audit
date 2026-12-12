"""Independent saved-score policy/count and finite tie-allocation audit."""
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

def count_metrics(labels, groups, ids, target):
    selected = set(ids)
    assert len(selected) == len(ids)
    rows = []
    for a in (0,1):
        members = [i for i,g in enumerate(groups) if g == a]
        negatives = sum(labels[i] == 0 for i in members)
        positives = len(members)-negatives
        fp = sum(i in selected and labels[i] == 0 for i in members)
        tp = sum(i in selected and labels[i] == 1 for i in members)
        rows.append(dict(n=len(members), positives=positives, negatives=negatives,
                         tp=tp, fp=fp, selected=sum(i in selected for i in members), fpr=fp/negatives if negatives else None))
    return dict(groups=rows, selected=len(ids), target=target, capacity_error=len(ids)-target,
        precision=sum(r['tp'] for r in rows)/len(ids) if ids else None,
        recall=sum(r['tp'] for r in rows)/sum(labels) if sum(labels) else None,
        fpr_gap=abs(rows[0]['fpr']-rows[1]['fpr']) if all(r['fpr'] is not None for r in rows) else None)

def exact_extrema(labels, groups, ranks, k):
    # Exhaust all attainable negative-count pairs; positives fill remaining slots.
    cutoff = sorted(ranks)[k-1]
    fixed = [i for i,x in enumerate(ranks) if x < cutoff]
    ties = [i for i,x in enumerate(ranks) if x == cutoff]
    den = [sum(y == 0 and g == a for y,g in zip(labels,groups)) for a in (0,1)]
    base = [sum(labels[i] == 0 and groups[i] == a for i in fixed) for a in (0,1)]
    tn = [sum(labels[i] == 0 and groups[i] == a for i in ties) for a in (0,1)]
    tp = sum(labels[i] == 1 for i in ties)
    slots = k-len(fixed)
    low, high, feasible = None, None, 0
    # Chunk rows to bound memory even if an entire cohort has one rank.
    for x in range(tn[0]+1):
        z = np.arange(tn[1]+1, dtype=np.int64)
        valid = (slots-x-z >= 0) & (slots-x-z <= tp)
        errors = np.abs((base[0]+x)*den[1]-(base[1]+z[valid])*den[0])
        if len(errors):
            lo, hi = int(errors.min()), int(errors.max())
            low = lo if low is None else min(low, lo)
            high = hi if high is None else max(high, hi)
            feasible += len(errors)
    return low, high, den[0]*den[1], feasible

def main():
    terminal = json.loads((ROOT/'results/terminal.json').read_text())
    assert terminal['status'] == 'complete' and terminal['cells'] == 144
    cells = [json.loads(s) for s in (ROOT/'results/first-cells.jsonl').read_text().splitlines()]
    assert len(cells) == 144
    seen = set(); tie_pairs = 0; source_errors = []
    for c in cells:
        key = c['block'],c['model'],c['budget']; assert key not in seen; seen.add(key)
        r = json.loads((ROOT/f"results/scores-{c['block']}-{c['model']}.json").read_text())
        assert r['test'] == [25188+2000*c['block'],27188+2000*c['block']]
        assert r['train'][1] == r['validation'][0] and r['validation'][1] == r['test'][0]
        assert 'age' not in r['columns'] and 'duration' not in r['columns']
        labels,groups,scores,keys = r['test_labels'],r['test_groups'],r['test_scores'],r['tie_keys']
        expected_keys = [hashlib.sha256(f'capacity-20261212:{i}'.encode()).hexdigest() for i in range(*r['test'])]
        assert keys == expected_keys
        calibrated = []
        negatives = {a:np.sort([s for s,y,g in zip(r['validation_scores'],r['validation_labels'],r['validation_groups']) if y == 0 and g == a]) for a in (0,1)}
        for score,g in zip(scores,groups):
            ns = negatives[g]
            calibrated.append(float(np.count_nonzero(ns >= score)/len(ns)))
        assert calibrated == r['calibrated_rank']
        k = c['k']; assert k == int(2000*c['budget'])
        raw_order = sorted(range(2000), key=lambda i:(-scores[i],keys[i]))[:k]
        cal_order = sorted(range(2000), key=lambda i:(calibrated[i],keys[i]))[:k]
        assert c['raw']['selected_ids'] == raw_order and c['calibrated']['selected_ids'] == cal_order
        sizes = [groups.count(a) for a in (0,1)]
        quotas = [size*k/2000 for size in sizes]
        allocation = [int(q) for q in quotas]
        remaining = k-sum(allocation)
        for a in sorted((0,1),key=lambda a:(-(quotas[a]-allocation[a]),a))[:remaining]: allocation[a] += 1
        quota_order = []
        for a in (0,1):
            quota_order += sorted([i for i,g in enumerate(groups) if g == a],key=lambda i:(-scores[i],keys[i]))[:allocation[a]]
        assert quota_order == c['quota']['selected_ids']
        for name in ('raw','calibrated','quota','source'):
            p = c[name]
            if name == 'source' and p['status'] != 'complete':
                source_errors.append(dict(key=key,error=p)); continue
            assert p['metrics'] == count_metrics(labels,groups,p['selected_ids'],k), (key,name)
            if name != 'source': assert len(p['selected_ids']) == k
            else:
                expected = [i for i,(score,g) in enumerate(zip(scores,groups)) if score >= p['thresholds'][str(g)]]
                assert expected == p['selected_ids']
        low,high,den,n = exact_extrema(labels,groups,calibrated,k)
        b = c['calibrated']['tie_bounds']; tie_pairs += n
        assert (low,high,den) == (b['min_numerator'],b['max_numerator'],b['gap_denominator'])
        assert b['min_gap'] == low/den and b['max_gap'] == high/den
        assert b['min_gap']-1e-14 <= c['calibrated']['metrics']['fpr_gap'] <= b['max_gap']+1e-14
    result = dict(status='pass', cells=144, saved_score_models=16, policy_metrics_checked=576,
                  feasible_negative_count_pairs=tie_pairs, source_errors=source_errors,
                  scope='Saved-score policy decisions, counts, calibration, exact tie bounds. Does not refit predictors or independently reconstruct source fit thresholds.')
    (ROOT/'results/independent-validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__ == '__main__': main()
