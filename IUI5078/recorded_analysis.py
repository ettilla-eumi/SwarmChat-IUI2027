"""Reanalyse saved timing and execution observations; do not replace them with new measurements."""
import argparse
import json
import random
import statistics as st
from pathlib import Path
from common import BASE, read_csv, require, save_json
from archive_audit import groups
from paper_tables import quantile


def bootstrap(values, estimator, seed=5078):
    rng = random.Random(seed)
    samples = sorted(estimator(rng.choices(values, k=len(values))) for _ in range(10000))
    return {'estimate': estimator(values), 'percentile_95_ci': [samples[249], samples[9749]],
            'blocks': len(values), 'resamples': 10000, 'seed': seed}


def analyse():
    data = BASE.parent / 'evaluation'
    aug = data / '01_august_audit'
    nov = data / '03_new_BT'
    blocks = groups(read_csv(aug/'gazebo_153_primary.csv'), lambda r: (r['task'], r['environment'], r['scenario_seed']))
    require(len(blocks)==51, 'Expected 51 paired blocks')
    pairs = [{r['representation'][:2]:r for r in rows} for _,rows in sorted(blocks.items())]
    effects = {}
    for metric in ('robots_completed','collision_count'):
        for left,right in (('C0','C2'),('C1','C2'),('C0','C1')):
            values = [int(b[right][metric])-int(b[left][metric]) for b in pairs]
            effects[f'{metric}: {right} minus {left}'] = bootstrap(values,st.mean)
    original = groups(read_csv(aug/'recorded'/'resource_profile.csv'),lambda r:(r['representation'][:2],r['case_id']))
    med = {k:st.median(float(r['total_representation_ms']) for r in g) for k,g in original.items()}
    ids = sorted(i for m,i in med if m=='C0'); require(len(ids)==80,'Expected 80 paired profiling cases')
    old_cost = {f'C2 minus {m}':bootstrap([med['C2',i]-med[m,i] for i in ids],st.median) for m in ('C0','C1')}
    rows = read_csv(nov/'timings.csv'); require(len(rows)==9600,'Expected 9600 supplementary timing rows')
    all_times = groups(rows,lambda r:r['method']); case_times=groups(rows,lambda r:(r['method'],r['case_id']))
    times = {m:{'median_ms':st.median(int(r['total_ns']) for r in g)/1e6,
                'p95_ms':quantile([int(r['total_ns']) for r in g],.95)/1e6} for m,g in sorted(all_times.items())}
    case_med={k:st.median(int(r['total_ns'])/1e6 for r in g) for k,g in case_times.items()}
    ids=sorted(i for m,i in case_med if m=='C1');require(len(ids)==80,'Expected 80 supplementary timing cases')
    new_cost=bootstrap([case_med['C3',i]-case_med['C1',i] for i in ids],st.median)
    recorded=json.loads((nov/'timing_summary.json').read_text())
    require(abs(new_cost['estimate']-recorded['paired_C3_minus_C1_median_ms'])<1e-12,'Recorded supplementary effect mismatch')
    require(all(abs(a-b)<1e-12 for a,b in zip(new_cost['percentile_95_ci'],recorded['paired_bootstrap_95_percentile_ms'])),'Recorded supplementary bootstrap mismatch')
    return {'original_execution_effects':effects,'original_profile_effects':old_cost,
            'supplementary_recorded_times':times,'supplementary_recorded_BTplus_minus_BT':new_cost,
            'note':'August bootstrap intervals are independent recalculations with the stated seed; exact historical bootstrap seed is not established. November bootstrap matches the recorded analysis.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True);save_json(args.output,analyse());print(args.output)
