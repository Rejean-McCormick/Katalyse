"""Read-only, scope-filtered workbench projections. No scientific truth scores."""
from collections import Counter,defaultdict
from sqlalchemy import select
from fastapi import Request
from .db import heads,revisions,outbox
from .security import authenticate,digest
from .catalog import ENTITIES
from .service import now

def install_projection_routes(app,service):
    def read(request,wid):
        p=authenticate(request.headers.get('authorization'))
        with service.engine.connect() as c:
            service._workspace(c,p,wid)
            rows=c.execute(select(heads.c.kind,heads.c.body).where(heads.c.scope==p.scope,heads.c.workspace_id==wid)).all()
            for kind,b in rows:service.owner.authorize(p,'read:'+kind,b)
            return p,rows
    @app.get('/api/demo/{wid}/dashboard')
    def dashboard(wid:str,request:Request):
        p,rows=read(request,wid); counts=defaultdict(Counter)
        for k,b in rows:counts[ENTITIES[k]['studio']][b['status']]+=1
        return {'mode':'demo','studios':{k:dict(v) for k,v in counts.items()},'total':len(rows)}
    @app.get('/api/demo/{wid}/evidence-matrix')
    def evidence(wid:str,request:Request):
        p,rows=read(request,wid)
        return {'mode':'demo','claims':[{'id':b['id'],'revision':b['revision'],'status':b['status'],'statement':b['statement'],'support':b['evidence_refs'],'counterevidence':b['counterevidence_refs'],'uncertainty':b['uncertainty'],'limitations':b['limitations']} for k,b in rows if k=='Claim']}
    @app.get('/api/demo/{wid}/capability-observatory')
    def capability(wid:str,request:Request):
        p,rows=read(request,wid);dimensions=['operate','diagnose','maintain','interpret','validate','adapt','govern','transmit','remember','reconfigure']
        return {'mode':'demo','dimensions':{d:[b for k,b in rows if k=='CapabilityObservation' and b['dimension']==d] for d in dimensions},'dependencies':[b for k,b in rows if k=='DependencyObservation'],'interpretation':'Observations, not scores. Empty dimensions are missing evidence, not zero capability.'}
    @app.get('/api/demo/{wid}/engineering-trace')
    def trace(wid:str,request:Request):
        p,rows=read(request,wid)
        return {'mode':'demo','designs':[{'design':b,'requirements':[r for k2,r in rows if k2=='Requirement' and r['design_id']==b['id']],'verification_cases':[r for k2,r in rows if k2=='VerificationCase' and r['design_id']==b['id']]} for k,b in rows if k=='EngineeringDesign']}
