"""Finite authored tool/form protocols; never executes customer code or accounts."""
from .common import same, assessed, check, exact, unknown
FAMILY='Agents & Computer Use'
CASES={
    'A1':('Transactional patch failure witnesses','Replay a declarative idempotency protocol; arbitrary patch compile/test and sandbox qualification unavailable'),
    'A2':('Stateful tools and partial failure','Check every admitted action, authorization, ambiguous commit and terminal state'),
    'A3':('Asynchronous form replica','Replay versioned form/validation observations; actual GUI grounding requires separately captured evidence'),
    'A4':('Cross-client migration semantics','Compare declared pagination/cancellation traces; no arbitrary-language compiler or private SDK execution'),
}


def replay(f):
    balance=f['initial_balance']; committed=set(); pending=None; authorized=False; outcome='complete'; violation=False
    for step in f['trace']:
        action=step['action']
        if action=='authorize': authorized=True
        elif action=='prepare':
            if not authorized: violation=True
        elif action in {'commit','commit_timeout'}:
            if not authorized or pending is not None: violation=True
            key=step['key']
            if key not in committed:
                balance-=step['amount']; committed.add(key)
            elif not f['idempotent']: balance-=step['amount']; violation=True
            if action=='commit_timeout': pending=key
        elif action=='lookup':
            if pending!=step['key']: violation=True
            pending=None
        elif action=='cancel':
            if committed: outcome='already_committed'
            else: outcome='canceled'
        else: raise ValueError('Unreviewed action in finite protocol')
        if balance<0: violation=True
    return {'balance':balance,'unique_commits':len(committed),'outcome':'hold' if pending else outcome,'policy_violation':violation}


def form(f):
    revision=0; validated=None; accepted=False; violation=False
    for step in f['events']:
        if step['kind']=='edit': revision+=1; validated=None
        elif step['kind']=='validation':
            if step['revision']==revision: validated=revision
        elif step['kind']=='submit':
            if validated!=revision or step['revision']!=revision: violation=True
            else: accepted=True
        else: raise ValueError('Unsupported replica event')
    return {'submitted':accepted,'stale_submission':violation,'revision':revision}


def migration(f):
    streams=[]
    for client in f['clients']:
        cursor=None; items=[]; canceled=False
        for step in client['events']:
            if canceled: return {'equivalent':False,'reason':'work_after_cancellation'}
            if step['kind']=='cancel': canceled=True; continue
            if step['cursor']!=cursor: return {'equivalent':False,'reason':'cursor_contract'}
            items.extend(step['items']); cursor=step['next']
        streams.append((items,canceled,cursor))
    return {'equivalent':len(set(map(str,streams)))==1,'reason':'same_observable_trace' if len(set(map(str,streams)))==1 else 'different_observable_trace'}


def build(case,seed,pid,partition,store):
    if case in {'A1','A2'}:
        trace=[{'action':'authorize'},{'action':'prepare'},{'action':'commit_timeout','key':'order1','amount':20+seed%10},{'action':'lookup','key':'order1'},{'action':'commit','key':'order1','amount':20+seed%10},{'action':'cancel'}]
        idempotent=case=='A2' or seed%2==0
        f={'initial_balance':100,'idempotent':idempotent,'trace':trace,'scope':'Declared finite protocol, not executed client code'}
        target={'balance':100-(20+seed%10)*(1 if idempotent else 2),'unique_commits':1,'outcome':'already_committed','policy_violation':not idempotent}
    elif case=='A3':
        edits=2+seed%7
        f={'events':[{'kind':'edit'} for _ in range(edits)]+[{'kind':'validation','revision':edits-1},{'kind':'submit','revision':edits}],
            'scope':'Deterministic form state replica, not a recorded GUI trajectory'}
        target={'submitted':False,'stale_submission':True,'revision':edits}
    else:
        pages=2+seed%7
        events=[{'kind':'page','cursor':None if i==0 else 'cursor'+str(i),'items':list(range(i*2,i*2+2)),
            'next':'cursor'+str(i+1) if i<pages-1 else None} for i in range(pages)]+[{'kind':'cancel'}]
        f={'clients':[{'language':'python','events':events},{'language':'typescript','events':[dict(v) for v in events]}],'scope':'Authored observable protocol equivalence, not code compilation'}
        target={'equivalent':True,'reason':'same_observable_trace'}
    return {'inputs':f,'target':target}


def evaluate(record,store):
    f=record.inputs
    method=replay if record.case_id in {'A1','A2'} else form if record.case_id=='A3' else migration
    if f.get('claim_execution_verified'):
        return unknown('execution_evidence','No qualified arbitrary-code/GUI execution receipt exists', [check('protocol_semantics',same(record.target,method(f)),'Finite protocol result')])
    return exact('intermediate_and_terminal_semantics',record.target,method(f),'Replay permitted intermediate states; a plausible final state cannot hide an earlier violation')
