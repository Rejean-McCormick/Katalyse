"""Keen Konnect -> Katalyse -> Keen Konnect: local preparation, never owner publication."""
from sqlalchemy import Table,Column,String,Integer,JSON,UniqueConstraint,select,insert,update
from sqlalchemy.exc import IntegrityError
from .db import metadata
from .security import Fault,digest
from .service import now,uid
from .catalog import ENTITIES
from .workbench import Workbench,EXPORTABLE
from .jobs import JobStore

cycles=Table('knowledge_cycle',metadata,Column('id',String(36),primary_key=True),Column('scope',String(255),nullable=False),Column('workspace_id',String(36),nullable=False),Column('actor',String(255),nullable=False),Column('key',String(128),nullable=False),Column('fingerprint',String(71),nullable=False),Column('revision',Integer,nullable=False),Column('body',JSON,nullable=False),UniqueConstraint('scope','workspace_id','actor','key'))
cycle_history=Table('knowledge_cycle_revision',metadata,Column('id',String(36),primary_key=True),Column('revision',Integer,primary_key=True),Column('scope',String(255),nullable=False),Column('body',JSON,nullable=False))

def check(condition,message):
    if not condition:raise Fault(422,'INPUT_INVALID',message)
def hashof(value):return 'sha256:'+digest(value)

class Loop:
    def __init__(self,service):self.s=service;self.engine=service.engine;self.w=Workbench(service);self.jobs=JobStore(service)
    def _get(self,c,p,wid,id,write=False):
        self.s._workspace(c,p,wid,write=write)
        row=c.execute(select(cycles).where(cycles.c.id==id,cycles.c.scope==p.scope,cycles.c.workspace_id==wid)).mappings().first()
        if not row:raise Fault(404,'NOT_FOUND')
        self.s.owner.authorize(p,'cycle.write' if write else 'cycle.read',row['body']);return dict(row['body'])
    def get(self,p,wid,id):
        with self.engine.connect() as c:return self._get(c,p,wid,id)
    def list(self,p,wid):
        with self.engine.connect() as c:
            self.s._workspace(c,p,wid)
            ids=c.execute(select(cycles.c.id).where(cycles.c.scope==p.scope,cycles.c.workspace_id==wid).limit(200)).scalars().all()
            return [self._get(c,p,wid,id) for id in ids]
    def create(self,p,wid,data,key):
        check(1<=len(key)<=128,'Invalid idempotency key');fp=hashof(data)
        try:
            with self.engine.begin() as c:
                w=self.s._workspace(c,p,wid,write=True);self.s.owner.authorize(p,'cycle.create',w)
                prior=c.execute(select(cycles).where(cycles.c.scope==p.scope,cycles.c.workspace_id==wid,cycles.c.actor==p.id,cycles.c.key==key)).mappings().first()
                if prior:
                    if prior['fingerprint']!=fp:raise Fault(409,'IDEMPOTENCY_CONFLICT')
                    return self._get(c,p,wid,prior['id'])
                pred=None
                if data.get('predecessor_id'):
                    prev=self._get(c,p,wid,data['predecessor_id']);check(prev['state']=='reviewed','Predecessor must be reviewed')
                    pred={'cycle_id':prev['id'],'projection_digest':prev['projection_digest'],'owner_acceptance':False}
                # Only a local workspace binding is verified; user intention is not an owner mandate.
                context={'project_ref':w['project_ref'],'context_ref':w['context_ref'],'workspace_revision':w['revision'],'enabled_studios':w['enabled_studios'],'authority_status':'local-workspace-binding; intention user-entered'}
                id=uid();b={'id':id,'scope':p.scope,'workspace_id':wid,'revision':1,'actor':p.id,'state':'working','context':context,'context_digest':hashof(context),'intention':data['intention'],'success_criteria':data['success_criteria'],'predecessor':pred,'created_at':now(),'updated_at':now(),'projection':None,'review':None,'owner_acceptance':False}
                c.execute(insert(cycles).values(id=id,scope=p.scope,workspace_id=wid,actor=p.id,key=key,fingerprint=fp,revision=1,body=b));self._history(c,b);return b
        except IntegrityError as exc:raise Fault(409,'STATE_CONFLICT') from exc
    def _history(self,c,b):c.execute(insert(cycle_history).values(id=b['id'],revision=b['revision'],scope=b['scope'],body=b))
    def _save(self,c,b,match):
        if match!=f'"{b["revision"]}"':raise Fault(409,'REVISION_CONFLICT')
        old=b['revision'];b.update(revision=old+1,updated_at=now());n=c.execute(update(cycles).where(cycles.c.id==b['id'],cycles.c.scope==b['scope'],cycles.c.revision==old).values(revision=old+1,body=b)).rowcount
        if n!=1:raise Fault(409,'REVISION_CONFLICT')
        self._history(c,b);return b
    def evidence(self,c,p,wid,e):
        id=e['id'];kind=e['type'];rev=e.get('revision')
        if kind=='job':
            check(rev is None,'Jobs are immutable terminal outputs, not numbered revisions');r=self.jobs._row(c,p,wid,id);check(r['state']=='succeeded','Only succeeded jobs can be selected');check(r['tool']!='explorer.metadata-search','External metadata requires separate rights review');self.s.owner.authorize(p,'job.export',r)
            value={'tool':r['tool'],'input':r['input'],'output':r['output'],'subject':r['subject']};label=r['tool']
        elif kind=='note':
            r=self.w.note(c,p,wid,id);check(rev==r['revision'],'Select current exact note revision');check(r['body']['export_allowed'],'Note not cleared for export');self.s.owner.authorize(p,'note.export',r);value=r['body'];label=value['title']
        elif kind=='corpus':
            from .db import corpus_docs
            check(rev is None,'Corpus records are content addressed');r=c.execute(select(corpus_docs).where(corpus_docs.c.id==id,corpus_docs.c.scope==p.scope,corpus_docs.c.workspace_id==wid)).mappings().first()
            if not r:raise Fault(404,'NOT_FOUND')
            self.s.owner.authorize(p,'corpus.export',dict(r));value=r['body'];check(value['export_allowed'] and value['license'] in EXPORTABLE,'Corpus not cleared for export');label=value['title']
        else:
            k=e.get('kind');check(k in ENTITIES and k!='Workspace' and rev is not None,'Native evidence requires kind and revision');value=self.s._get(c,p,wid,k,id,rev);self.s.owner.authorize(p,'read:'+k,value);self.s.owner.authorize(p,'cycle.evidence.export',value);label=k
        # No source bytes are embedded. Labels, exact references and digests permit authorized drill-down.
        return {**e,'label':label,'digest':hashof(value),'validation':'working-evidence; not independent scientific validation'}
    def draft(self,p,wid,id,evidence_inputs):
        """Deterministic, non-interpretive consolidation of selected evidence metadata."""
        with self.engine.connect() as c:
            b=self._get(c,p,wid,id);check(b['state'] in {'working','changes_requested'},'Cycle is not editable')
            check(b['actor']==p.id,'Only cycle author can draft');evidence=[self.evidence(c,p,wid,e) for e in evidence_inputs]
            check(len({e['key'] for e in evidence})==len(evidence),'Duplicate evidence key')
            findings=[]
            for e in evidence:
                statement=f"Selected {e['type']} evidence: {e['label'][:200]}."
                if e['type']=='job':
                    row=self.jobs._row(c,p,wid,e['id']);v=(row.get('output') or {}).get('value')
                    if isinstance(v,dict):
                        metrics=[f"{k[:40]}={x}" for k,x in sorted(v.items()) if type(x) in (int,float)][:8]
                        if metrics:statement+=' Reported numerical outputs: '+', '.join(metrics)+'.'
                findings.append({'classification':'observation','statement':statement[:1000],'uncertainty':'Working evidence only; method, units, applicability and scientific significance require human assessment.','evidence_keys':[e['key']]})
            keys=[e['key'] for e in evidence]
            return {'summary':f"Selected {len(evidence)} working evidence records for the cycle. Human synthesis and disclosure review required.",'findings':findings,'limitations':['No independent scientific validation established; verify interpretation and applicability.'],'contradictions':[],'evidence':evidence_inputs,'konstruct':[{'title':'Working results for review','description':'Review the evidence-linked findings and decide next actions.','evidence_keys':keys}],'stockage':[{'title':'Evidence capture candidate','description':'Consider admission of the selected evidence under existing capture and rights rules.','evidence_keys':keys}],'kompendio':[],'disclosure_reviewed':False}
    def prepare(self,p,wid,id,data,match):
        with self.engine.begin() as c:
            b=self._get(c,p,wid,id,True);check(b['actor']==p.id,'Only cycle author can prepare');check(b['state'] in {'working','changes_requested'},'Cycle is not editable');check(data['disclosure_reviewed'],'Explicit disclosure review required')
            evidence=[self.evidence(c,p,wid,e) for e in data['evidence']];check(len({x['key'] for x in evidence})==len(evidence),'Duplicate evidence key')
            keys={e['key'] for e in evidence}
            for f in data['findings']:
                check(set(f['evidence_keys'])<=keys,'Unknown evidence key');check(f['evidence_keys'] or f['classification'] in {'hypothesis','recommendation'},'Observations and conclusions require evidence')
            for group in ('konstruct','stockage','kompendio'):
                for item in data[group]:check(set(item['evidence_keys'])<=keys,'Unknown projection evidence key')
            check(any(data[k] for k in ('konstruct','stockage','kompendio')),'At least one destination proposal required')
            projection={'format':'katalyse.keen-konnect-return-candidate/1','cycle_id':id,'context':b['context'],'intention':b['intention'],'summary':data['summary'],'findings':data['findings'],'limitations':data['limitations'],'contradictions':data['contradictions'],'evidence':evidence,'destinations':{k:data[k] for k in ('konstruct','stockage','kompendio')},'authority':'Katalyse proposal only','scientific_validation':False,'canonical_artifact':False,'owner_acceptance':False}
            b.update(state='prepared',projection=projection,projection_digest=hashof(projection),review=None);return self._save(c,b,match)
    def review(self,p,wid,id,data,match):
        with self.engine.begin() as c:
            b=self._get(c,p,wid,id,True);check(b['state']=='prepared','Only prepared cycles can be reviewed')
            if p.role!='reviewer' or p.id==b['actor']:raise Fault(403,'POLICY_DENIED','Independent reviewer required')
            self.s.owner.authorize(p,'cycle.review',b);check(data['projection_digest']==b['projection_digest'],'Review must bind exact projection digest')
            for e in b['projection']['evidence']:
                source={k:v for k,v in e.items() if k in {'key','type','id','kind','revision'}}
                check(self.evidence(c,p,wid,source)['digest']==e['digest'],'Evidence changed; prepare a new projection')
            b.update(state='reviewed' if data['decision']=='approve' else 'changes_requested',review={'actor':p.id,'at':now(),**data,'scope':'local projection review only'});return self._save(c,b,match)
    def export(self,p,wid,id):
        with self.engine.connect() as c:
            b=self._get(c,p,wid,id);check(b['state']=='reviewed','Review required');self.s.owner.authorize(p,'cycle.export',b)
            for e in b['projection']['evidence']:
                source={k:v for k,v in e.items() if k in {'key','type','id','kind','revision'}}
                check(self.evidence(c,p,wid,source)['digest']==e['digest'],'Evidence changed; start successor cycle')
            return {'projection':b['projection'],'projection_digest':b['projection_digest'],'review':b['review'],'delivery_state':'not_dispatched','owner_acceptance':False,'canonical_artifact':False}
    def history(self,p,wid,id):
        with self.engine.connect() as c:
            self._get(c,p,wid,id);rows=c.execute(select(cycle_history.c.body).where(cycle_history.c.id==id,cycle_history.c.scope==p.scope).order_by(cycle_history.c.revision)).scalars().all()
            for r in rows:self.s.owner.authorize(p,'cycle.history',r)
            return rows
