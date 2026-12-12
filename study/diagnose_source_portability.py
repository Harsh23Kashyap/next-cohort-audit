"""Post-run portability diagnostic after CI replay disagreement; no predictor refit or source changes."""
import importlib.util
import json
import logging
import sys
import types
import warnings
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]

def main():
    prefix='reference_aequitas'
    for suffix in ['', '.flow', '.flow.methods', '.flow.methods.postprocessing']:
        module=types.ModuleType(prefix+suffix);module.__path__=[];sys.modules[prefix+suffix]=module
    utils=types.ModuleType(prefix+'.flow.utils');utils.create_logger=logging.getLogger;sys.modules[utils.__name__]=utils
    for name in ['postprocessing','threshold','balanced_group_threshold']:
        fullname=prefix+'.flow.methods.postprocessing.'+name
        spec=importlib.util.spec_from_file_location(fullname,ROOT/f'inputs/upstream/{name}.py')
        module=importlib.util.module_from_spec(spec);sys.modules[fullname]=module;spec.loader.exec_module(module)
    Source=module.BalancedGroupThreshold
    cells=[json.loads(s) for s in (ROOT/'results/first-cells.jsonl').read_text().splitlines()]
    checked=0; mismatches=[]
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        for c in cells:
            r=json.loads((ROOT/f"results/scores-{c['block']}-{c['model']}.json").read_text())
            fitted=Source('top_pct',c['budget'],'fpr',alpha=1)
            fitted.fit(pd.DataFrame(index=range(4000)),pd.Series(r['validation_scores']),pd.Series(r['validation_labels']),pd.Series(r['validation_groups']))
            actual_thresholds={str(g):float(t.threshold_value) for g,t in fitted.thresholds.items()}
            pred=fitted.transform(pd.DataFrame(index=range(2000)),pd.Series(r['test_scores']),pd.Series(r['test_groups'])).sort_index()
            actual_ids=np.flatnonzero(pred.to_numpy()==1).tolist()
            if actual_thresholds!=c['source']['thresholds'] or actual_ids!=c['source']['selected_ids']:
                mismatches.append(dict(block=c['block'],model=c['model'],budget=c['budget'],expected_thresholds=c['source']['thresholds'],actual_thresholds=actual_thresholds,expected_selected=len(c['source']['selected_ids']),actual_selected=len(actual_ids),changed_decisions=len(set(actual_ids)^set(c['source']['selected_ids']))))
            checked+=1
    out=dict(status='matches' if not mismatches else 'drift_observed',mismatches=mismatches,environment=dict(python=sys.version,numpy=np.__version__,pandas=pd.__version__,platform=__import__('platform').platform(),machine=__import__('platform').machine()),source_conditions=checked,scope='Full pinned modules with logging-only import shim exactly replay frozen AST results from saved predictor scores. Not an independent fairness algorithm or fresh predictor fit.')
    (ROOT/'results/source-portability-diagnostic.json').write_text(json.dumps(out,indent=2)+'\n');print(out)

if __name__=='__main__':main()
