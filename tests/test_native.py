import os
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from katalyse.api import create_app
from katalyse.service import Service
from katalyse.db import make_engine
from katalyse.catalog import OPENAPI,STUDIOS

@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv('KATALYSE_MODE','demo')
    monkeypatch.setenv('KATALYSE_DEMO_TOKEN','researcher-secret')
    monkeypatch.setenv('KATALYSE_REVIEWER_TOKEN','reviewer-secret')
    monkeypatch.setenv('KATALYSE_OTHER_TOKEN','other-secret')
    return TestClient(create_app(Service(make_engine('sqlite:///:memory:'))))
def headers(token='researcher-secret',key=None,revision=None):
    h={'Authorization':'Bearer '+token,'Idempotency-Key':key or str(uuid4())}
    if revision:h['If-Match']=f'"{revision}"'
    return h
def ref(kind,id):return {'owner':'demo-konnaxion','kind':kind,'id':id,'scope':'demo-lab','binding':'live'}
def ws(c):
    r=c.post('/api/v1/workspaces',headers=headers(),json={'project_ref':ref('project','p'),'context_ref':ref('context','w'),'enabled_studios':STUDIOS,'preferences':{}})
    assert r.status_code==201,r.text
    return r.json()['id']
def study():return {'question':'Question','objective':'Objective','study_type':'exploratory','method_rationale':'Method','ethics_required':False}
def test_route_coverage(client):
    actual={(r.path,m.lower()) for r in client.app.routes if hasattr(r,'methods') for m in r.methods}
    assert all(('/api/v1'+path,method) in actual for path,ops in OPENAPI['paths'].items() for method in ops if method in {'get','post'})
def test_revision_and_idempotency(client):
    w=ws(client);base=f'/api/v1/workspaces/{w}/studies';h=headers();r=client.post(base,headers=h,json=study());assert r.status_code==201
    a=r.json();assert client.post(base,headers=h,json=study()).json()==a
    assert client.post(base,headers=h,json={**study(),'question':'other'}).status_code==409
    rev=client.post(base+'/'+a['id']+'/revisions',headers=headers(revision=1),json={'reason':'clarification','changes':{'question':'Updated'}});assert rev.status_code==200,rev.text
    assert client.post(base+'/'+a['id']+'/revisions',headers=headers(revision=1),json={'reason':'stale','changes':{'question':'Other'}}).status_code==409
    assert len(client.get('/api/v1/history/Study/'+w+'/'+a['id'],headers=headers()).json()['items'])==2
    assert client.get(base,headers=headers('other-secret')).status_code==404
    assert client.get(base,headers={}).status_code==401
    assert len(client.get(f'/api/v1/workspaces/{w}/events',headers=headers()).json()['items'])==3
def test_ethics_gate(client):
    w=ws(client);base=f'/api/v1/workspaces/{w}/studies';a=client.post(base,headers=headers(),json={**study(),'ethics_required':True}).json()
    r=client.post(base+'/'+a['id']+'/transitions',headers=headers(revision=1),json={'from_state':'draft','to_state':'active','reason':'test','evidence_refs':[]});assert r.status_code==503
    assert client.get(base+'/'+a['id'],headers=headers()).json()['status']=='draft'
def test_demo_utilities(client):
    w=ws(client);r=client.post(f'/api/demo/{w}/statistics',headers=headers(),json={'values':[1,2,3]});assert r.status_code==200;assert r.json()['value']['mean']==2;assert r.json()['canonical_artifact'] is False
    r=client.post(f'/api/demo/{w}/search',headers=headers(),json={'query':'measurement'});assert r.status_code==200;assert r.json()['value']['results']
