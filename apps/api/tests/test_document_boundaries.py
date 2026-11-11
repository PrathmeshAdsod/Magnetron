import json
from pathlib import Path
import subprocess
import sys
import pytest
from pydantic import ValidationError
from magnetron.verifier_contracts import VerifierDefinition
from magnetron.verifier_engine import evaluate
from test_verifiers import definition


def test_clean_api_import_has_no_document_or_candidate_operator_runtime():
    program="import sys,json;import magnetron.api;print(json.dumps(sorted(set(sys.modules)&{'magnetron.document_worker','magnetron.document_sandbox','magnetron.local_eval_worker','magnetron.local_sandbox','pypdf'})))"
    result=subprocess.run([sys.executable,'-c',program],capture_output=True,text=True,timeout=30)
    assert result.returncode==0,result.stderr
    assert json.loads(result.stdout)==[]


def test_custom_rules_cannot_install_executables_or_read_authority_paths():
    value=definition().model_dump(mode='json')
    for field in ['tools','permissions','python','spend_cap','read_sealed']:
        with pytest.raises(ValidationError):VerifierDefinition(**{**value,field:['execute']})
    for op in ['python','shell','http','import']:
        changed={**value,'rules':[{**value['rules'][0],'op':op}]}
        with pytest.raises(ValidationError):VerifierDefinition(**changed)
    for root in ['reference','qualification','sealed','credentials','filesystem']:
        with pytest.raises(ValidationError):VerifierDefinition(**{**value,'rules':[{**value['rules'][0],'path':[root,'secret']}]})


def test_badly_typed_aggregate_and_empty_collection_are_unknown_not_success():
    rule={'key':'finite_total','description':'Sum actual line amounts without boolean aliases.','op':'sum_equals','path':['input','items'],'field':['amount'],'expected':10}
    program=definition(rules=[rule])
    for sample in [{'input':{'items':[]}},{'input':{'items':[{'amount':'10'}]}},{'input':{'items':[{'amount':float('inf')}]}},{'input':{'items':[{'other':10}]}}]:
        assert evaluate(program,sample)['gate']=='hold'


@pytest.mark.parametrize('invalid',[float('inf'),float('-inf'),float('nan')])
def test_nonfinite_json_never_passes_exact_or_nested_comparisons(invalid):
    from magnetron.verifier_contracts import VerifierProbe,CalibrationCase
    program=definition(rules=[{'key':'same_value','description':'Compare actual declared values.','op':'compare','path':['input','value'],'other_path':['target','value']}])
    sample={'input':{'value':{'nested':[invalid]}} ,'target':{'value':{'nested':[invalid]}}}
    assert evaluate(program,sample)['gate']=='hold'
    with pytest.raises(ValidationError):VerifierProbe(sample=sample)
    with pytest.raises(ValidationError):CalibrationCase(name='invalid finite control',sample=sample,expected_gate='pass',rationale='Invalid numeric data is never calibration evidence.')
    with pytest.raises(ValidationError):definition(rules=[{'key':'nonfinite','description':'Invalid expected JSON literal.','op':'equals','path':['target','value'],'expected':invalid}])
