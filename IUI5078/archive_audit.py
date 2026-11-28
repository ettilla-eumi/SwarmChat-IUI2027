"""Rebuild manuscript denominators from the historical files, keeping the source of every selected trial."""
import csv
import io
import math
import statistics as st
import tarfile
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from common import ARCHIVE_HASH, BASE, SOURCE_HASH, digest, read_csv, require, save_csv, save_json

METHODS = ('C0', 'C1', 'C2')
TERMINALS = {'task_success','partial_execution','task_failed','executor_error'}
EXPERIMENT = 'logs/swarmchat_iui/iui_20260807_201558/'
FINAL_ABL = 'logs/swarmchat_iui/iui_20260808_012127/ablation_results.csv'

def q_stat(rows):
    k = len(rows[0])
    cols = [sum(col) for col in zip(*rows)]
    total = sum(cols)
    denominator = k * total - sum(sum(row)**2 for row in rows)
    return (k-1)*(k*sum(c*c for c in cols)-total**2)/denominator if denominator else None

def groups(rows, key):
    out = defaultdict(list)
    for row in rows:
        out[key(row)].append(row)
    return out

def select_execution(schedule, entries, out):
    ids = {r['trial_id']: r for r in schedule}
    require(set(ids)=={f'GZ_{i:03d}' for i in range(1,181)} and len(schedule)==180,'Incomplete schedule')
    attempts = []
    eligible = defaultdict(list)
    for path, line, row in entries:
        trial = row.get('trial_id','')
        if trial not in ids or row.get('event') not in TERMINALS:
            continue
        require(row.get('success') in ('0','1'),f'Terminal without outcome: {trial}')
        candidate = {**row,'archive_member':path,'csv_line':line}
        eligible[trial].append(candidate)
    require(set(eligible)==set(ids),'Some scheduled trials have no terminal event')
    ledger=[]
    for trial in sorted(ids):
        rows=sorted(eligible[trial], key=lambda r: datetime.fromisoformat(r['timestamp']))
        require(len(rows)<2 or rows[-1]['timestamp']!=rows[-2]['timestamp'],f'Tied latest terminal: {trial}')
        last=rows[-1]
        for key,skey in [('task','task'),('environment','environment'),('representation','representation'),('scenario_seed','seed')]:
            require(last[key]==ids[trial][skey],f'Schedule differs for {trial}: {key}')
        require(last['source']=='gazebo_odom' and int(last['required_robots'])==10 and last['code_version'],f'Unexpected evidence for {trial}')
        ledger.append(last)
        for row in rows:
            attempts.append({k:row[k] for k in ('trial_id','event','timestamp','archive_member','csv_line')} | {'latest_terminal':int(row is last)})
    blocks=groups(ledger,lambda r:(r['task'],r['environment'],r['scenario_seed']))
    require(len(blocks)==60,'Expected 60 complete triplets')
    block_rows=[]; paired=[]
    for (task,env,seed), rows in sorted(blocks.items()):
        by={r['representation'][:2]:r for r in rows}
        require(len(rows)==3 and set(by)==set(METHODS),'Missing representation in triplet')
        keep=len({r['code_version'] for r in rows})==1
        if keep: paired.extend(rows)
        block_rows.append({'task':task,'environment':env,'seed':seed,'same_executor':int(keep),
                           **{k+'_version':by[k]['code_version'] for k in METHODS},
                           **{k+'_trial':by[k]['trial_id'] for k in METHODS}})
    save_csv(out/'all_eligible_terminal_events.csv',attempts)
    # Early versions added fields over time. Export an identical explicit schema for the 180 selected rows.
    fields='trial_id task environment scenario_seed representation code_version timestamp event source success robots_completed required_robots collision_count first_motion_latency_s elapsed_s timeout deadlock reason archive_member csv_line'.split()
    save_csv(out/'gazebo_180_ledger.csv',({k:r[k] for k in fields} for r in ledger))
    save_csv(out/'executor_blocks.csv',block_rows)
    save_csv(out/'gazebo_153_primary.csv',({k:r[k] for k in fields} for r in paired))
    table=[]
    for scope,pool in [('primary_51',paired),('descriptive_60',ledger)]:
        for method in METHODS:
            sub=[r for r in pool if r['representation'][:2]==method]
            for task in ['ALL','Navigate','Patrol','Search','Rescue']:
                g=[r for r in sub if task=='ALL' or r['task']==task]
                table.append({'scope':scope,'method':method,'task':task,'trials':len(g),'full_success':sum(int(r['success']) for r in g),
                              'completed_robots':sum(int(r['robots_completed']) for r in g),'assigned_robots':sum(int(r['required_robots']) for r in g),
                              'collision_events':sum(int(r['collision_count']) for r in g)})
    save_csv(out/'execution_summary.csv',table)
    full=groups(paired,lambda r:(r['task'],r['environment'],r['scenario_seed']))
    q=q_stat([[int(r['success']) for r in sorted(g,key=lambda r:r['representation'])] for g in full.values()])
    return {'eligible_terminal_records':len(attempts),'scheduled_ids':len(ledger),'version_labels':dict(Counter(r['code_version'] for r in ledger)),
            'version_consistent_blocks':len(full),'primary_Q_df2':q,'primary_p':math.exp(-q/2),'aggregate':[r for r in table if r['task']=='ALL']}

def archive_tables(out):
    out.mkdir(); records=out/'recorded'; records.mkdir()
    provenance = __import__('json').loads((BASE/'PROVENANCE.json').read_text())
    spec = provenance['gazebo_archive']
    chunks = []
    for part in spec['parts']:
        b = (BASE/'archives'/part['file']).read_bytes()
        require(len(b)==part['bytes'] and digest(b)==part['sha256'], 'Archive part integrity failure')
        chunks.append(b)
    raw = b''.join(chunks)
    require(digest(raw)==spec['released_sha256'], 'Reassembled archive checksum mismatch')
    hashes = {'released_gazebo_archive': digest(raw), 'original_gazebo_archive': spec['original_sha256']}
    files=['representation_results.csv','grammar_coverage_matrix.csv','fuzzing_results.csv','multimodal_equivalence.csv','resource_profile.csv',
           'formal_gazebo_trial_schedule.csv','experiment_manifest.json','factor_matrix.csv','behaviour_tree_baseline_spec.json','swarmchat_motion_grammar.ebnf','failure_taxonomy.json']
    entries=[]
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r|gz') as archive:
        for member in archive:
            if not member.isfile():continue
            if member.name in {EXPERIMENT+f for f in files}:
                (records/Path(member.name).name).write_bytes(archive.extractfile(member).read())
            elif member.name.startswith('logs/swarmchat_iui_execution/') and member.name.endswith('/execution_metrics.csv'):
                data=archive.extractfile(member).read().decode('utf-8-sig')
                entries.extend((member.name,i,r) for i,r in enumerate(csv.DictReader(io.StringIO(data)),2))
    ablation = (BASE.parent/'evaluation'/'01_august_audit'/'recorded'/'ablation_results.csv').read_bytes()
    require(digest(ablation)==provenance['final_ablation']['released_csv_sha256'], 'Final ablation CSV checksum mismatch')
    (records/'ablation_results.csv').write_bytes(ablation)
    require(all((records/f).is_file() for f in files),'Missing archived table')
    stats={'archives_sha256':hashes,'execution':select_execution(read_csv(records/'formal_gazebo_trial_schedule.csv'),entries,out)}
    bench=read_csv(records/'representation_results.csv'); ab=read_csv(records/'ablation_results.csv')
    gr=read_csv(records/'grammar_coverage_matrix.csv'); fuzz=read_csv(records/'fuzzing_results.csv')
    mm=read_csv(records/'multimodal_equivalence.csv'); prof=read_csv(records/'resource_profile.csv')
    stats['units']={'coverage':len(gr),'benchmark':len(bench),'ablation':len(ab),'fuzzing':len(fuzz),'multimodal':len(mm),'profile':len(prof)}
    summary=[]
    for field, rows, key, dec in [('benchmark',bench,'representation','actual_valid'),('ablation',ab,'variant','dispatch_ready')]:
        for name,g in groups(rows,lambda r:r[key]).items():
            v=[r for r in g if r['expected_valid']=='1']; iv=[r for r in g if r['expected_valid']=='0']
            summary.append({'suite':field,'method':name,'cases':len(g),'correct':sum(r[dec]==r['expected_valid'] for r in g),
                            'valid_total':len(v),'valid_accepted':sum(r[dec]=='1' for r in v),'invalid_total':len(iv),'invalid_rejected':sum(r[dec]=='0' for r in iv)})
    stats['coverage_pass']=sum(int(r['test_pass']) for r in gr)
    stats['fuzz']={k:{'detected':sum(int(r['detected']) for r in g),'rows':len(g),'crashed':sum(int(r['crashed']) for r in g)} for k,g in groups(fuzz,lambda r:r['representation'][:2]).items()}
    stats['modality_equivalent']={k:sum(int(r['equivalent_to_gold']) for r in g) for k,g in groups(mm,lambda r:r['modality']).items()}
    times={}
    for method,g in groups(prof,lambda r:r['representation'][:2]).items():
        by=groups(g,lambda r:r['case_id'])
        require(len(by)==80 and all({r['repetition'] for r in v}=={str(i) for i in range(1,31)} and len(v)==30 for v in by.values()),'Incomplete historical timing grid')
        times[method]={k:st.median(float(r['total_representation_ms']) for r in rows) for k,rows in by.items()}
    stats['historical_median_total_ms']={k:st.median(float(r['total_representation_ms']) for r in g) for k,g in groups(prof,lambda r:r['representation'][:2]).items()}
    stats['historical_paired_SC_minus_generic_ms']=st.median(times['C2'][i]-times['C0'][i] for i in times['C0'])
    stats['historical_paired_SC_minus_BT_ms']=st.median(times['C2'][i]-times['C1'][i] for i in times['C1'])
    stats['decisions']=summary
    save_csv(out/'historical_decisions.csv',summary)
    save_json(out/'audit.json',stats)
    return stats
