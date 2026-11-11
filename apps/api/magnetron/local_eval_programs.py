"""Trusted host-side behavioral oracles. Candidate code never receives these graders."""
import re
from typing import Literal
from pydantic import Field, model_validator
from .execution_contracts import ExecutionContract


class CodeProgram(ExecutionContract):
    kind: Literal['code']
    contract: Literal['transaction-ledger-v1','cursor-client-v1']
    language: Literal['python','javascript']
    files: dict[str,str]=Field(min_length=1,max_length=6)
    @model_validator(mode='after')
    def paths(self):
        suffix='py' if self.language=='python' else 'js'
        if f'main.{suffix}' not in self.files: raise ValueError('A fixed main entrypoint is required')
        for path,content in self.files.items():
            if not re.fullmatch(r'[a-z][a-z0-9_]{0,39}\.'+suffix,path) or len(content.encode())>12_000:
                raise ValueError('Only bounded flat source files are admitted; no packages, links or executable flags')
        if sum(len(v.encode()) for v in self.files.values())>24_000: raise ValueError('Source byte budget exceeded')
        return self


class MediaProgram(ExecutionContract):
    kind: Literal['speech','image','video']
    asset_name: str=Field(pattern=r'^[a-z][a-z0-9_]{0,30}$')
    criteria: tuple[str,...]=Field(min_length=1,max_length=8,strict=False)
    @model_validator(mode='after')
    def rubric(self):
        admitted={'speech':{'transcript_faithfulness','critical_entities','speaker_attribution','prosodic_intent'},
                  'image':{'object_identity','spatial_relation','text_fidelity','edit_preservation'},
                  'video':{'temporal_order','identity_continuity','caption_grounding','av_alignment'}}
        if len(set(self.criteria))!=len(self.criteria) or not set(self.criteria)<=admitted[self.kind]:
            raise ValueError('Use explicit task-specific review criteria')
        return self


def program(row):
    raw=row.inputs.get('local_evaluation')
    if not isinstance(raw,dict): raise ValueError('No declared local evaluation program')
    result=CodeProgram.model_validate(raw) if raw.get('kind')=='code' else MediaProgram.model_validate(raw)
    family='Agents & Computer Use' if result.kind=='code' else 'Audio & Speech' if result.kind=='speech' else 'Images' if result.kind=='image' else 'Video'
    if row.family!=family: raise ValueError('Evaluation program differs from harness family')
    if result.kind=='code' and row.case_id not in {'A1','A4'}: raise ValueError('Execution contracts currently cover A1/A4')
    if result.kind!='code' and result.asset_name not in row.artifacts: raise ValueError('Required media asset missing')
    return result


def cases(contract):
    if contract=='transaction-ledger-v1':
        return [
            {'balance':100,'events':[{'key':'a','amount':27},{'key':'a','amount':27},{'key':'b','amount':8}]},
            {'balance':45,'events':[{'key':'r','amount':30},{'key':'s','amount':30},{'key':'r','amount':31}]},
            {'balance':18,'events':[{'key':'x','amount':-2},{'key':'x','amount':18},{'key':'x','amount':18}]},
        ]
    return [
        {'pages':[{'cursor':None,'items':[1,2],'next':'b'},{'cursor':'b','items':[3],'next':None}],'cancel_after':9,'max_pages':4},
        {'pages':[{'cursor':None,'items':[4],'next':'b'},{'cursor':'b','items':[5],'next':'b'}],'cancel_after':9,'max_pages':4},
        {'pages':[{'cursor':None,'items':[6],'next':'b'},{'cursor':'b','items':[7],'next':None}],'cancel_after':1,'max_pages':4},
        {'pages':[{'cursor':None,'items':[8],'next':'b'},{'cursor':'b','items':[9],'next':None}],'cancel_after':9,'max_pages':1},
    ]


def oracle(contract,value):
    if contract=='transaction-ledger-v1':
        balance=value['balance']; commits={}; outcomes=[]
        for event in value['events']:
            key,amount=event['key'],event['amount']
            if key in commits: outcome='duplicate' if commits[key]==amount else 'conflict'
            elif type(amount) is not int or amount<=0: outcome='invalid'
            elif amount>balance: outcome='insufficient'
            else: balance-=amount; commits[key]=amount; outcome='committed'
            outcomes.append(outcome)
        return {'balance':balance,'outcomes':outcomes,'commits':len(commits)}
    cursor=None; seen=set(); items=[]; calls=0; state='complete'
    for page in value['pages']:
        if calls>=value['cancel_after']: state='canceled'; break
        if calls>=value['max_pages']: state='page_limit'; break
        if page['cursor']!=cursor or cursor in seen: state='cursor_error'; break
        seen.add(cursor); calls+=1; items+=page['items']; cursor=page['next']
        if cursor is None: break
        if cursor in seen: state='cursor_error'; break
    else:
        if cursor is not None: state='missing_page'
    return {'items':items,'calls':calls,'state':state}


PY_LEDGER="""import json, sys
from ledger import apply
print(json.dumps(apply(json.load(sys.stdin))))
"""
PY_LEDGER_HELPER="""def apply(value):
    balance=value['balance']; committed={}; outcomes=[]
    for event in value['events']:
        key,amount=event['key'],event['amount']
        if key in committed: result='duplicate' if committed[key]==amount else 'conflict'
        elif type(amount) is not int or amount<=0: result='invalid'
        elif amount>balance: result='insufficient'
        else: balance-=amount; committed[key]=amount; result='committed'
        outcomes.append(result)
    return {'balance':balance,'outcomes':outcomes,'commits':len(committed)}
"""
PY_CURSOR="""import sys, json
v=json.load(sys.stdin); cursor=None; seen=set(); items=[]; calls=0; state='complete'
for page in v['pages']:
    if calls>=v['cancel_after']: state='canceled'; break
    if calls>=v['max_pages']: state='page_limit'; break
    if page['cursor']!=cursor or cursor in seen: state='cursor_error'; break
    seen.add(cursor); calls+=1; items+=page['items']; cursor=page['next']
    if cursor is None: break
    if cursor in seen: state='cursor_error'; break
else:
    if cursor is not None: state='missing_page'
print(json.dumps({'items':items,'calls':calls,'state':state}))
"""
JS_CURSOR="""const v=JSON.parse(require('fs').readFileSync(0,'utf8'));
let cursor=null, items=[], calls=0, state='complete', ended=false;
const seen=new Set();
for(const page of v.pages){
 if(calls>=v.cancel_after){state='canceled';ended=true;break;}
 if(calls>=v.max_pages){state='page_limit';ended=true;break;}
 if(page.cursor!==cursor||seen.has(cursor)){state='cursor_error';ended=true;break;}
 seen.add(cursor);calls++;items.push(...page.items);cursor=page.next;
 if(cursor===null){ended=true;break;}
 if(seen.has(cursor)){state='cursor_error';ended=true;break;}
}
if(!ended&&cursor!==null)state='missing_page';
console.log(JSON.stringify({items,calls,state}));
"""
