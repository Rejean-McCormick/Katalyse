import io,json,zipfile,hashlib,os
import pytest
from sqlalchemy import select,update
from katalyse.db import jobs
from katalyse.jobs import run_tool,run_isolated
from katalyse.studios.registry import TOOLS
from katalyse.security import Fault
from katalyse.integrations.ik import catalog
from test_native import client,headers,ws

@pytest.mark.parametrize('tool', [k for k in TOOLS if k!='explorer.metadata-search'])
def test_specialized_tools(tool):
    out=run_tool(tool,TOOLS[tool][1]);assert isinstance(out,dict);json.dumps(out,allow_nan=False)

def test_worker_queue(client):
    wid=ws(client);base=f'/api/workbench/v1/workspaces/{wid}/jobs';h=headers();payload={'tool':'data.describe','input':{'values':[1,2,3]}}
    r=client.post(base,json=payload,headers=h);assert r.status_code==202,r.text;j=r.json();assert j['state']=='queued';assert client.post(base,json=payload,headers=h).json()['id']==j['id'];assert client.post(base,json={**payload,'input':{'values':[4]}},headers=h).status_code==409
    store=client.app.state.jobs
    assert store.work_once(lambda tool,payload:('succeeded',{'value':run_tool(tool,payload),'canonical_artifact':False}))
    result=client.get(base+'/'+j['id'],headers=headers()).json();assert result['state']=='succeeded';assert result['output']['value']['mean']==2
    assert client.get(base+'/'+j['id'],headers=headers('other-secret')).status_code==404
    assert client.post(base+'/'+j['id']+'/cancel',headers=headers()).json()['state']=='succeeded'

def test_cancellation_fences_commit(client):
    wid=ws(client);base=f'/api/workbench/v1/workspaces/{wid}/jobs';j=client.post(base,json={'tool':'data.describe','input':{'values':[1]}},headers=headers()).json();store=client.app.state.jobs;claim=store.claim();assert claim['id']==j['id'];r=client.post(base+'/'+j['id']+'/cancel',headers=headers());assert r.json()['state']=='cancelled';assert not store.finish(claim,'succeeded',{})

def test_corpus_notes_pack(client):
    wid=ws(client);base=f'/api/workbench/v1/workspaces/{wid}';doc={'title':'Test corpus','text':'Measurement uncertainty and calibration.','source':'Local user document','source_revision':'1','license':'user-owned','rights_evidence':'User declaration','attribution':'User','processing_authorized':True,'export_allowed':True}
    r=client.post(base+'/corpus',headers=headers(),json={**doc,'processing_authorized':False});assert r.status_code==422
    r=client.post(base+'/corpus',headers=headers(),json=doc);assert r.status_code==201,r.text;d=r.json();assert client.post(base+'/corpus',headers=headers(),json=doc).json()['id']==d['id']
    s=client.get(base+'/search?q=calibration',headers=headers()).json();assert s['items'][0]['id']==d['id'];assert client.post(base+'/citation-check',headers=headers(),json={'document_id':d['id'],'quote':'uncertainty'}).json()['exact_match']
    assert client.get(base+'/corpus/'+d['id'],headers=headers('other-secret')).status_code==404
    n=client.post(base+'/notes/research',headers=headers(),json={'title':'Working note','markdown':'Method','export_allowed':True}).json();assert n['revision']==1
    r=client.put(base+'/notes/research/'+n['id'],headers=headers(revision=1),json={'title':'Working note','markdown':'Method revision','export_allowed':True});assert r.status_code==200,r.text
    assert len(client.get(base+'/notes/'+n['id']+'/history',headers=headers()).json()['items'])==2
    pack=client.post(base+'/export',headers=headers(),json={'documents':[d['id']],'notes':[n['id']],'export_confirmed':True});assert pack.status_code==200,pack.text
    with zipfile.ZipFile(io.BytesIO(pack.content)) as z:
        m=json.loads(z.read('manifest.json'));assert not m['canonical_artifact'];assert len(m['files'])==2
        for f in m['files']:assert hashlib.sha256(z.read(f['path'])).hexdigest()==f['sha256']

def test_export_rights_fail_closed(client):
    wid=ws(client);base=f'/api/workbench/v1/workspaces/{wid}';d=client.post(base+'/corpus',headers=headers(),json={'title':'Restricted','text':'private','source':'Local','source_revision':'1','license':'restricted','rights_evidence':'Internal use only','attribution':'User','processing_authorized':True}).json();assert client.post(base+'/export',headers=headers(),json={'documents':[d['id']],'export_confirmed':True}).status_code==422

def test_ik_source_lock():
    result=catalog();assert result['profiles'];assert result['adopted'] is False;assert all(not p['katalyse_allowed_as_source'] for p in result['profiles'])

def test_public_metadata_disabled(monkeypatch):
    monkeypatch.delenv('KATALYSE_ALLOW_PUBLIC_SEARCH',raising=False)
    with pytest.raises(Fault):run_tool('explorer.metadata-search',{'provider':'crossref','query':'water','public_query_confirmed':True})

def test_worker_process():
    state,out=run_isolated('data.describe',{'values':[1,2,3]},timeout=20);assert state=='succeeded',out;assert out['value']['mean']==2;assert not out['canonical_artifact']

def test_api_contract(client):
    j=client.get('/api/openapi.json').json();assert '/api/v1/workspaces' in j['paths'];assert '/api/workbench/v1/workspaces/{wid}/jobs' in j['paths']

def test_pinned_subject(client):
    from test_native import study
    wid=ws(client);root=f'/api/v1/workspaces/{wid}/studies';s=client.post(root,headers=headers(),json=study()).json();base=f'/api/workbench/v1/workspaces/{wid}/jobs';subject={'kind':'Study','id':s['id'],'revision':1}
    r=client.post(base,headers=headers(),json={'tool':'research.randomize','input':TOOLS['research.randomize'][1],'subject':subject});assert r.status_code==202,r.text;assert r.json()['subject']['digest'].startswith('sha256:')
    assert client.post(base,headers=headers(),json={'tool':'research.randomize','input':TOOLS['research.randomize'][1],'subject':{**subject,'revision':99}}).status_code==404
    assert client.app.state.jobs.work_once(lambda t,p:('succeeded',{'value':run_tool(t,p)}));assert client.get(base+'/'+r.json()['id'],headers=headers()).json()['output']['subject']['revision']==1
