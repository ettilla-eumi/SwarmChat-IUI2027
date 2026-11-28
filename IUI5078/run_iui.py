#!/usr/bin/env python3
"""Validate the recovered August evidence and run the camera-ready BT comparison offline."""
import argparse
import csv
import json
import logging
import platform
import sys
import uuid
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from common import BASE, SOURCE_HASH, digest, load_engine, read_csv, require, save_json
from archive_audit import archive_tables
from comparison import run_comparison
from paper_tables import write_paper_tables

def compare_rows(old, new, ignore, keys):
    original=read_csv(old); repeat=read_csv(new)
    fields=[k for k in original[0] if k not in ignore]
    require(set(fields)<=set(repeat[0]),f'Missing columns: {new.name}')
    def index(rows):
        data={tuple(r[k] for k in keys):tuple(r[k] for k in fields) for r in rows}
        require(len(data)==len(rows),f'Duplicate keys: {new.name}')
        return data
    a=index(original);b=index(repeat)
    require(a==b,f'Historical row mismatch in {new.name}: {sum(1 for k in a.keys()|b.keys() if a.get(k)!=b.get(k))}')
    return {'matched_rows':len(a),'matched_columns':fields,'key':keys}

def run(folder, repeat_cost):
    a=archive_tables(folder/'01_august_audit'); recorded=folder/'01_august_audit'/'recorded'
    write_paper_tables(folder/'01_august_audit')
    logging.info('August: %d scheduled trials, %d matched three-method blocks.',a['execution']['scheduled_ids'],a['execution']['version_consistent_blocks'])
    m,e=load_engine('offline_v22.py',folder/'02_regenerated'/'v22')
    _,final=load_engine('offline_final_ablation.py',folder/'02_regenerated'/'final_ablation')
    work=[(e,e.run_grammar_coverage,'grammar_coverage_matrix.csv',['test_id']),
          (e,e.run_benchmark,'representation_results.csv',['case_id','representation']),
          (e,e.run_fuzzing,'fuzzing_results.csv',['fuzz_id']),
          (e,e.run_multimodal_equivalence,'multimodal_equivalence.csv',['case_id','modality','repetition']),
          (final,final.run_ablation,'ablation_results.csv',['case_id','variant'])]
    comparisons={}
    for engine,method,name,keys in work:
        method()
        comparisons[name]=compare_rows(recorded/name,engine.root/name,
            {'timestamp','run_id','normalisation_ms','encode_ms','parse_validate_ms'},keys)
        logging.info('Reproduced %s: %s recorded rows.',name,comparisons[name]['matched_rows'])
    if repeat_cost:
        e.run_profile_suite()
        comparisons['resource_profile.csv']=compare_rows(recorded/'resource_profile.csv',e.profile_path,
            {'timestamp','run_id','planner_ms','encode_ms','parse_validate_ms','total_representation_ms','rss_before_mb','rss_after_mb','rss_delta_mb','peak_python_allocation_kb'},
            ['case_id','representation','repetition'])
    save_json(folder/'02_regenerated'/'row_checks.json',comparisons)
    details,summary,timing=run_comparison(e,m,recorded,folder/'03_new_BT')
    logging.info('New comparison: %d decisions. Matched %d original method rows. %d new timing measurements.',
                 details['n_decisions'],details['archived_baseline_rows_matched'],details['n_timings'])
    for row in summary:
        if row['level']=='ALL':logging.info('%s: %d/%d correct.',row['method'],row['correct'],row['cases'])
    logging.info('BT with guard minus original BT, paired median: %.6f ms.',timing['paired_C3_minus_C1_median_ms'])
    save_json(folder/'summary.json',{'status':'COMPLETE','utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,'platform':platform.platform(),
               'source_sha256':SOURCE_HASH,'script_sha256':{p.name:digest(p.read_bytes()) for p in sorted(BASE.glob('*.py'))},
               'august_units':a['units'],'august_paired_execution':a['execution']['aggregate'][:3],'august_execution_p':a['execution']['primary_p'],
               'historical_row_checks':{k:v['matched_rows'] for k,v in comparisons.items()},'august_profiling_retimed':repeat_cost,
               'new_decisions':[r for r in summary if r['level']=='ALL'],'new_timing':timing,'new_metadata':details})

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-parent',type=Path,default=Path.home()/'Downloads')
    parser.add_argument('--repeat-original-cost',action='store_true',help='Additionally remeasure the original three-method Study 3 protocol.')
    args=parser.parse_args()
    parent=args.output_parent.expanduser().resolve();parent.mkdir(parents=True,exist_ok=True)
    suffix=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid.uuid4().hex[:6]
    folder=parent/('IUI5078_run_'+suffix);folder.mkdir()
    logging.basicConfig(level=logging.INFO,format='%(message)s',handlers=[logging.FileHandler(folder/'run.log'),logging.StreamHandler(sys.stdout)])
    logging.info('Working folder: %s',folder)
    success=False
    try:
        run(folder,args.repeat_original_cost);success=True
    except Exception:
        logging.exception('INCOMPLETE. See the diagnostic log.')
        save_json(folder/'status.json',{'status':'INCOMPLETE','see':'run.log'})
    logging.shutdown()
    checks={p.relative_to(folder).as_posix():digest(p.read_bytes()) for p in sorted(folder.rglob('*')) if p.is_file()}
    save_json(folder/'checksums.json',checks)
    path=folder.with_suffix('.zip')
    with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(folder.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(folder))
    print(('COMPLETE — ' if success else 'INCOMPLETE — ')+'output archive: '+str(path))
    return 0 if success else 1

if __name__=='__main__':
    sys.exit(main())
