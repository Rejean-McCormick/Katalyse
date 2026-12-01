import math
from .common import *

def compare(p):
    a=numbers(p['expected']);b=numbers(p['observed'],len(a),len(a));at=number(p.get('absolute_tolerance',0));rt=number(p.get('relative_tolerance',0));need(at>=0 and rt>=0,'Negative tolerance')
    rows=[{'index':i,'expected':x,'observed':y,'absolute_error':abs(x-y),'within_tolerance':abs(x-y)<=at+rt*abs(x)} for i,(x,y) in enumerate(zip(a,b))]
    return {'rows':rows,'all_within_tolerance':all(r['within_tolerance'] for r in rows),'rmse':math.sqrt(sum(r['absolute_error']**2 for r in rows)/len(rows)),'note':'Numerical agreement only; not independent validation or publication.'}

def evidence_check(p):
    rows=array(p['criteria'],1,1000);seen=set();out=[]
    for r in rows:
        name=text(r['id'],100);need(name not in seen,'Duplicate criterion');seen.add(name);status=r['finding'];need(status in ['supported','contradicted','unverified','not_applicable'],'Unknown finding');evidence=array(r.get('evidence',[]),0,100);need(status in ['unverified','not_applicable'] or bool(evidence),'Evidence reference required');out.append({'id':name,'finding':status,'evidence':evidence})
    return {'criteria':out,'unverified':[r['id'] for r in out if r['finding']=='unverified'],'contradicted':[r['id'] for r in out if r['finding']=='contradicted'],'note':'Self-reported checklist; evidence is not independently authenticated.'}
