from typing import Literal,Annotated
from uuid import UUID
from fastapi import Request,Header
from pydantic import BaseModel,ConfigDict,Field,StrictBool
from .security import authenticate
from .loop import Loop
class Input(BaseModel):model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)
Short=Annotated[str,Field(min_length=1,max_length=1000)]
class Start(Input):
    intention:Annotated[str,Field(min_length=1,max_length=4000)]
    success_criteria:list[Short]=Field(min_length=1,max_length=20)
    predecessor_id:UUID|None=None
class Evidence(Input):
    key:Annotated[str,Field(min_length=1,max_length=80)]
    type:Literal['job','note','corpus','native']
    id:UUID
    kind:str|None=None
    revision:int|None=Field(default=None,ge=1)
class Finding(Input):
    classification:Literal['observation','hypothesis','conclusion','recommendation']
    statement:Short
    uncertainty:Short
    evidence_keys:list[str]=Field(max_length=30)
class Item(Input):
    title:Short
    description:Annotated[str,Field(min_length=1,max_length=4000)]
    evidence_keys:list[str]=Field(max_length=30)
class Prepare(Input):
    summary:Annotated[str,Field(min_length=1,max_length=4000)]
    findings:list[Finding]=Field(min_length=1,max_length=30)
    limitations:list[Short]=Field(min_length=1,max_length=30)
    contradictions:list[Short]=Field(max_length=30)
    evidence:list[Evidence]=Field(min_length=1,max_length=50)
    konstruct:list[Item]=Field(max_length=20)
    stockage:list[Item]=Field(max_length=20)
    kompendio:list[Item]=Field(max_length=20)
    disclosure_reviewed:StrictBool
class Draft(Input):
    evidence:list[Evidence]=Field(min_length=1,max_length=30)
class Review(Input):
    decision:Literal['approve','request_changes']
    projection_digest:str=Field(pattern=r'^sha256:[a-f0-9]{64}$')
    comment:Short

def install_loop(app,service):
    loop=Loop(service);app.state.loop=loop
    base='/api/workbench/v1/workspaces/{wid}/cycles'
    def p(req):return authenticate(req.headers.get('authorization'))
    @app.get(base,tags=['Knowledge loop'])
    def list_cycles(wid:UUID,request:Request):return {'items':loop.list(p(request),str(wid))}
    @app.post(base,status_code=201,tags=['Knowledge loop'])
    def start_cycle(wid:UUID,body:Start,request:Request,idempotency_key:str=Header()):return loop.create(p(request),str(wid),body.model_dump(mode='json'),idempotency_key)
    @app.get(base+'/{id}',tags=['Knowledge loop'])
    def get_cycle(wid:UUID,id:UUID,request:Request):return loop.get(p(request),str(wid),str(id))
    @app.post(base+'/{id}/draft',tags=['Knowledge loop'])
    def draft_cycle(wid:UUID,id:UUID,body:Draft,request:Request):return loop.draft(p(request),str(wid),str(id),[e.model_dump(mode='json') for e in body.evidence])
    @app.post(base+'/{id}/prepare',tags=['Knowledge loop'])
    def prepare_cycle(wid:UUID,id:UUID,body:Prepare,request:Request,if_match:str=Header()):return loop.prepare(p(request),str(wid),str(id),body.model_dump(mode='json'),if_match)
    @app.post(base+'/{id}/review',tags=['Knowledge loop'])
    def review_cycle(wid:UUID,id:UUID,body:Review,request:Request,if_match:str=Header()):return loop.review(p(request),str(wid),str(id),body.model_dump(),if_match)
    @app.get(base+'/{id}/return-package',tags=['Knowledge loop'])
    def return_package(wid:UUID,id:UUID,request:Request):return loop.export(p(request),str(wid),str(id))
    @app.get(base+'/{id}/history',tags=['Knowledge loop'])
    def cycle_history(wid:UUID,id:UUID,request:Request):return {'items':loop.history(p(request),str(wid),str(id))}
