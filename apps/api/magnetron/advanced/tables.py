"""Business invariants and point-in-time semantics; no trained tabular generator."""
from collections import Counter
from .common import same, assessed, check, exact, number, unknown
FAMILY='Tables & Time Series'
CASES={
    'T1':('Relational inventory and refunds','Keys, per-currency conservation, partial shipments and query outcomes'),
    'T2':('Rare-slice enrichment and leakage','Purpose/weight checks and exact-copy probes; formal privacy and utility remain unknown'),
    'T3':('Lagged telemetry and missingness','Declared sensor-lag/threshold anomalies; no empirical realism or causal inference claim'),
    'T4':('Point-in-time features and revisions','Availability-aware joins; future outcomes remain target-only'),
}


def relational(f):
    ids=[r['id'] for r in f['orders']]
    if len(set(ids))!=len(ids): return None
    orders={o['id']:o for o in f['orders']}
    if any(e['order_id'] not in orders for e in f['shipments']+f['refunds']): return None
    stock=f['initial_inventory']; revenues=Counter()
    for order in orders.values():
        quantity=number(order['quantity']); price=number(order['unit_cents'])
        shipped=sum(number(s['quantity']) for s in f['shipments'] if s['order_id']==order['id'])
        refunded=sum(number(s['amount_cents']) for s in f['refunds'] if s['order_id']==order['id'])
        if not 0<=shipped<=quantity or not 0<=refunded<=quantity*price: return None
        if any(s['at']<order['created_at'] for s in f['shipments']+f['refunds'] if s['order_id']==order['id']): return None
        if any(s['currency']!=order['currency'] for s in f['refunds'] if s['order_id']==order['id']): return None
        stock-=shipped; revenues[order['currency']]+=quantity*price-refunded
    if stock<0: return None
    return {'remaining_inventory':stock,'net_cents_by_currency':dict(sorted(revenues.items()))}


def telemetry(f):
    times=f['time']; x=f['upstream']; y=f['downstream']; lag=f['lag_steps']
    if not len(times)==len(x)==len(y) or times!=sorted(set(times)) or type(lag) is not int or not 1<=lag<=10: raise ValueError('Unsupported telemetry alignment')
    anomalies=[]; missing=[]
    for i in range(lag,len(x)):
        if x[i-lag] is None or y[i] is None: missing.append(i); continue
        if abs(number(y[i])-number(x[i-lag])*number(f['gain']))>number(f['tolerance']): anomalies.append(i)
    return {'anomaly_indices':anomalies,'unobservable_indices':missing,'causal_claim':'not_established'}


def pit(f):
    if any(v.get('available_at') is None for v in f['facts']): return None
    number(f['cutoff'])
    for value in f['facts']: number(value['available_at']); number(value['observed_at'])
    eligible=[v for v in f['facts'] if v['available_at']<=f['cutoff'] and v['observed_at']<=f['cutoff']]
    chosen={}
    for v in sorted(eligible,key=lambda v:(v['available_at'],v['id'])):
        key=v['entity']+':'+v['concept']; chosen[key]=v
    return {'features':{k:v['value'] for k,v in sorted(chosen.items())},'source_ids':sorted(v['id'] for v in chosen.values()),'cutoff':f['cutoff']}


def build(case,seed,pid,partition,store):
    if case=='T1':
        f={'initial_inventory':20,'orders':[{'id':'a','quantity':5,'unit_cents':500+seed,'currency':'USD','created_at':10},{'id':'b','quantity':3,'unit_cents':800,'currency':'EUR','created_at':11}],
            'shipments':[{'order_id':'a','quantity':2,'at':12},{'order_id':'a','quantity':1,'at':13},{'order_id':'b','quantity':3,'at':14}],
            'refunds':[{'order_id':'a','amount_cents':500,'currency':'USD','at':15}]}
        target={'remaining_inventory':14,'net_cents_by_currency':{'EUR':2400,'USD':5*(500+seed)-500}}
    elif case=='T2':
        f={'source_rows':[{'group':'g1','x':1,'label':'rare'},{'group':'g2','x':7,'label':'common'}],
            'synthetic_rows':[{'group':'new1','x':2+seed,'label':'rare','weight':0.1},{'group':'new2','x':8+seed,'label':'common','weight':0.9}],
            'purpose':'challenge_enriched','privacy_required':False,'distribution_claim':'deliberately_enriched'}
        target={'exact_source_copies':0,'rare_count':1,'population_prevalence':'not_estimated','formal_privacy':'not_established'}
    elif case=='T3':
        anomaly=3+seed%7
        x=[10+((i+seed)%5) for i in range(12)]; y=[None,None]+[v*2 for v in x[:-2]]; y[anomaly]+=4; y[10]=None
        f={'time':list(range(12)),'upstream':x,'downstream':y,'lag_steps':2,'gain':2,'tolerance':1,'units':'authored_sensor_units'}
        target={'anomaly_indices':[anomaly],'unobservable_indices':[10],'causal_claim':'not_established'}
    else:
        f={'cutoff':100,'facts':[{'id':'old','entity':'entityA','concept':'revenue','value':1000+seed,'observed_at':90,'available_at':95},
            {'id':'revision','entity':'entityA','concept':'revenue','value':9999,'observed_at':90,'available_at':120},
            {'id':'outcome','entity':'entityA','concept':'future_return','value':55,'observed_at':130,'available_at':130}]}
        target={'features':{'entityA:revenue':1000+seed},'source_ids':['old'],'cutoff':100}
    return {'inputs':f,'target':target}


def evaluate(record,store):
    f,t=record.inputs,record.target
    if record.case_id=='T1':
        expected=relational(f)
        return unknown('relational_source_conflict','Broken source keys, units, temporal order or conservation need source repair') if expected is None else exact('relational_query_semantics',t,expected,'Replay joins, shipments, refunds and separate currency totals')
    if record.case_id=='T2':
        canonical=lambda r:(r['x'],r['label'])
        seen={canonical(r) for r in f['source_rows']}; copies=sum(canonical(r) in seen for r in f['synthetic_rows'])
        expected={'exact_source_copies':copies,'rare_count':sum(r['label']=='rare' for r in f['synthetic_rows']),'population_prevalence':'not_estimated','formal_privacy':'not_established'}
        findings=[check('enrichment_semantics',same(t,expected),'Deliberate enrichment is not a population estimate'),check('weight_contract',abs(sum(number(r['weight']) for r in f['synthetic_rows'])-1)<1e-9 and all(r['weight']>0 for r in f['synthetic_rows']),'Declared positive weights sum to one'),check('source_copy_risk',copies==0,'Exact-copy probe only; uniqueness does not prove anonymity')]
        if f['privacy_required']: findings.append(check('privacy_qualification','unknown','No formal mechanism/accounting or qualified attack study exists'))
        return assessed(findings,expected if copies==0 else None)
    if record.case_id=='T3': return exact('lag_and_missingness',t,telemetry(f),'Check lag interactions and preserve unobservable intervals; do not infer a root cause')
    expected=pit(f)
    return unknown('availability_provenance','A historical availability date is missing; latest values cannot repair this gap') if expected is None else exact('point_in_time_semantics',t,expected,'Only facts observable and available before the declared cutoff enter features')
