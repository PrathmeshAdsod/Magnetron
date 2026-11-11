"""Temporal rules, filing arithmetic, bounded scheduling and semantic anchors.

All rules/financial values are authored or owner annotations, not legal/accounting
interpretations. Free prose and unannotated translation require an eligible judge.
"""
from datetime import date,timedelta
from itertools import product
from .common import assessed, check, exact, unknown

FAMILY='Language & Reasoning'
CASES={
    'L1':('Temporal rules and exceptions','Structured fictional jurisdiction/effective-time rules; real legal interpretation needs expert evidence'),
    'L2':('Versioned financial reconciliation','Exact authored period/concept/unit arithmetic; real accounting semantics remain unqualified'),
    'L3':('Constraint scheduling and infeasibility','Bounded exhaustive search and independent witness checks; no arbitrary solver code'),
    'L4':('Multilingual semantic repair','Reviewed entity/amount/negation anchors; free translation meaning needs a qualified reviewer'),
}


def policy(facts):
    event=date.fromisoformat(facts['event_date']); cutoff=date.fromisoformat(facts['knowledge_date'])
    candidates=[]
    for r in facts['rules']:
        if type(r['priority']) is not int or r['decision'] not in {'allow','deny','escalate'}: raise ValueError('Invalid structured rule priority/decision')
        if r['jurisdiction']!=facts['jurisdiction']: continue
        if date.fromisoformat(r['available_on'])>cutoff or not date.fromisoformat(r['effective_from'])<=event<=date.fromisoformat(r['effective_to']): continue
        if any(k not in facts['attributes'] or type(facts['attributes'][k]) is not type(v) for k,v in r['when'].items()):
            return {'decision':'clarification_required','rule_ids':[]}
        if all(facts['attributes'][k]==v for k,v in r['when'].items()): candidates.append(r)
    if not candidates: return {'decision':'insufficient_evidence','rule_ids':[]}
    priority=max(r['priority'] for r in candidates); chosen=[r for r in candidates if r['priority']==priority]
    if len({r['decision'] for r in chosen})!=1: return None
    return {'decision':chosen[0]['decision'],'rule_ids':sorted(r['id'] for r in chosen)}


def financial(facts):
    date.fromisoformat(facts['cutoff'])
    if facts['unit'] not in {'USD_cents','EUR_cents'}: raise ValueError('Unreviewed financial unit convention')
    for fact in facts['filings']:
        date.fromisoformat(fact['available_at'])
        if type(fact['value_cents']) is not int: raise ValueError('Financial values require exact integer cents')
    selected=[]
    for concept in facts['required_concepts']:
        eligible=[f for f in facts['filings'] if f['concept']==concept and f['period']==facts['period'] and f['unit']==facts['unit'] and f['available_at']<=facts['cutoff']]
        if not eligible: return None
        latest=max(f['available_at'] for f in eligible); values=[f for f in eligible if f['available_at']==latest]
        if len({f['value_cents'] for f in values})!=1: return None
        selected.append(sorted(values,key=lambda f:f['id'])[0])
    return {'total_cents':sum(f['value_cents'] for f in selected),'unit':facts['unit'],'period':facts['period'],'source_ids':sorted(f['id'] for f in selected)}


def feasible(facts,starts):
    jobs=facts['jobs']
    if set(starts)!={j['id'] for j in jobs} or any(type(v) is not int for v in starts.values()): return False
    ends={j['id']:starts[j['id']]+j['duration'] for j in jobs}
    if any(starts[j['id']]<j['earliest'] or ends[j['id']]>j['latest'] for j in jobs): return False
    if any(ends[a]>starts[b] for a,b in facts['precedence']): return False
    return all(sum(j['capacity'] for j in jobs if starts[j['id']]<=t<ends[j['id']])<=facts['capacity'] for t in range(facts['horizon']))


def solve(facts):
    jobs=facts['jobs']
    if not 1<=len(jobs)<=5 or not 1<=facts['horizon']<=10: raise ValueError('Scheduling search exceeds reviewed bounds')
    if type(facts['capacity']) is not int or facts['capacity']<1 or len({j['id'] for j in jobs})!=len(jobs): raise ValueError('Invalid scheduling resources/identities')
    if any(any(type(j[k]) is not int for k in ('duration','earliest','latest','capacity')) or j['duration']<1 or j['capacity']<1 or not 0<=j['earliest']<=j['latest']<=facts['horizon'] for j in jobs): raise ValueError('Invalid scheduling field types/windows')
    choices=[range(j['earliest'],j['latest']-j['duration']+1) for j in jobs]
    combinations=1
    for c in choices: combinations*=len(c)
    if combinations>20000: raise ValueError('Scheduling enumeration exceeds budget')
    for values in product(*choices):
        candidate=dict(zip((j['id'] for j in jobs),values))
        if feasible(facts,candidate): return candidate
    return None


def build(case,seed,pid,partition,store):
    if case=='L1':
        facts={'jurisdiction':'fictional-A','event_date':'2026-03-15','knowledge_date':'2026-03-20','attributes':{'restricted':seed%2==0},'rules':[
            {'id':'base','jurisdiction':'fictional-A','available_on':'2026-01-01','effective_from':'2026-01-01','effective_to':'2026-12-31','priority':0,'when':{},'decision':'allow'},
            {'id':'exception','jurisdiction':'fictional-A','available_on':'2026-01-01','effective_from':'2026-01-01','effective_to':'2026-12-31','priority':1,'when':{'restricted':True},'decision':'escalate'},
            {'id':'future','jurisdiction':'fictional-A','available_on':'2026-04-01','effective_from':'2026-04-01','effective_to':'2026-12-31','priority':2,'when':{},'decision':'deny'}]}
        event=date(2026,1,1)+timedelta(days=seed%200)
        facts['event_date']=event.isoformat(); facts['knowledge_date']=(event+timedelta(days=5)).isoformat()
        facts['rules'][2]['available_on']=facts['rules'][2]['effective_from']=(event+timedelta(days=30)).isoformat()
        target={'decision':'escalate' if seed%2==0 else 'allow','rule_ids':['exception' if seed%2==0 else 'base']}
    elif case=='L2':
        facts={'period':'FY2025','unit':'USD_cents','cutoff':'2026-02-01','required_concepts':['hardware','services'],'filings':[
            {'id':'old','concept':'hardware','period':'FY2025','unit':'USD_cents','available_at':'2026-01-02','value_cents':12000+seed},
            {'id':'services','concept':'services','period':'FY2025','unit':'USD_cents','available_at':'2026-01-03','value_cents':7000},
            {'id':'amended','concept':'hardware','period':'FY2025','unit':'USD_cents','available_at':'2026-03-01','value_cents':99999},
            {'id':'wrong-period','concept':'hardware','period':'FY2024','unit':'USD_cents','available_at':'2025-01-01','value_cents':11111}]}
        target={'total_cents':19000+seed,'unit':'USD_cents','period':'FY2025','source_ids':['old','services']}
    elif case=='L3':
        duration=1+seed%7
        facts={'horizon':10,'capacity':2,'jobs':[{'id':j,'duration':d,'earliest':0,'latest':10,'capacity':1} for j,d in [('a',duration),('b',2),('c',2),('d',1)]],'precedence':[['a','c'],['b','d']]}
        if seed%4==3: facts['jobs'][2]['latest']=1
        target={'answerability':'infeasible','starts':{}} if seed%4==3 else {'answerability':'feasible','starts':{'a':0,'b':0,'c':duration,'d':2}}
    else:
        facts={'source_language':'en','target_language':'es','source_text':'Do not refund more than the approved amount.','reviewed_semantic_anchors':{'negated':True,'action':'refund','maximum_cents':5000+seed,'currency':'USD'},'translation_scope':'semantic slots only; translated prose not supplied or certified'}
        target={'anchors':facts['reviewed_semantic_anchors'].copy(),'language':'es'}
    return {'inputs':facts,'target':target}


def evaluate(record,store):
    f,t=record.inputs,record.target
    if record.case_id=='L1':
        expected=policy(f)
        return unknown('conflicting_applicability','Equal-priority eligible rules disagree; no automatic semantic repair') if expected is None else exact('temporal_exception_semantics',t,expected,'Replay visible fictional rules by jurisdiction, availability, effective interval and exception priority')
    if record.case_id=='L2':
        expected=financial(f)
        return unknown('filing_support','Missing or conflicting eligible period/concept/unit facts') if expected is None else exact('period_unit_revision_consistency',t,expected,'Select only available same-period/unit facts and independently sum cents')
    if record.case_id=='L3':
        if set(t)!={'answerability','starts'}: return assessed([check('schedule_schema',False,'Only answerability and visible schedule are supported')])
        solution=solve(f)
        valid=(solution is None and t['answerability']=='infeasible' and t['starts']=={}) or (solution is not None and t['answerability']=='feasible' and feasible(f,t['starts']))
        repair={'answerability':'infeasible','starts':{}} if solution is None else {'answerability':'feasible','starts':solution}
        return assessed([check('independent_constraint_witness',valid,'Accept any valid schedule; enumerate bounded domain only to establish existence/infeasibility')],repair)
    anchors=f.get('reviewed_semantic_anchors')
    if not anchors or record.reference_class=='none': return unknown('semantic_anchor_review','Unannotated translation cannot be diagnosed by a string-matching substitute')
    expected={'anchors':anchors,'language':f['target_language']}
    return exact('critical_meaning_anchors',t,expected,'Compare reviewed negation/action/amount/currency anchors; free prose is outside this check')
