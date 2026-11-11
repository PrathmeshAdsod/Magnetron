"""Native strict-route transport; disabled by default and absent from public API.

No SDK/queue retry owns a second paid attempt. Receipt cost is provider-reported,
not a reconciled invoice. Monetary reservations survive uncertain acceptance.
"""
from decimal import Decimal, ROUND_CEILING
import json
import time
from typing import Literal
from pydantic import Field
from sqlalchemy import select
from .registry import RoutePolicy
from ..artifacts import digest
from ..money import MoneyLedger
from ..platform_models import MoneyAttempt
from ..scope import DomainError, project_scope
from ..science_contracts import Identifier, ProjectId, ScientificContract


class SubmissionNotStarted(Exception):
    """Raised only before handing any request to the HTTP client."""


def native_http_client():
    import httpx
    return httpx.Client(transport=httpx.HTTPTransport(retries=0),trust_env=False,
        timeout=httpx.Timeout(45,connect=10),follow_redirects=False)


class ModelRequest(ScientificContract):
    operation_id: Identifier
    project_id: ProjectId
    purpose: Literal['research','evaluation','generation']
    data_class: Literal['authored_public']
    instruction: str = Field(min_length=10,max_length=6000)
    input: str = Field(min_length=1,max_length=24000)
    maximum_output_tokens: int = Field(ge=1,le=8192)


class NativeChatTransport:
    def __init__(self,client,credential_provider):
        self.client,self.credential_provider=client,credential_provider

    def invoke(self,route,request):
        # Fixed endpoint, no caller URL, tools, fallback, dynamic route or secret in prompts.
        secret=self.credential_provider()
        if not secret: raise SubmissionNotStarted('Managed provider credential is unavailable')
        with self.client.stream('POST',route.endpoint,headers={'Authorization':'Bearer '+secret,'Content-Type':'application/json','Accept-Encoding':'identity'},
            json={'model':route.model_id,'messages':[{'role':'system','content':request.instruction},{'role':'user','content':request.input}],
                'max_tokens':request.maximum_output_tokens,'stream':False,
                'provider':{'only':list(route.provider_allowlist),'allow_fallbacks':False,'require_parameters':True,'data_collection':'deny','zdr':True,
                    'max_price':{'prompt':float(Decimal(route.input_usd_per_token)*1_000_000),'completion':float(Decimal(route.output_usd_per_token)*1_000_000)}}},
            timeout=45,follow_redirects=False) as response:
            response.raise_for_status()
            if response.headers.get('content-encoding','identity').lower() not in {'','identity'}:
                raise ValueError('Encoded provider receipts are outside the bounded capture contract')
            chunks=[]; size=0
            for chunk in response.iter_bytes(chunk_size=65536):
                size+=len(chunk)
                if size>2_000_000: raise ValueError('Provider receipt exceeds capture policy')
                chunks.append(chunk)
            raw=b''.join(chunks)
        if not 0<len(raw)<=2_000_000: raise ValueError('Provider receipt exceeds capture policy')
        value=json.loads(raw,parse_float=Decimal)
        if value.get('model')!=route.model_id or value.get('provider') not in route.provider_allowlist or not value.get('id'):
            raise ValueError('Observed route identity is unknown or differs from the approved route')
        choices=value.get('choices',[])
        if len(choices)!=1 or choices[0].get('finish_reason')!='stop' or not isinstance(choices[0].get('message',{}).get('content'),str):
            raise ValueError('Incomplete, refused or malformed provider response')
        usage=value.get('usage') or {}
        cost=Decimal(str(usage.get('cost','NaN')))
        if not cost.is_finite() or cost<0: raise ValueError('Provider-reported cost is unavailable')
        if type(usage.get('prompt_tokens')) is not int or type(usage.get('completion_tokens')) is not int or not 0<=usage['completion_tokens']<=request.maximum_output_tokens or not 0<=usage['prompt_tokens']<=route.maximum_billable_input_tokens:
            raise ValueError('Usage cannot reconcile the bounded request')
        return {'raw':raw,'text':choices[0]['message']['content'],'provider':value['provider'],'model':value['model'],
            'remote_id':value['id'],'cost_micros':int((cost*1_000_000).to_integral_value(rounding=ROUND_CEILING)),
            'usage':{'input_tokens':usage['prompt_tokens'],'output_tokens':usage['completion_tokens']}}


class ModelAccessEngine:
    def __init__(self,sessions,artifacts,transport):
        self.sessions,self.artifacts,self.transport=sessions,artifacts,transport
        self.money=MoneyLedger(sessions)

    def invoke(self,actor,route,request,*,grant_id,maximum_micros):
        route=RoutePolicy.model_validate(route); request=ModelRequest.model_validate(request)
        if not route.enabled or route.valid_until<=int(time.time()) or route.purpose!=request.purpose or route.data_class!=request.data_class:
            raise DomainError(409,'Route is not currently enabled/eligible for this task and data scope')
        if len(request.input)+len(request.instruction)>route.maximum_input_chars or request.maximum_output_tokens>route.maximum_output_tokens:
            raise DomainError(422,'Request exceeds reviewed route/context limits')
        # Conservative reviewed full-context exposure, not a character/token guess.
        worst=Decimal(route.maximum_billable_input_tokens)*Decimal(route.input_usd_per_token)+Decimal(request.maximum_output_tokens)*Decimal(route.output_usd_per_token)
        worst_micros=int((worst*1_000_000).to_integral_value(rounding=ROUND_CEILING))+route.maximum_extra_fee_micros
        if maximum_micros<worst_micros: raise DomainError(409,'Reservation cannot cover the reviewed worst-case route exposure')
        binding=digest({'route':route.model_dump(mode='json'),'request':request.model_dump(mode='json')})
        reservation=self.money.reserve(actor,request.project_id,grant_id,operation_id=request.operation_id,request_digest=request.fingerprint,
            binding_digest=binding,currency='USD',maximum_micros=maximum_micros)
        if not reservation['new_reservation']:
            return {'status':reservation['status'],'provider_called':False,'automatic_retry':False}
        try:
            receipt=self.transport.invoke(route,request)
            key,checksum=self.artifacts.put_bytes(request.project_id,receipt['raw'],'application/json')
            self.money.settle(actor,request.project_id,request.operation_id,actual_micros=receipt['cost_micros'],receipt_digest=checksum)
        except SubmissionNotStarted:
            _,checksum=self.artifacts.put_bytes(request.project_id,
                json.dumps({'operation_id':request.operation_id,'state':'not_submitted','reason':'credential_unavailable'},sort_keys=True).encode(),'application/json')
            self.money.settle(actor,request.project_id,request.operation_id,actual_micros=0,receipt_digest=checksum)
            return {'status':'not_submitted','provider_called':False,'automatic_retry':False,'content_qualified':False}
        except Exception:
            self.money.mark_unknown(actor,request.project_id,request.operation_id)
            return {'status':'unknown','provider_called':True,'automatic_retry':False,'content_qualified':False}
        # Current route state is immutable here; trusted composition must recheck its
        # registry/rights before admitting downstream content, as creation does.
        return {'status':'captured_unqualified','provider_called':True,'artifact_key':key,'receipt_digest':checksum,
            'remote_id':receipt['remote_id'],'observed_provider':receipt['provider'],'observed_model':receipt['model'],
            'reported_cost_micros':receipt['cost_micros'],'usage':receipt['usage'],'content_qualified':False}
