"""Exact dataset obligations and clearly limited numeric diagnostics."""
from collections import Counter
import math
from .artifacts import digest


def learner_signature(row):
    return digest({'family':row.family,'case':row.case_id,'input':row.inputs,'assets':{k:v.digest for k,v in row.artifacts.items()}})


def population_checks(records,cases,assessments):
    # Dependence is transitive, including bridges containing several group IDs.
    private={g for r in records if r.partition in {'qualification','sealed'} for g in r.group_ids}
    changed=True
    while changed:
        previous=set(private)
        private.update(g for r in records if set(r.group_ids)&private for g in r.group_ids)
        changed=previous!=private
    active=[r for r in records if r.partition=='development' and not r.quarantined]
    protected=[r for r in records if r.partition in {'qualification','sealed'}]
    leakage=any(set(r.group_ids)&private for r in active)
    protected_inputs={learner_signature(r) for r in protected}
    exact_overlap=sum(learner_signature(r) in protected_inputs for r in active)
    duplicate_inputs=len(active)-len({learner_signature(r) for r in active})
    coverage={case:sum(r.case_id==case and assessments.get(r.fingerprint,{}).get('gate')=='pass' for r in active) for case in cases}
    gates=Counter(assessments.get(r.fingerprint,{}).get('gate','hold') for r in active)
    return {'eligible':len(active),'pass':gates['pass'],'fail':gates['fail'],'hold':gates['hold'],
        'quarantined':sum(r.quarantined for r in records),'coverage_pass_counts':coverage,
        'input_duplicates':duplicate_inputs,'protected_input_overlap':exact_overlap,'protected_group_leakage':leakage,
        'distinct_declared_groups':len({g for r in active for g in r.group_ids}),
        'local_pass':bool(active) and not(leakage or exact_overlap or duplicate_inputs or gates['fail'] or gates['hold'] or any(v<1 for v in coverage.values())),
        'semantic_near_duplicates':'not_measured','scientifically_qualified':0,'population_defect_rate':'not_estimated'}


def numeric_diagnostics(reference,candidate):
    """Descriptive distributions only. No utility/privacy/generalization verdict."""
    if not reference or not candidate or max(len(reference),len(candidate))>1000: raise ValueError('Bounded nonempty numeric populations required')
    if any(type(v) not in (int,float) or not math.isfinite(v) for v in reference+candidate): raise ValueError('Finite numeric observations required')
    def stats(values):
        mean=sum(values)/len(values); variance=sum((v-mean)**2 for v in values)/len(values)
        lag=sum((values[i]-mean)*(values[i-1]-mean) for i in range(1,len(values)))/(len(values)*variance) if variance and len(values)>1 else None
        return {'n':len(values),'mean':mean,'variance_population':variance,'min':min(values),'max':max(values),'lag1_descriptive':lag}
    a,b=sorted(reference),sorted(candidate); points=sorted(set(a+b)); ia=ib=0; ks=0
    for point in points:
        while ia<len(a) and a[ia]<=point: ia+=1
        while ib<len(b) and b[ib]<=point: ib+=1
        ks=max(ks,abs(ia/len(a)-ib/len(b)))
    nearest=[min(abs(x-y) for y in reference) for x in candidate]
    return {'reference':stats(reference),'candidate':stats(candidate),'empirical_cdf_max_gap':ks,
        'nearest_absolute_distances':nearest,'exact_reference_match_fraction':sum(v==0 for v in nearest)/len(nearest),
        'scope':'univariate_descriptive_probe_no_pvalue_no_independence_or_privacy_claim',
        'formal_privacy':'not_established','downstream_utility':'not_measured','joint_fidelity':'not_measured'}
