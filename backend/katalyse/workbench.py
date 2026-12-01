"""Operational scratch space with explicit scope, revision, and rights boundaries."""
import re,io,zipfile,json,math
from collections import Counter
from sqlalchemy import select,insert,update
from sqlalchemy.exc import IntegrityError
from .db import corpus_docs,work_notes,work_note_revisions
from .security import Fault,canonical,digest,scope_check
from .service import now,uid
from .catalog import STUDIOS
from .studios.common import need,text,array

WORD=re.compile(r'[^\W_]+',re.UNICODE)
def terms(s):return [x.casefold() for x in WORD.findall(s) if len(x)>1]
# Explicitly declared rights. No licence is inferred from URL or search metadata.
EXPORTABLE={'CC0-1.0','CC-BY-4.0','CC-BY-SA-4.0','public-domain','user-owned'}

class Workbench:
    def __init__(self,service):self.s=service;self.engine=service.engine
    def authorize(self,c,p,wid,action,studio=None,obj=None):
        self.s._workspace(c,p,wid,write=action.endswith(('write','import','delete')),studio=studio)
        self.s.owner.authorize(p,action,obj or {'scope':p.scope,'workspace_id':wid})
    def import_doc(self,p,wid,data):
        title=text(data['title'],300);body=text(data['text'],200000);source=text(data['source'],1000);version=text(data['source_revision'],200);lic=text(data['license'],100);evidence=text(data['rights_evidence'],2000);credit=text(data['attribution'],500)
        need(data.get('processing_authorized') is True,'Explicit processing authorization required');need(data.get('export_allowed',False) is False or lic in EXPORTABLE,'Export requires a supported declared redistribution license')
        record={'title':title,'text':body,'source':source,'source_revision':version,'license':lic,'rights_evidence':evidence,'attribution':credit,'processing_authorized':True,'export_allowed':data.get('export_allowed',False),'rights_status':'user-declared, not independently verified'};fingerprint=digest(record)
        with self.engine.begin() as c:
            self.authorize(c,p,wid,'corpus.import','explorer');old=c.execute(select(corpus_docs).where(corpus_docs.c.scope==p.scope,corpus_docs.c.workspace_id==wid,corpus_docs.c.digest==fingerprint)).mappings().first()
            if old:return self._doc(old)
            if len(c.execute(select(corpus_docs.c.id).where(corpus_docs.c.scope==p.scope,corpus_docs.c.workspace_id==wid).limit(200)).all())>=200:raise Fault(429,'QUOTA_EXCEEDED','Local corpus limited to 200 documents per workspace')
            r=dict(id=uid(),scope=p.scope,workspace_id=wid,actor=p.id,digest=fingerprint,created_at=now(),body=record)
            c.execute(insert(corpus_docs).values(**r));return self._doc(r)
    @staticmethod
    def _doc(r,full=True):
        b=dict(r['body']);
        if not full:b.pop('text',None)
        return {**b,'id':r['id'],'digest':'sha256:'+r['digest'],'created_at':r['created_at'],'canonical_artifact':False}
    def docs(self,p,wid,full=False):
        with self.engine.connect() as c:
            self.authorize(c,p,wid,'corpus.read','explorer');rows=c.execute(select(corpus_docs).where(corpus_docs.c.scope==p.scope,corpus_docs.c.workspace_id==wid).order_by(corpus_docs.c.created_at,corpus_docs.c.id)).mappings().all()
            for r in rows:self.s.owner.authorize(p,'corpus.read',dict(r))
            return [self._doc(r,full) for r in rows]
    def get_doc(self,p,wid,id):
        with self.engine.connect() as c:
            self.authorize(c,p,wid,'corpus.read','explorer');r=c.execute(select(corpus_docs).where(corpus_docs.c.scope==p.scope,corpus_docs.c.workspace_id==wid,corpus_docs.c.id==id)).mappings().first()
            if not r:raise Fault(404,'NOT_FOUND')
            self.s.owner.authorize(p,'corpus.read',dict(r));return self._doc(r)
    def search(self,p,wid,query,limit):
        q=terms(text(query,500));need(bool(q),'Query requires words');docs=self.docs(p,wid,True);counts=[Counter(terms(d['title']+' '+d['text'])) for d in docs];n=len(docs);df={t:sum(t in c for c in counts) for t in set(q)};hits=[]
        for d,c in zip(docs,counts):
            score=sum((1+math.log(c[t]))*math.log(1+(n-df[t]+.5)/(df[t]+.5)) for t in set(q) if c[t]);
            if not score:continue
            words=d['text'];matches=list(re.finditer('|'.join(re.escape(t) for t in set(q)),words,re.I));i=matches[0].start() if matches else 0;start=max(0,i-100);end=min(len(words),i+220)
            hits.append({**{k:v for k,v in d.items() if k!='text'},'score':score,'excerpt':words[start:end],'excerpt_start':start,'excerpt_end':end})
        hits.sort(key=lambda x:(-x['score'],x['id']));return {'query':query,'items':hits[:limit],'searched_documents':n,'matching_documents':len(hits),'coverage':'Local authorized working copies only; lexical ranking, not scientific validity'}
    def citation(self,p,wid,id,quote):
        d=self.get_doc(p,wid,id);quote=text(quote,4000);offset=d['text'].find(quote)
        return {'document_id':id,'document_digest':d['digest'],'quote':quote,'exact_match':offset>=0,'offset':offset if offset>=0 else None,'finding':'literal-match' if offset>=0 else 'not-found','note':'String verification only, does not establish support for an assertion'}
    def note(self,c,p,wid,id):
        r=c.execute(select(work_notes).where(work_notes.c.scope==p.scope,work_notes.c.workspace_id==wid,work_notes.c.id==id)).mappings().first()
        if not r:raise Fault(404,'NOT_FOUND')
        self.authorize(c,p,wid,'note.read',r['studio'],dict(r));return dict(r)
    def notes(self,p,wid,studio):
        with self.engine.connect() as c:
            self.authorize(c,p,wid,'note.read',studio);q=select(work_notes).where(work_notes.c.scope==p.scope,work_notes.c.workspace_id==wid)
            if studio:q=q.where(work_notes.c.studio==studio)
            rows=c.execute(q.order_by(work_notes.c.updated_at.desc()).limit(100)).mappings().all()
            for r in rows:self.authorize(c,p,wid,'note.read',r['studio'],dict(r))
            return [dict(r) for r in rows]
    def write_note(self,p,wid,studio,data,id=None,match=None):
        need(studio in STUDIOS,'Unknown studio');body={'title':text(data['title'],300),'markdown':text(data['markdown'],100000),'tags':[text(x,60) for x in array(data.get('tags',[]),0,30)],'export_allowed':data.get('export_allowed') is True,'status':'working-draft'}
        with self.engine.begin() as c:
            self.authorize(c,p,wid,'note.write',studio)
            if id:
                r=self.note(c,p,wid,id);need(r['studio']==studio,'Cannot change note studio');self.s.owner.authorize(p,'note.write',r)
                if match!=f'"{r["revision"]}"':raise Fault(409,'REVISION_CONFLICT')
                rev=r['revision']+1;changed=c.execute(update(work_notes).where(work_notes.c.id==id,work_notes.c.scope==p.scope,work_notes.c.revision==r['revision']).values(body=body,revision=rev,updated_at=now(),actor=p.id)).rowcount
                if changed!=1:raise Fault(409,'REVISION_CONFLICT')
            else:
                id=uid();rev=1;c.execute(insert(work_notes).values(id=id,scope=p.scope,workspace_id=wid,actor=p.id,studio=studio,revision=rev,updated_at=now(),body=body))
            c.execute(insert(work_note_revisions).values(id=id,revision=rev,scope=p.scope,body={**body,'actor':p.id,'updated_at':now()}));return self.note(c,p,wid,id)
    def history(self,p,wid,id):
        with self.engine.connect() as c:
            r=self.note(c,p,wid,id);rows=c.execute(select(work_note_revisions).where(work_note_revisions.c.scope==p.scope,work_note_revisions.c.id==id).order_by(work_note_revisions.c.revision)).mappings().all()
            for x in rows:self.s.owner.authorize(p,'note.history',dict(x))
            return [dict(x) for x in rows]
    def export(self,p,wid,doc_ids,note_ids,job_ids,job_store):
        # No blanket project export. Explicit per-object selection + export permission.
        from hashlib import sha256
        from .jobs import TERMINAL
        payloads={};omissions=[]
        for id in doc_ids:
            d=self.get_doc(p,wid,id);self.s.owner.authorize(p,'corpus.export',{'scope':p.scope,'id':id,'workspace_id':wid});need(d['export_allowed'] and d['license'] in EXPORTABLE,'Document not cleared for export');payloads[f'corpus/{id}.json']=canonical(d).encode()
        for id in note_ids:
            with self.engine.connect() as c:r=self.note(c,p,wid,id);self.s.owner.authorize(p,'note.export',r)
            need(r['body']['export_allowed'],'Note not cleared for export');payloads[f'notes/{id}.json']=canonical(r).encode()
        for id in job_ids:
            r=job_store.get(p,wid,id);self.s.owner.authorize(p,'job.export',r);need(r['state']=='succeeded','Only completed job results can be exported');need(r['tool']!='explorer.metadata-search','Remote metadata export requires separate rights review');payloads[f'jobs/{id}.json']=canonical({k:r[k] for k in ['id','tool','input','subject','output','created_at','updated_at']}).encode()
        manifest={'format':'katalyse.local-working-pack/1','created_at':now(),'workspace_id':wid,'canonical_artifact':False,'rights':'User declared; redistribution must be reviewed','files':[{'path':k,'sha256':sha256(v).hexdigest(),'bytes':len(v)} for k,v in sorted(payloads.items())],'omissions':['Not a Stockage release or Kristal identity; no owner receipts']}
        need(sum(len(v) for v in payloads.values())<=20_000_000,'Export exceeds budget');f=io.BytesIO()
        with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
            for k,v in payloads.items():z.writestr(k,v)
            z.writestr('manifest.json',canonical(manifest).encode())
        return f.getvalue()
