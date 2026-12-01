"""Typed additional workbench API. Existing 172 native operations are unchanged."""
from typing import Any,Literal
from uuid import UUID
from fastapi import Request,Header,Query
from fastapi.responses import Response
from pydantic import BaseModel,ConfigDict,Field,StrictBool
from .security import authenticate,Fault,scope_check
from .jobs import JobStore
from .workbench import Workbench
from .assemblies import inventory
from .studios.registry import TOOLS
from .catalog import STUDIOS

class Input(BaseModel):
    model_config=ConfigDict(extra='forbid')
class Subject(Input):
    kind:str=Field(min_length=1,max_length=80)
    id:UUID
    revision:int=Field(ge=1)
class SubmitJob(Input):
    tool:str=Field(min_length=1,max_length=100)
    input:dict[str,Any]
    subject:Subject|None=None
class CorpusImport(Input):
    title:str=Field(min_length=1,max_length=300)
    text:str=Field(min_length=1,max_length=200000)
    source:str=Field(min_length=1,max_length=1000)
    source_revision:str=Field(min_length=1,max_length=200)
    license:str=Field(min_length=1,max_length=100)
    rights_evidence:str=Field(min_length=1,max_length=2000)
    attribution:str=Field(min_length=1,max_length=500)
    processing_authorized:StrictBool
    export_allowed:StrictBool=False
class Citation(Input):
    document_id:UUID
    quote:str=Field(min_length=1,max_length=4000)
class NoteInput(Input):
    title:str=Field(min_length=1,max_length=300)
    markdown:str=Field(min_length=1,max_length=100000)
    tags:list[str]=Field(default_factory=list,max_length=30)
    export_allowed:StrictBool=False
class Export(Input):
    documents:list[UUID]=Field(default_factory=list,max_length=50)
    notes:list[UUID]=Field(default_factory=list,max_length=50)
    jobs:list[UUID]=Field(default_factory=list,max_length=50)
    export_confirmed:StrictBool=False

# Keep the stable input samples discoverable. These are not generated authority references.
def install_workbench(app,service):
    jobs=JobStore(service);w=Workbench(service);app.state.jobs=jobs;app.state.workbench=w
    def p(req):return authenticate(req.headers.get('authorization'))
    prefix='/api/workbench/v1'
    @app.get(prefix+'/tools',tags=['Workbench'])
    def tools(request:Request):
        p(request);return {'items':[{'id':k,'studio':k.split('.')[0],'sample':sample,'authority':'local-working-result'} for k,(_,sample) in TOOLS.items()]}
    @app.get(prefix+'/assemblies',tags=['Workbench'])
    def assemblies(request:Request):p(request);return inventory()
    @app.get(prefix+'/workspaces/{wid}/jobs',tags=['Workbench'])
    def list_jobs(wid:UUID,request:Request):return {'items':jobs.list(p(request),str(wid))}
    @app.post(prefix+'/workspaces/{wid}/jobs',status_code=202,tags=['Workbench'])
    def submit_job(wid:UUID,body:SubmitJob,request:Request,idempotency_key:str=Header()):return jobs.submit(p(request),str(wid),body.tool,body.input,idempotency_key,body.subject.model_dump(mode="json") if body.subject else None)
    @app.get(prefix+'/workspaces/{wid}/jobs/{id}',tags=['Workbench'])
    def get_job(wid:UUID,id:UUID,request:Request):return jobs.get(p(request),str(wid),str(id))
    @app.get(prefix+'/workspaces/{wid}/jobs/{id}/file',tags=['Workbench'],response_class=Response)
    def get_file(wid:UUID,id:UUID,request:Request):
        principal=p(request);r=jobs.get(principal,str(wid),str(id));service.owner.authorize(principal,'job.export',r)
        value=(r.get('output') or {}).get('value',{});names={'table.csv','analysis.ipynb','geometry.scad','references.bib'}
        if r['state']!='succeeded' or not isinstance(value,dict) or value.get('filename') not in names or not isinstance(value.get('content'),str):raise Fault(404,'NOT_FOUND','No exchange file')
        return Response(value['content'],media_type='application/octet-stream',headers={'Content-Disposition':f'attachment; filename="{value["filename"]}"'})
    @app.post(prefix+'/workspaces/{wid}/jobs/{id}/cancel',tags=['Workbench'])
    def cancel_job(wid:UUID,id:UUID,request:Request):return jobs.cancel(p(request),str(wid),str(id))
    @app.get(prefix+'/workspaces/{wid}/corpus',tags=['Explorer'])
    def list_corpus(wid:UUID,request:Request):return {'items':w.docs(p(request),str(wid))}
    @app.post(prefix+'/workspaces/{wid}/corpus',status_code=201,tags=['Explorer'])
    def import_corpus(wid:UUID,body:CorpusImport,request:Request):return w.import_doc(p(request),str(wid),body.model_dump())
    @app.get(prefix+'/workspaces/{wid}/corpus/{id}',tags=['Explorer'])
    def get_corpus(wid:UUID,id:UUID,request:Request):return w.get_doc(p(request),str(wid),str(id))
    @app.get(prefix+'/workspaces/{wid}/search',tags=['Explorer'])
    def search(wid:UUID,request:Request,q:str=Query(min_length=1,max_length=500),limit:int=Query(20,ge=1,le=50)):return w.search(p(request),str(wid),q,limit)
    @app.post(prefix+'/workspaces/{wid}/citation-check',tags=['Explorer'])
    def citation(wid:UUID,body:Citation,request:Request):return w.citation(p(request),str(wid),str(body.document_id),body.quote)
    @app.get(prefix+'/workspaces/{wid}/notes',tags=['Workbench'])
    def list_notes(wid:UUID,request:Request,studio:str|None=None):
        if studio is not None and studio not in STUDIOS:raise Fault(400,'INPUT_INVALID','Unknown studio')
        return {'items':w.notes(p(request),str(wid),studio)}
    @app.post(prefix+'/workspaces/{wid}/notes/{studio}',status_code=201,tags=['Workbench'])
    def create_note(wid:UUID,studio:str,body:NoteInput,request:Request):return w.write_note(p(request),str(wid),studio,body.model_dump())
    @app.put(prefix+'/workspaces/{wid}/notes/{studio}/{id}',tags=['Workbench'])
    def revise_note(wid:UUID,studio:str,id:UUID,body:NoteInput,request:Request,if_match:str=Header()):return w.write_note(p(request),str(wid),studio,body.model_dump(),str(id),if_match)
    @app.get(prefix+'/workspaces/{wid}/notes/{id}/history',tags=['Workbench'])
    def note_history(wid:UUID,id:UUID,request:Request):return {'items':w.history(p(request),str(wid),str(id))}
    @app.post(prefix+'/workspaces/{wid}/export',tags=['Workbench'],response_class=Response,responses={200:{'content':{'application/zip':{}}}})
    def export(wid:UUID,body:Export,request:Request):
        if not body.export_confirmed:raise Fault(422,'INPUT_INVALID','Explicit export confirmation required')
        data=w.export(p(request),str(wid),list(map(str,body.documents)),list(map(str,body.notes)),list(map(str,body.jobs)),jobs)
        return Response(data,media_type='application/zip',headers={'Content-Disposition':'attachment; filename="katalyse-working-pack.zip"'})
