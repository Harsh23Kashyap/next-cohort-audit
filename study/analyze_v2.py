"""Reporting repair: preserve undefined precision rather than averaging None. Primary unchanged."""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]

def main():
    cells = [json.loads(s) for s in (ROOT/'results/first-cells.jsonl').read_text().splitlines()]
    rows = sorted([c for c in cells if c['model'] == 'logistic' and c['budget'] == .1],key=lambda c:c['block'])
    assert len(rows) == 8
    diff = np.array([c['calibrated']['metrics']['fpr_gap']-c['raw']['metrics']['fpr_gap'] for c in rows])
    rng = np.random.default_rng(20261212)
    bootstrap = diff[rng.integers(0,8,size=(20000,8))].mean(axis=1)
    primary = dict(model='logistic', budget=.1, blocks=8, difference='calibrated minus raw absolute FPR gap',
        paired_difference=diff.tolist(), mean=float(diff.mean()), ci95=np.quantile(bootstrap,[.025,.975]).tolist(),
        limitations='Historical correlated expanding-training windows; eight ordered blocks; one dataset; not a population or policy guarantee.')
    secondary = []
    for model in ['logistic','histogram']:
        for b in [.01,.02,.05,.1,.15,.2,.3,.4,.5]:
            cohort = [c for c in cells if c['model'] == model and c['budget'] == b]
            for policy in ['raw','calibrated','quota','source']:
                complete = [c[policy]['metrics'] for c in cohort if policy != 'source' or c[policy]['status']=='complete']
                secondary.append(dict(model=model,budget=b,policy=policy,complete_blocks=len(complete),
                    mean_fpr_gap=float(np.mean([m['fpr_gap'] for m in complete])) if complete else None,
                    mean_precision=float(np.mean([m['precision'] for m in complete])) if complete and all(m['precision'] is not None for m in complete) else None,
                    precision_defined_blocks=sum(m['precision'] is not None for m in complete),
                    mean_recall=float(np.mean([m['recall'] for m in complete])) if complete else None,
                    mean_absolute_capacity_error=float(np.mean([abs(m['capacity_error']) for m in complete])) if complete else None))
    data=dict(primary=primary,secondary=secondary,source_errors=[dict(block=c['block'],model=c['model'],budget=c['budget'],error=c['source']) for c in cells if c['source']['status']!='complete'],
        tie_cutoffs_with_multiple_records=sum(c['calibrated']['tie_bounds']['tied_count']>1 for c in cells),
        maximum_tie_gap_width=max(c['calibrated']['tie_bounds']['max_gap']-c['calibrated']['tie_bounds']['min_gap'] for c in cells))
    (ROOT/'results/summary.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data,indent=2))

if __name__=='__main__': main()
