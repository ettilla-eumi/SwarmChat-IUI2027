"""Reanalysis of August outputs. Friedman tests here always have three conditions (two df)."""
import itertools
import math
import random
import statistics as st
from collections import Counter
from common import read_csv, save_csv, require
from archive_audit import groups, q_stat

METHODS=('C0','C1','C2')
def ranks(values):
    order=sorted(range(len(values)),key=values.__getitem__)
    result=[0.0]*len(values); i=0
    while i<len(order):
        j=i+1
        while j<len(order) and values[order[i]]==values[order[j]]:j+=1
        for at in order[i:j]: result[at]=(i+j+1)/2
        i=j
    return result

def friedman(triples):
    n=len(triples); cols=[0.,0.,0.]; ties=0
    for v in triples:
        require(len(v)==3,'Friedman requires complete triples')
        for j,r in enumerate(ranks(v)):cols[j]+=r
        ties+=sum(t**3-t for t in Counter(v).values())
    correction=1-ties/(24*n)
    if not correction:return 0.,1.
    chi=max(0.,(sum(x*x for x in cols)/n-12*n)/correction)
    return chi,math.exp(-chi/2)

def signrank_p(v):
    nonzero=[x for x in v if x!=0]
    if not nonzero:return 1.
    rank=ranks([abs(x) for x in nonzero])
    z=sum(math.copysign(r,x) for r,x in zip(rank,nonzero))/math.sqrt(sum(r*r for r in rank))
    return math.erfc(abs(z)/math.sqrt(2))

def exact_mcnemar(a,b):
    left=sum(x>y for x,y in zip(a,b));right=sum(y>x for x,y in zip(a,b)); n=left+right
    if not n:return 1.
    return min(1.,2*sum(math.comb(n,j) for j in range(min(left,right)+1))/2**n)

def holm(pvals):
    n=len(pvals); adjusted={};floor=0.
    for i,(label,p) in enumerate(sorted(pvals.items(),key=lambda x:x[1])):
        floor=max(floor,min(1.,(n-i)*p));adjusted[label]=floor
    return adjusted

def quantile(data,q):
    a=sorted(data);x=(len(a)-1)*q;lo=math.floor(x);hi=math.ceil(x)
    return a[lo]+(a[hi]-a[lo])*(x-lo)

def write_paper_tables(out):
    rec=out/'recorded'; profile=read_csv(rec/'resource_profile.csv')
    def percase(group):return st.median(float(r['total_representation_ms']) for r in group)
    methods=groups(profile,lambda r:r['representation'][:2]); profile_stats=[];case_times={}
    for k,g in methods.items():
        case_times[k]={i:percase(v) for i,v in groups(g,lambda r:r['case_id']).items()}
        def vals(f):return [float(r[f]) for r in g]
        row={'method':k,'measured':len(g)}
        for f in ('encode_ms','parse_validate_ms','total_representation_ms'):
            vv=vals(f);row[f+'_median']=st.median(vv);row[f+'_p95']=quantile(vv,.95)
        for f in ('peak_python_allocation_kb','rss_delta_mb','representation_bytes','representation_node_count'):
            vv=[float(r[f]) for r in g if r[f]!=''];row[f+'_median']=st.median(vv) if vv else ''
        profile_stats.append(row)
    save_csv(out/'table7_profile.csv',profile_stats)
    tests=[];pairs=[]
    def compare(scope,metric,triples,binary=False):
        n=len(triples);stat=q_stat(triples) if binary else friedman(triples)[0]
        p=math.exp(-stat/2) if stat is not None else 1.
        tests.append({'scope':scope,'metric':metric,'blocks':n,'test':'Cochran Q' if binary else 'Friedman','df':2,'statistic':stat,'p':p})
        values={}
        for i,j in itertools.combinations(range(3),2):
            a,b=zip(*[(r[i],r[j]) for r in triples])
            p=exact_mcnemar(a,b) if binary else signrank_p([y-x for x,y in zip(a,b)])
            values[METHODS[j]+' minus '+METHODS[i]]=p
        for label,padj in holm(values).items():
            pairs.append(dict(scope=scope,metric=metric,contrast=label,p=values[label],holm_p=padj))
    bench=groups(read_csv(rec/'representation_results.csv'),lambda r:r['case_id'])
    compare('Study1_400','correct_decision',[[int(r['actual_valid']==r['expected_valid']) for r in sorted(g,key=lambda r:r['representation'])] for g in bench.values()],True)
    ab=groups(read_csv(rec/'ablation_results.csv'),lambda r:r['variant'])
    correct={k:{r['case_id']:int(r['expected_valid']==r['dispatch_ready']) for r in g} for k,g in ab.items()}
    full=correct['FULL_SC']; pvals={k:exact_mcnemar([full[i] for i in sorted(full)],[v[i] for i in sorted(full)]) for k,v in correct.items() if k!='FULL_SC'}
    for k,v in holm(pvals).items():pairs.append(dict(scope='Study1_ablation_400',metric='dispatch_correct',contrast=k+' vs FULL_SC',p=pvals[k],holm_p=v))
    for file,scope in [('gazebo_153_primary.csv','primary_51'),('gazebo_180_ledger.csv','ledger_60')]:
        raw=read_csv(out/file)
        for task in (['ALL','Navigate','Patrol','Search','Rescue'] if scope=='primary_51' else ['ALL']):
            selected=[r for r in raw if task=='ALL' or r['task']==task]
            blocks=groups(selected,lambda r:(r['task'],r['environment'],r['scenario_seed']))
            for col in ('success','robots_completed','collision_count','first_motion_latency_s','elapsed_s'):
                triples=[[float(r[col]) for r in sorted(v,key=lambda r:r['representation'])] for _,v in sorted(blocks.items()) if all(r[col]!='' for r in v)]
                compare(scope+'_'+task,col,triples,col=='success')
    compare('Study3_80','within_case_median_ms',[[case_times[k][i] for k in METHODS] for i in sorted(case_times['C0'])])
    save_csv(out/'omnibus_tests.csv',tests);save_csv(out/'paired_tests.csv',pairs)
    rates=[]
    for r in read_csv(out/'historical_decisions.csv'):
        for name,num,den in [('valid_accept','valid_accepted','valid_total'),('invalid_reject','invalid_rejected','invalid_total'),('accuracy','correct','cases')]:
            x,n=int(r[num]),int(r[den]);p=x/n;z=1.959963984540054;d=1+z*z/n
            center=(p+z*z/(2*n))/d;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
            rates.append(dict(suite=r['suite'],method=r['method'],outcome=name,n=n,count=x,rate=p,wilson_low=max(0.,center-half),wilson_high=min(1.,center+half)))
    save_csv(out/'rates_and_intervals.csv',rates)
