from test_native import client,headers,ws

def test_recursive_return(client):
    wid=ws(client);w=f'/api/workbench/v1/workspaces/{wid}';base=w+'/cycles';h=headers();start={'intention':'Compare calibration approaches','success_criteria':['Report uncertainty']}
    r=client.post(base,json=start,headers=h);assert r.status_code==201,r.text;b=r.json();path=base+'/'+b['id'];assert client.post(base,json=start,headers=h).json()['id']==b['id']
    assert client.get(path,headers=headers('other-secret')).status_code==404
    n=client.post(w+'/notes/research',json={'title':'Evidence','markdown':'Calibration observations','export_allowed':True},headers=headers()).json()
    data={'summary':'Compare calibration approaches','findings':[{'classification':'observation','statement':'Calibration recorded','uncertainty':'Only one trial','evidence_keys':['n']}],'limitations':['One trial'],'contradictions':[],'evidence':[{'key':'n','type':'note','id':n['id'],'revision':1}],'konstruct':[{'title':'Next action','description':'Repeat trial','evidence_keys':['n']}],'stockage':[{'title':'Evidence dossier','description':'Capture note','evidence_keys':['n']}],'kompendio':[],'disclosure_reviewed':True}
    draft=client.post(path+'/draft',json={'evidence':data['evidence']},headers=headers());assert draft.status_code==200,draft.text;assert not draft.json()['disclosure_reviewed'];assert draft.json()['findings'][0]['evidence_keys']==['n']
    assert client.get(path+'/return-package',headers=headers()).status_code==422
    assert client.post(path+'/prepare',json={**data,'disclosure_reviewed':False},headers=headers(revision=1)).status_code==422
    r=client.post(path+'/prepare',json=data,headers=headers(revision=1));assert r.status_code==200,r.text;b=r.json();review={'decision':'approve','comment':'Ready as proposal only','projection_digest':b['projection_digest']}
    assert client.post(path+'/review',json=review,headers=headers(revision=2)).status_code==403
    assert client.post(path+'/review',json=review,headers=headers('reviewer-secret',revision=1)).status_code==409
    r=client.post(path+'/review',json=review,headers=headers('reviewer-secret',revision=2));assert r.status_code==200,r.text
    out=client.get(path+'/return-package',headers=headers()).json();assert out['delivery_state']=='not_dispatched';assert not out['owner_acceptance'];assert not out['projection']['scientific_validation'];assert 'Calibration observations' not in str(out)
    next=client.post(base,json={**start,'predecessor_id':b['id']},headers=headers()).json();assert next['predecessor']['projection_digest']==b['projection_digest'];assert not next['predecessor']['owner_acceptance']
    assert len(client.get(path+'/history',headers=headers()).json()['items'])==3
    assert client.put(w+'/notes/research/'+n['id'],json={'title':'Evidence','markdown':'Updated','export_allowed':True},headers=headers(revision=1)).status_code==200
    assert client.get(path+'/return-package',headers=headers()).status_code==422
    assert base.replace(wid,'{wid}') in client.get('/api/openapi.json').json()['paths']
