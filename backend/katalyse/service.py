"""Canonical aggregate service: transactions, scope, revisions, idempotency, events."""
import os, base64, hmac, hashlib
from datetime import datetime,timezone
from uuid import uuid4,UUID
from sqlalchemy import select,insert,update,and_,or_
from sqlalchemy.exc import IntegrityError
from jsonschema import ValidationError
from .catalog import ENTITIES,validate
from .db import heads,revisions,workspaces,idem,outbox,make_engine
from .security import Fault,canonical,digest,scope_check
from .owners import DemoOwnerPort
from .guards import check_entity,transition,EDITABLE,PARENTS,PINNED

def now(): return datetime.now(timezone.utc).isoformat()
def uid(): return str(uuid4())
def schema(name,payload):
    try: validate(name,payload)
    except ValidationError as exc: raise Fault(400,'INPUT_INVALID','Invalid field: '+'.'.join(map(str,exc.absolute_path))) from exc
class Service:
    def __init__(self,engine=None,owner=None):
        self.engine=engine or make_engine();self.owner=owner or DemoOwnerPort()
        self.cursor_secret=os.getenv('KATALYSE_CURSOR_SECRET') or uid()+uid()
    def _get(self,c,p,wid,kind,id,rev=None):
        query=select(heads.c.body).where(heads.c.scope==p.scope,heads.c.workspace_id==wid,heads.c.id==id,heads.c.kind==kind)
        b=c.execute(query).scalar_one_or_none()
        if b is None: raise Fault(404,'NOT_FOUND')
        if rev is not None:
            b=c.execute(select(revisions.c.body).where(revisions.c.scope==p.scope,revisions.c.id==id,revisions.c.revision==rev)).scalar_one_or_none()
            if b is None: raise Fault(404,'NOT_FOUND','Revision not found')
        return b
    def _workspace(self,c,p,wid,write=False,studio=None):
        b=self._get(c,p,wid,'Workspace',wid)
        self.owner.resolve_context(p,b['project_ref'],b['context_ref'])
        self.owner.authorize(p,'workspace.write' if write else 'workspace.read',b)
        if write and b['status']!='active': raise Fault(409,'STATE_CONFLICT','Workspace is not active')
        if studio and studio!='core' and studio not in b['enabled_studios']: raise Fault(403,'POLICY_DENIED','Studio disabled')
        return b
    def _cursor(self,scope,actor,kind,wid,last):
        raw=canonical([scope,actor,kind,wid,last]).encode();sig=hmac.new(self.cursor_secret.encode(),raw,hashlib.sha256).digest()
        return base64.urlsafe_b64encode(sig+raw).decode()
    def _decode(self,token,p,kind,wid):
        if not token:return ''
        try:
            import json
            raw=base64.urlsafe_b64decode(token);sig,body=raw[:32],raw[32:]
            assert hmac.compare_digest(sig,hmac.new(self.cursor_secret.encode(),body,hashlib.sha256).digest())
            scope,actor,k,w,last=json.loads(body);assert (scope,actor,k,w)==(p.scope,p.id,kind,wid)
            return last
        except Exception: raise Fault(400,'INPUT_INVALID','Invalid or expired cursor')
    def list(self,p,kind,wid=None,cursor=None,limit=50):
        last=self._decode(cursor,p,kind,wid)
        with self.engine.connect() as c:
            if wid:self._workspace(c,p,wid,studio=ENTITIES.get(kind,{}).get('studio'))
            if kind=='events':
                stamp=outbox.c.body['occurred_at'].as_string()
                q=select(outbox.c.body,outbox.c.event_id,stamp).where(outbox.c.scope==p.scope,outbox.c.workspace_id==wid)
                if last:
                    if not isinstance(last,list) or len(last)!=2:raise Fault(400,'INPUT_INVALID','Invalid event cursor')
                    q=q.where(or_(stamp>last[0],and_(stamp==last[0],outbox.c.event_id>last[1])))
                q=q.order_by(stamp,outbox.c.event_id)
            else:
                q=select(heads.c.body,heads.c.id).where(heads.c.scope==p.scope,heads.c.kind==kind,heads.c.id>last).order_by(heads.c.id)
                if wid:q=q.where(heads.c.workspace_id==wid)
            rows=c.execute(q.limit(limit+1)).all()
            items=[r[0] for r in rows[:limit]]
            if kind=='Workspace':
                for b in items:self.owner.resolve_context(p,b['project_ref'],b['context_ref'])
            for b in items:self.owner.authorize(p,'read:'+kind,b)
            return {'items':items,'next_cursor':self._cursor(p.scope,p.id,kind,wid,([rows[limit-1][2],rows[limit-1][1]] if kind=='events' else rows[limit-1][1])) if len(rows)>limit else None}
    def get(self,p,kind,wid,id):
        with self.engine.connect() as c:
            self._workspace(c,p,wid,studio=ENTITIES[kind]['studio']);b=self._get(c,p,wid,kind,id)
            self.owner.authorize(p,'read:'+kind,b);return b
    def history(self,p,kind,wid,id):
        with self.engine.connect() as c:
            self._workspace(c,p,wid,studio=ENTITIES[kind]['studio']);head=self._get(c,p,wid,kind,id)
            self.owner.authorize(p,'read:'+kind,head)
            rows=c.execute(select(revisions.c.body).where(revisions.c.scope==p.scope,revisions.c.id==id).order_by(revisions.c.revision)).scalars().all()
            for b in rows:self.owner.authorize(p,'read:'+kind,b)
            return rows
    def _event(self,c,p,kind,b,event_type,receipt=None):
        ev={'event_id':uid(),'workspace_id':b['workspace_id'],'aggregate_id':b['id'],'aggregate_kind':kind,'revision':b['revision'],'event_type':event_type,'occurred_at':now(),'correlation_id':uid()}
        if receipt:ev['owner_receipt_ref']=receipt
        c.execute(insert(outbox).values(event_id=ev['event_id'],scope=p.scope,workspace_id=b['workspace_id'],body=ev,status='pending'))
    def command(self,p,kind,action,wid,id,payload,key,match=None):
        if not key or not 16<=len(key)<=128:raise Fault(400,'INPUT_INVALID','Idempotency-Key length 16–128 required')
        suffix={'create':'Create','revise':'Revision','transition':'Transition'}[action]
        schema(kind+suffix,payload);scope_check(payload,p)
        fp=digest([payload,match]);operation=f'{action}:{kind}:{wid}:{id}'
        try:
            with self.engine.begin() as c:
                if wid:self._workspace(c,p,wid,write=kind!='Workspace',studio=ENTITIES[kind]['studio'])
                ik=and_(idem.c.scope==p.scope,idem.c.actor==p.id,idem.c.operation==operation,idem.c.key==key)
                prior=c.execute(select(idem).where(ik)).mappings().first()
                if prior:
                    if prior['fingerprint']!=fp:raise Fault(409,'IDEMPOTENCY_CONFLICT')
                    return prior['response']
                spec=ENTITIES[kind]
                if action=='create':
                    id=uid()
                    if kind=='Workspace':
                        self.owner.resolve_context(p,payload['project_ref'],payload['context_ref']);wid=id
                        project_key=digest([payload['project_ref']['owner'],payload['project_ref']['id'],payload['context_ref']['owner'],payload['context_ref']['id']])
                        c.execute(insert(workspaces).values(scope=p.scope,project_key=project_key,id=id))
                    b=dict(payload,id=id,workspace_id=wid,scope=p.scope,revision=1,status=spec['initial_state'],created_at=now(),updated_at=now(),created_by=p.ref())
                    reason='created'
                else:
                    old=self._get(c,p,wid,kind,id)
                    if match!=f'"{old["revision"]}"':raise Fault(409,'REVISION_CONFLICT')
                    reason=payload['reason'];b=dict(old)
                    if action=='revise':
                        if old['status'] not in EDITABLE and not(kind=='Workspace' and old['status']=='active'):raise Fault(409,'STATE_CONFLICT','Immutable record; create a successor')
                        changes=payload['changes'];forbidden=set(PARENTS)|PINNED|{'project_ref','context_ref','subject_ref','reviewer_ref','operator_ref','source_platform_ref','original_release_ref','offer_ref','subject_ref','idempotency_key','digest','staged_output_ref','rights_ref'}
                        if set(changes)&forbidden:raise Fault(422,'INPUT_INVALID','Immutable identity or pinned binding')
                        b.update(changes)
                    else:
                        pair={'from':payload['from_state'],'to':payload['to_state']}
                        if pair not in spec['transitions'] or old['status']!=pair['from']:raise Fault(409,'STATE_CONFLICT')
                        transition(kind,old,payload,p,self.owner);b.update(payload.get('changes',{}));b['status']=pair['to']
                    b.update(revision=old['revision']+1,updated_at=now())
                self.owner.authorize(p,action+':'+kind,b)
                def get(oid,parent,revision=None):
                    obj=self._get(c,p,wid,parent,oid,revision);self.owner.authorize(p,'read:'+parent,obj);return obj
                check_entity(kind,b,get,p);schema(kind,b)
                if action=='create':c.execute(insert(heads).values(id=id,scope=p.scope,workspace_id=wid,kind=kind,revision=1,body=b))
                else:
                    n=c.execute(update(heads).where(heads.c.id==id,heads.c.scope==p.scope,heads.c.revision==old['revision']).values(revision=b['revision'],body=b)).rowcount
                    if n!=1:raise Fault(409,'REVISION_CONFLICT')
                c.execute(insert(revisions).values(scope=p.scope,id=id,revision=b['revision'],body=b,reason=reason,actor=p.id))
                self._event(c,p,kind,b,{'create':'created','revise':'revised','transition':'transitioned'}[action],payload.get('owner_receipt_ref'))
                c.execute(insert(idem).values(scope=p.scope,actor=p.id,operation=operation,key=key,fingerprint=fp,response=b))
                return b
        except IntegrityError as exc:raise Fault(409,'STATE_CONFLICT','Concurrent or duplicate record') from exc
