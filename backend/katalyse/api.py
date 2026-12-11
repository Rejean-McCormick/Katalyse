"""FastAPI implementation generated from the authored 172-operation native contract."""
import json,os,copy
from pathlib import Path
from uuid import uuid4,UUID
from fastapi import FastAPI,Request
from fastapi.responses import JSONResponse,FileResponse
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.utils import get_openapi
from .workbench_api import install_workbench
from .loop_api import install_loop
from .integrations.katalyse_ik import install as install_katalyse_ik
from .integrations.ik import catalog as ik_catalog
from .catalog import ROOT,OPENAPI,CATALOG,SCHEMAS,ENTITIES
from .security import authenticate,Fault
from .service import Service
from .demo_tools import install_demo_routes
from .projections import install_projection_routes

def create_app(service=None):
    service=service or Service()
    app=FastAPI(title='Katalyse',version='0.3.0',docs_url='/api/docs',openapi_url='/api/openapi.json')
    app.state.service=service
    def full_openapi():
        if app.openapi_schema:return app.openapi_schema
        # Original contract paths are mounted at /api/v1; workbench paths are concrete.
        native=copy.deepcopy(OPENAPI);native['servers']=[{'url':'/'}];native['paths']={'/api/v1'+k:v for k,v in native['paths'].items()}
        actual=get_openapi(title='Katalyse',version='0.3.0',routes=[r for r in app.routes if getattr(r,'path','').startswith(('/api/workbench/v1','/api/integrations/v1'))])
        native['paths'].update(actual['paths']);native['components']['schemas'].update(actual.get('components',{}).get('schemas',{}));native['info']['version']='0.3.0'
        native['components'].setdefault('securitySchemes',{})['bearerAuth']={'type':'http','scheme':'bearer'};native['security']=[{'bearerAuth':[]}]
        app.openapi_schema=native;return native
    app.openapi=full_openapi
    @app.exception_handler(Fault)
    async def fault_handler(request,exc):
        # Diagnostic details are restricted to safe messages in this local demo.
        return JSONResponse({'code':exc.code,'correlation_id':str(uuid4()),'message_key':exc.detail,'retryable':exc.status==503},status_code=exc.status)
    @app.exception_handler(RequestValidationError)
    async def validation_handler(request,exc):
        return JSONResponse({'code':'INPUT_INVALID','correlation_id':str(uuid4()),'message_key':'Invalid request fields','retryable':False},status_code=422)
    @app.middleware('http')
    async def bounds(request,call_next):
        if request.method in {'POST','PUT','PATCH'}:
            try:
                if int(request.headers.get('content-length','0'))>2_000_000:raise ValueError()
            except ValueError:return JSONResponse({'code':'INPUT_INVALID','correlation_id':str(uuid4()),'message_key':'Body too large','retryable':False},status_code=400)
            # Stream and bound even if Content-Length is absent or forged.
            chunks=[];total=0
            async for chunk in request.stream():
                total+=len(chunk)
                if total>2_000_000:return JSONResponse({'code':'INPUT_INVALID','correlation_id':str(uuid4()),'message_key':'Body too large','retryable':False},status_code=400)
                chunks.append(chunk)
            request._body=b''.join(chunks)
        response=await call_next(request);response.headers['X-Content-Type-Options']='nosniff';response.headers['Referrer-Policy']='no-referrer';response.headers['Cache-Control']='no-store';return response
    @app.get('/healthz')
    def health():return {'status':'ok','mode':os.getenv('KATALYSE_MODE','disabled'),'production_qualified':False}
    @app.get('/api/v1/catalog')
    def catalog(request:Request):authenticate(request.headers.get('authorization'));return {'entities':CATALOG,'schemas':SCHEMAS}
    def make_handler(op,path):
        oid=op['operationId'];kind=next((k for k in sorted(ENTITIES,key=len,reverse=True) if oid.endswith(k)),None)
        action=next((a for a in ['list','create','get','transition','revise'] if oid.startswith(a)),None)
        async def handler(request:Request):
            p=authenticate(request.headers.get('authorization'));params=request.path_params
            id=params.get('id');wid=params.get('workspace_id') or (id if kind=='Workspace' else None)
            for val in params.values():
                try:UUID(val)
                except ValueError:raise Fault(400,'INPUT_INVALID','Invalid UUID')
            if oid=='listAssemblies':return {'items':[]}
            if action=='list':
                try:limit=int(request.query_params.get('limit',50));assert 1<=limit<=100
                except Exception:raise Fault(400,'INPUT_INVALID','Invalid limit')
                return service.list(p,'events' if oid=='listEvents' else kind,wid,request.query_params.get('cursor'),limit)
            if action=='get':return service.get(p,kind,wid,id)
            if action in {'create','transition','revise'}:
                try:
                    raw=await request.body()
                    if len(raw)>2_000_000:raise ValueError()
                    payload=json.loads(raw,parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
                    if not isinstance(payload,dict):raise ValueError()
                except Exception:raise Fault(400,'INPUT_INVALID','Expected bounded JSON object')
                result=service.command(p,kind,action,wid,id,payload,request.headers.get('idempotency-key'),request.headers.get('if-match'))
                return JSONResponse(result,status_code=201 if action=='create' else 200,headers={'ETag':f'"{result["revision"]}"'})
            raise Fault(503,'ADAPTER_DISABLED')
        handler.__name__=oid;return handler
    for path,ops in OPENAPI['paths'].items():
        for method,op in ops.items():
            if method not in {'get','post','put','patch','delete'}:continue
            app.add_api_route('/api/v1'+path,make_handler(op,path),methods=[method.upper()],operation_id=op['operationId'])
    @app.get('/api/v1/history/{kind}/{wid}/{id}')
    def history(kind:str,wid:str,id:str,request:Request):
        p=authenticate(request.headers.get('authorization'))
        if kind not in ENTITIES:raise Fault(404,'NOT_FOUND')
        return {'items':service.history(p,kind,wid,id)}
    @app.get('/api/integrations/v1/ik-profiles')
    def ik_profiles(request:Request):authenticate(request.headers.get('authorization'));return ik_catalog()
    install_workbench(app,service)
    install_loop(app,service)
    install_katalyse_ik(app,service)
    install_demo_routes(app,service)
    install_projection_routes(app,service)
    app.mount('/static',StaticFiles(directory=ROOT/'frontend'),name='static')
    @app.get('/')
    def index():return FileResponse(ROOT/'frontend/index.html')
    if (ROOT/'frontend/react/dist/index.html').is_file():
        app.mount('/workbench',StaticFiles(directory=ROOT/'frontend/react/dist',html=True),name='react-workbench')
    return app
app=create_app()
