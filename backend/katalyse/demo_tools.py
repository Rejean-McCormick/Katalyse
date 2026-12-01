"""Useful, bounded offline demonstrations. Not owner receipts or scientific validation."""
import math,statistics,json
from fastapi import Request
from .security import authenticate,Fault,digest
from .service import uid,now
from .db import results
from sqlalchemy import insert,select
DEMO_CORPUS=[
 {'id':'demo-method-1','title':'Experimental controls','text':'A control group helps distinguish an intervention from other changes. Record confounders and deviations.','license':'CC0-1.0','source':'Synthetic Katalyse demo note'},
 {'id':'demo-method-2','title':'Measurement uncertainty','text':'Record measurement units, instrument calibration and uncertainty. Missing values are not zero.','license':'CC0-1.0','source':'Synthetic Katalyse demo note'},
 {'id':'demo-method-3','title':'Reproducible analysis','text':'Pin data, method, software environment and parameters. Record differences and negative outcomes.','license':'CC0-1.0','source':'Synthetic Katalyse demo note'}]
def install_demo_routes(app,service):
    def save(p,wid,kind,value):
        with service.engine.begin() as c:
            service._workspace(c,p,wid,write=True)
            b={'id':uid(),'kind':kind,'mode':'synthetic-demo','created_at':now(),'value':value,'digest':'sha256:'+digest(value),'canonical_artifact':False}
            c.execute(insert(results).values(id=b['id'],scope=p.scope,workspace_id=wid,body=b));return b
    @app.post('/api/demo/{wid}/statistics')
    async def stats(wid:str,request:Request):
        p=authenticate(request.headers.get('authorization'))
        try:
            b=await request.json();x=b['values'];assert isinstance(x,list) and 1<=len(x)<=10000 and all(type(v) in (float,int) and math.isfinite(v) and abs(v)<=1e100 for v in x)
        except Exception:raise Fault(400,'INPUT_INVALID','Expected 1–10000 finite numeric values')
        return save(p,wid,'descriptive-statistics',{'input':x,'n':len(x),'mean':statistics.mean(x),'median':statistics.median(x),'min':min(x),'max':max(x),'sample_sd':statistics.stdev(x) if len(x)>1 else None,'method':'python.statistics','validated':False})
    @app.post('/api/demo/{wid}/search')
    async def search(wid:str,request:Request):
        p=authenticate(request.headers.get('authorization'))
        try:
            b=await request.json();q=b['query'];assert isinstance(q,str) and 0<len(q)<=1000
        except Exception:raise Fault(400,'INPUT_INVALID','Query required')
        words=set(q.lower().split()); ranked=sorted(((sum(w in (d['title']+' '+d['text']).lower() for w in words),d) for d in DEMO_CORPUS),key=lambda t:-t[0]);return save(p,wid,'local-corpus-search',{'query':q,'results':[d for n,d in ranked if n>0],'coverage':'3 synthetic notes only','rights':'CC0 demonstration','external_retrieval':False})
    @app.get('/api/demo/{wid}/results')
    def list_results(wid:str,request:Request):
        p=authenticate(request.headers.get('authorization'))
        with service.engine.connect() as c:
            service._workspace(c,p,wid);return {'items':c.execute(select(results.c.body).where(results.c.scope==p.scope,results.c.workspace_id==wid)).scalars().all()}
