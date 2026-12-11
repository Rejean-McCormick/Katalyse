import copy,hashlib,json
import pytest
from katalyse.integrations.konnaxion_context import validate_context

def packet():
    c={'format':'konnaxion.katalyse-context-preview/1','authority':'konnaxion','universe':'fakeplant','world':'fp-electromecanique-informatique','release_id':132,'project_id':'1','title':'Training','status':'progress','updated_at':'2026-12-11T10:00:00+00:00','read_only':True,'delegation':False}
    return {'context':c,'digest':'sha256:'+hashlib.sha256(json.dumps(c,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()}

def test_context_boundary():
    p=packet();r=validate_context(p)
    assert r['admission']=='not_admitted' and not r['owner_acceptance'] and not r['authorization_delegated']
def test_tamper_denied():
    p=packet();p['context']['title']='Tamper'
    with pytest.raises(ValueError):validate_context(p)
@pytest.mark.parametrize('key,value',[('release_id',True),('delegation',True),('read_only',False),('universe','../other'),('project_id','0'),('updated_at','2026-12-11')])
def test_bad_context(key,value):
    p=packet();p['context'][key]=value
    p['digest']='sha256:'+hashlib.sha256(json.dumps(p['context'],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    with pytest.raises(ValueError):validate_context(p)
