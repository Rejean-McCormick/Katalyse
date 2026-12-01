"""Durable bounded jobs; at-least-once pure local evaluation, fenced commits.
No user-submitted code, arbitrary URLs or physical operations.
"""
import os,time,logging,platform,importlib.metadata, multiprocessing as mp
from datetime import datetime,timezone,timedelta
from sqlalchemy import select,insert,update,or_,and_
from sqlalchemy.exc import IntegrityError
from .db import jobs,make_engine
from .security import Fault,digest,canonical,scope_check,Principal
from .service import now,uid
from .catalog import ENTITIES
from .studios.registry import TOOLS
from .studios.common import mapping,need
LOG=logging.getLogger(__name__)
TERMINAL={'succeeded','failed','cancelled'}
MAX_ATTEMPTS=2

def environment():
    packages={}
    for n in ['numpy','scipy','networkx','fastapi','sqlalchemy']:
        try:packages[n]=importlib.metadata.version(n)
        except importlib.metadata.PackageNotFoundError:pass
    return {'python':platform.python_version(),'platform':platform.system(),'packages':packages,'katalyse':'0.2.0'}

def validate_result(v):
    # Canonical JSON rejects NaN/Infinity and nonserializable values.
    raw=canonical(v);need(len(raw.encode())<=2_000_000,'Result exceeds output budget');return v

def run_tool(tool,payload):
    if tool not in TOOLS:raise Fault(404,'NOT_FOUND','Unknown tool')
    try:return validate_result(TOOLS[tool][0](mapping(payload)))
    except Fault:raise
    except (ValueError,TypeError,KeyError,OverflowError,ZeroDivisionError,IndexError) as exc:raise Fault(422,'INPUT_INVALID','Invalid computation inputs or non-finite result') from exc

def _child(conn,tool,payload):
    try:
        # Constrain native math libraries. No arbitrary user code is executed.
        os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
        out=run_tool(tool,payload)
        conn.send(('succeeded',{'value':out,'environment':environment(),'input_digest':'sha256:'+digest(payload),'output_digest':'sha256:'+digest(out),'canonical_artifact':False,'owner_receipt':False}))
    except Fault as e:conn.send(('failed',{'code':e.code,'message':e.detail}))
    except Exception:conn.send(('failed',{'code':'COMPUTATION_FAILED','message':'Tool execution failed'}))
    finally:conn.close()

def run_isolated(tool,payload,timeout=45):
    ctx=mp.get_context('spawn');parent,child=ctx.Pipe(False);proc=ctx.Process(target=_child,args=(child,tool,payload));proc.start();child.close()
    try:
        if parent.poll(timeout):
            try:return parent.recv()
            except EOFError:return 'failed',{'code':'WORKER_EXITED','message':'Worker exited without a result'}
        return 'failed',{'code':'TIMEOUT','message':'Tool exceeded wall-clock budget'}
    finally:
        parent.close();proc.join(.2)
        if proc.is_alive():proc.terminate();proc.join(2)
        if proc.is_alive():proc.kill();proc.join(2)

class JobStore:
    def __init__(self,service):self.service=service;self.engine=service.engine
    def _row(self,c,p,wid,id):
        self.service._workspace(c,p,wid)
        r=c.execute(select(jobs).where(jobs.c.id==id,jobs.c.scope==p.scope,jobs.c.workspace_id==wid)).mappings().first()
        if not r:raise Fault(404,'NOT_FOUND')
        self.service.owner.authorize(p,'job.read',dict(r));return dict(r)
    def subject(self,c,p,wid,subject):
        if subject is None:return None
        kind=subject['kind'];need(kind in ENTITIES,'Unknown subject kind')
        self.service._workspace(c,p,wid,studio=ENTITIES[kind]['studio'])
        head=self.service._get(c,p,wid,kind,subject['id']);self.service.owner.authorize(p,'read:'+kind,head)
        pinned=self.service._get(c,p,wid,kind,subject['id'],subject['revision']);self.service.owner.authorize(p,'read:'+kind,pinned)
        return {**{k:subject[k] for k in ['kind','id','revision']},'digest':'sha256:'+digest(pinned)}
    def check_tool_scope(self,c,p,wid,tool,payload):
        self.service._workspace(c,p,wid,write=True,studio=tool.split('.')[0])
        if tool=='data.pipeline':
            steps=payload.get('steps');need(isinstance(steps,list) and 1<=len(steps)<=12,'Pipeline step limit')
            for step in steps:
                need(isinstance(step,dict) and isinstance(step.get('tool'),str) and step['tool'] in TOOLS and step['tool'] not in ('data.pipeline','explorer.metadata-search'),'Invalid pipeline tool')
                self.service._workspace(c,p,wid,write=True,studio=step['tool'].split('.')[0]);self.service.owner.authorize(p,'job.execute',{'scope':p.scope,'workspace_id':wid,'tool':step['tool']})
    def submit(self,p,wid,tool,payload,key,subject=None):
        need(tool in TOOLS,'Unknown tool');need(isinstance(key,str) and 16<=len(key)<=128,'Idempotency key required');mapping(payload);scope_check(payload,p)
        fp=digest([tool,payload,subject]);where=and_(jobs.c.scope==p.scope,jobs.c.workspace_id==wid,jobs.c.actor==p.id,jobs.c.key==key)
        try:
            with self.engine.begin() as c:
                self.check_tool_scope(c,p,wid,tool,payload);self.service.owner.authorize(p,'job.submit',{'scope':p.scope,'workspace_id':wid,'tool':tool})
                pinned=self.subject(c,p,wid,subject)
                prior=c.execute(select(jobs).where(where)).mappings().first()
                if prior:
                    if prior['fingerprint']!=fp:raise Fault(409,'IDEMPOTENCY_CONFLICT')
                    return dict(prior)
                pending=c.execute(select(jobs.c.id).where(jobs.c.scope==p.scope,jobs.c.state.in_(['queued','running'])).limit(21)).all()
                if len(pending)>=20:raise Fault(429,'QUOTA_EXCEEDED','Too many outstanding workbench jobs')
                j=dict(id=uid(),scope=p.scope,workspace_id=wid,actor=p.id,key=key,fingerprint=fp,tool=tool,state='queued',created_at=now(),updated_at=now(),attempt=0,input=payload,subject=pinned)
                c.execute(insert(jobs).values(**j));return dict(c.execute(select(jobs).where(jobs.c.id==j['id'])).mappings().one())
        except IntegrityError as exc:
            with self.engine.connect() as c:
                self.service._workspace(c,p,wid,studio=tool.split('.')[0]);prior=c.execute(select(jobs).where(where)).mappings().first()
                if prior and prior['fingerprint']==fp:return dict(prior)
            raise Fault(409,'IDEMPOTENCY_CONFLICT') from exc
    def get(self,p,wid,id):
        with self.engine.connect() as c:return self._row(c,p,wid,id)
    def list(self,p,wid):
        with self.engine.connect() as c:
            self.service._workspace(c,p,wid);rows=c.execute(select(jobs).where(jobs.c.scope==p.scope,jobs.c.workspace_id==wid).order_by(jobs.c.created_at.desc(),jobs.c.id).limit(100)).mappings().all()
            for r in rows:self.service.owner.authorize(p,'job.read',dict(r))
            return [dict(r) for r in rows]
    def cancel(self,p,wid,id):
        with self.engine.begin() as c:
            r=self._row(c,p,wid,id);self.service.owner.authorize(p,'job.cancel',r)
            if r['actor']!=p.id:raise Fault(403,'POLICY_DENIED','Only submitting actor may cancel')
            # Running pure compute can finish, but result cannot commit after cancellation.
            c.execute(update(jobs).where(jobs.c.id==id,jobs.c.state.in_(['queued','running'])).values(state='cancelled',updated_at=now(),lease_token=None,lease_until=None));return self._row(c,p,wid,id)
    def claim(self):
        t=now();eligible=or_(jobs.c.state=='queued',and_(jobs.c.state=='running',jobs.c.lease_until<t))
        with self.engine.begin() as c:
            c.execute(update(jobs).where(eligible,jobs.c.attempt>=MAX_ATTEMPTS).values(state='failed',failure={'code':'RETRY_EXHAUSTED','message':'Worker lease expired repeatedly'},updated_at=t,lease_token=None,lease_until=None))
            q=select(jobs).where(eligible,jobs.c.attempt<MAX_ATTEMPTS).order_by(jobs.c.created_at,jobs.c.id).limit(1)
            if self.engine.dialect.name=='postgresql':q=q.with_for_update(skip_locked=True)
            r=c.execute(q).mappings().first()
            if not r:return None
            lease=uid();n=c.execute(update(jobs).where(jobs.c.id==r['id'],eligible,jobs.c.attempt==r['attempt']).values(state='running',attempt=r['attempt']+1,lease_token=lease,lease_until=(datetime.now(timezone.utc)+timedelta(seconds=90)).isoformat(),updated_at=t)).rowcount
            if n!=1:return None
            return dict(r,lease_token=lease,attempt=r['attempt']+1)
    def finish(self,j,state,value):
        with self.engine.begin() as c:
            return c.execute(update(jobs).where(jobs.c.id==j['id'],jobs.c.state=='running',jobs.c.lease_token==j['lease_token']).values(state=state,output=value if state=='succeeded' else None,failure=value if state=='failed' else None,updated_at=now(),lease_token=None,lease_until=None)).rowcount==1
    def work_once(self,runner=run_isolated):
        j=self.claim()
        if not j:return False
        try:
            # Reauthorize against the context at execution time; only explicit demo mode is supported.
            if os.getenv('KATALYSE_MODE')!='demo':raise Fault(503,'OWNER_UNAVAILABLE','Qualified identity unavailable')
            role='reviewer' if j['actor']=='reviewer' else 'participant';p=Principal(j['actor'],j['scope'],role)
            with self.engine.connect() as c:
                self.check_tool_scope(c,p,j['workspace_id'],j['tool'],j['input']);self.service.owner.authorize(p,'job.execute',j)
                if j['subject'] is not None and self.subject(c,p,j['workspace_id'],j['subject'])!=j['subject']:raise Fault(409,'REVISION_CONFLICT','Pinned subject mismatch')
            state,value=runner(j['tool'],j['input'])
            if state=='succeeded':value={**value,'subject':j['subject']}
        except Fault as e:state,value='failed',{'code':e.code,'message':e.detail}
        except Exception:LOG.exception('Workbench job failure');state,value='failed',{'code':'WORKER_FAILED','message':'Execution failed'}
        self.finish(j,state,value);return True
