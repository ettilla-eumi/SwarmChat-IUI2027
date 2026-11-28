"""IUI-only supplementary comparator. Each verifier receives only the intent and plan."""
import json
import math
import platform
import random
import statistics as st
import sys
import time
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from dataclasses import asdict
from common import digest, read_csv, require, save_csv, save_json

CONTEXT_ERRORS = frozenset({'AMBIGUOUS_REFERENCE','MISSING_MODAL_CONTEXT','LOW_ASR_CONFIDENCE',
                            'GESTURE_TARGET_UNRESOLVED','TEXT_GESTURE_MISMATCH','VOICE_GESTURE_MISMATCH','MODALITY_CONFLICT'})
METHODS = ('C0','C1','C2','C3')
CONDITION = 'IntentReferencesReady'

def hashed(obj):
    return digest(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())

class ReferenceBT:
    """Add an explicit condition to the original BT's sequence; check it against the canonical input."""
    def __init__(self, baseline):
        self.baseline = baseline

    def encode(self, plan):
        tree = ET.fromstring(self.baseline.encode(plan))
        tree.find('Sequence').insert(1, ET.Element('Condition', {'ID': CONDITION}))
        return ET.tostring(tree, encoding='unicode', short_empty_elements=True)

    def check(self, payload, plan, intent):
        original = self.baseline.validate(payload,plan)
        if not original.valid:
            return False,original.failure_code
        root=ET.fromstring(payload)
        guards=root.findall("./Sequence/Condition[@ID='IntentReferencesReady']")
        children=list(root.find('Sequence'))
        if len(guards)!=1 or len(children)<2 or children[1] is not guards[0]:
            return False,'REFERENCE_GUARD_MISSING_OR_MISPLACED'
        if intent.unresolved_fields or CONTEXT_ERRORS.intersection(intent.errors):
            return False,'REFERENCE_OR_CONTEXT_UNRESOLVED'
        return True,'OK'

def verify(key, adapter, intent, plan):
    payload=adapter.encode(plan)
    if key=='C3':
        valid,reason=adapter.check(payload,plan,intent)
    else:
        result=adapter.validate(payload,plan)
        valid,reason=result.valid,result.failure_code
    # These are the gates in the archived EvaluationEngine.run_benchmark.
    if key=='C2' and intent.errors:
        return payload,False,intent.errors[0]
    if key in ('C1','C3') and 'UNKNOWN_ROBOT' in intent.errors:
        return payload,False,'UNKNOWN_ROBOT'
    return payload,valid,reason

def run_examples(engine, adapters):
    examples=[]
    for text,mod,gesture,target,correction in [
        ('Navigate there','Voice + Gesture','POINT','','The destination is unclear. Select the target and submit again.'),
        ('Patrol W1','Voice + Gesture','POINT','W2','Your voice names W1 and your point selects W2. Choose one target and submit again.'),
        ('Patrol W1','Voice + Gesture','POINT','W1','The two inputs name W1. Review the complete planned route before forwarding.')]:
        intent=engine.normaliser.normalise(mod,text,'Navigate' if text.startswith('Navigate') else 'Patrol',[1,2,3],gesture,target,.4,120,'Open Field',.95)
        plan=engine.planner.build(intent)
        _,accepted,code=verify('C2',adapters['C2'],intent,plan)
        examples.append({'illustration':text,'source':'scripted transcript and pointing token','gesture':gesture,'pointed_at':target,'context':'Open Field; robots 1, 2, 3; speed 0.4; duration 120','errors':intent.errors,'first_gate_code':code,'accepted':accepted,'possible_message':correction})
    require([r['accepted'] for r in examples]==[False,False,True],'Example results changed')
    return examples

def run_comparison(engine, module, recorded, out):
    out.mkdir()
    byname=module.ADAPTERS
    adapters=dict(zip(METHODS[:3],(byname[cls.name] for cls in (module.GenericObjectAdapter,module.BehaviorTreeAdapter,module.SwarmChatMotionGrammarAdapter))))
    adapters['C3']=ReferenceBT(adapters['C1'])
    cases=engine.benchmark_cases()
    require(len(cases)==400 and len({c['case_id'] for c in cases})==400,'Invalid case set')
    original={(r['case_id'],r['representation'][:2]):r for r in read_csv(recorded/'representation_results.csv')}
    require(len(original)==1200,'Historical benchmark keys incomplete')
    contexts=[]; decisions=[]; timings=[]; paired_inputs=[]; matches=0
    with (out/'representations.jsonl').open('w') as payloads:
        for c in cases:
            i=engine._intent_for_case(c); p=engine.planner.build(i)
            inp={'intent':asdict(i),'plan':asdict(p)}; fingerprint=hashed(inp)
            contexts.append(dict(case_id=c['case_id'],input_sha256=fingerprint,**inp))
            for key,adapter in adapters.items():
                payload,accepted,reason=verify(key,adapter,i,p)
                row={'case_id':c['case_id'],'task':c['task'],'level':c['ambiguity_level'],'method':key,'expected':int(c['expected_valid']),
                     'accepted':int(accepted),'correct':int(accepted==c['expected_valid']),'reason':reason,'input_sha256':fingerprint}
                decisions.append(row)
                payloads.write(json.dumps({'case_id':c['case_id'],'method':key,'payload':payload,'input_sha256':fingerprint})+'\n')
                if key in METHODS[:3]:
                    old=original[(c['case_id'],key)]
                    fields=(old['task'],old['surface_variant'],old['ambiguity_level'],int(old['expected_valid']),int(old['actual_valid']),old['failure_code'],int(old['representation_bytes']),int(old['representation_node_count']))
                    measured=(c['task'],c['surface_variant'],c['ambiguity_level'],row['expected'],row['accepted'],reason,module.serialised_size(payload),adapter.node_count(payload))
                    require(fields==measured,f'Historical comparator differs at {c["case_id"]} {key} {fields} != {measured}')
                    matches+=1
            require(hashed({'intent':asdict(i),'plan':asdict(p)})==fingerprint,'Input mutated during comparison')
            if c['surface_variant']=='V1':paired_inputs.append((c,i,p))
    save_json(out/'cases.json',cases);save_csv(out/'decisions.csv',decisions)
    with (out/'canonical_inputs.jsonl').open('w') as f:
        for ctx in contexts:f.write(json.dumps(ctx,sort_keys=True)+'\n')
    summary=[]
    for key in METHODS:
        for level in ['ALL','A0','A1','A2','A3']:
            g=[r for r in decisions if r['method']==key and (level=='ALL' or r['level']==level)]
            valid=[r for r in g if r['expected']];invalid=[r for r in g if not r['expected']]
            summary.append({'method':key,'level':level,'cases':len(g),'correct':sum(r['correct'] for r in g),'valid_accepted':sum(r['accepted'] for r in valid),
                            'invalid_rejected':sum(1-r['accepted'] for r in invalid),'false_rejects':sum(1-r['accepted'] for r in valid),'false_accepts':sum(r['accepted'] for r in invalid)})
    save_csv(out/'decision_summary.csv',summary)
    # Time the complete encode-through-decision path, excluding shared normalisation and planning.
    # Measure each method on the identical plan; shuffle method order within every repetition.
    rng=random.Random(5078)
    for c,i,p in paired_inputs:
        for rep in range(-4,31):
            order=list(METHODS);rng.shuffle(order)
            for pos,key in enumerate(order,1):
                adapter=adapters[key]
                start=time.perf_counter_ns()
                _,accepted,_=verify(key,adapter,i,p)
                elapsed=time.perf_counter_ns()-start
                if rep>0:
                    timings.append({'case_id':c['case_id'],'method':key,'repetition':rep,'order':pos,'total_ns':elapsed,'accepted':int(accepted)})
    require(len(timings)==9600,'Incomplete new timing grid')
    save_csv(out/'timings.csv',timings)
    by=defaultdict(list)
    for row in timings:by[row['method'],row['case_id']].append(row['total_ns']/1e6)
    ids=sorted(c['case_id'] for c,_,_ in paired_inputs)
    diff=[st.median(by['C3',k])-st.median(by['C1',k]) for k in ids]
    rng=random.Random(5078); boot=sorted(st.median(rng.choices(diff,k=len(diff))) for _ in range(10000))
    timing={'unit':'milliseconds','scope':'encode and full verification decision; no shared planning, allocation tracing, ROS or robot motion',
            'per_method_median_over_repetitions':{m:st.median(r['total_ns'] for r in timings if r['method']==m)/1e6 for m in METHODS},
            'paired_C3_minus_C1_median_ms':st.median(diff),'paired_bootstrap_95_percentile_ms':[boot[249],boot[9749]],'paired_cases':len(diff),'resamples':10000}
    save_json(out/'timing_summary.json',timing);save_json(out/'worked_examples.json',run_examples(engine,adapters))
    # A case-independent guard should react to evidence even on a previously acceptable command.
    from copy import deepcopy
    _,base,plan=paired_inputs[0]; guarded=adapters['C3']; good=guarded.encode(plan); probes=[]
    for label in ('clean','unresolved_only','context_only','missing_guard','duplicate_guard','misplaced_guard'):
        i=deepcopy(base); tree=ET.fromstring(good); seq=tree.find('Sequence'); node=seq[1]
        if label=='unresolved_only':i.unresolved_fields=['waypoints']
        if label=='context_only':i.errors=['MODALITY_CONFLICT']
        if label=='missing_guard':seq.remove(node)
        if label=='duplicate_guard':seq.append(deepcopy(node))
        if label=='misplaced_guard':seq.remove(node);seq.append(node)
        accepted,why=guarded.check(ET.tostring(tree,encoding='unicode'),plan,i)
        require(accepted==(label=='clean'),f'Guard probe failed: {label}')
        probes.append(dict(probe=label,accepted=accepted,reason=why))
    save_json(out/'guard_probes.json',probes)
    details={'status':'new supplementary offline experiment','python':sys.version,'platform':platform.platform(),'cpu':platform.processor() or platform.machine(),
             'case_file_hash':hashed(cases),'labels_hash':hashed({c['case_id']:c['expected_valid'] for c in cases}),
             'archived_baseline_rows_matched':matches,'matched_fields':['ID','method','task','variant','level','label','decision','failure code','payload size','node count'],
             'distinct_texts_by_level':{a:len({c['text'] for c in cases if c['ambiguity_level']==a}) for a in ('A0','A1','A2','A3')},
             'timing_seed':5078,'warmups':5,'measured_reps':30,'matched_cases':80,'n_decisions':len(decisions),'n_timings':len(timings),
             'input_provenance':'Canonical inputs and plans regenerated with the archived implementation. The August benchmark CSV stores result fields but not full serialized input objects.'}
    save_json(out/'run_metadata.json',details)
    return details,summary,timing
