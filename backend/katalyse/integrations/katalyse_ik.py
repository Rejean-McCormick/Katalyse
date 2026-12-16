"""Opt-in development endpoints. Native demo author/reviewer remain demo only."""
import os
from fastapi import Request
from sqlalchemy import Table,Column,String,JSON,select,insert
from sqlalchemy.exc import IntegrityError
from ..db import metadata
from ..security import authenticate,Fault
from .katalyse_ik_common import *

records=Table("ik_fakeplant_draft_record",metadata,Column("lane",String(80),primary_key=True),Column("kind",String(20),primary_key=True),Column("body",JSON,nullable=False))
def install(app,service):
    # create_all runs at service initialization before this install; table imported earlier.
    @app.post("/api/integrations/v1/katalyse-ik-dev")
    async def exchange(request:Request):
        if os.getenv("KATALYSE_IK_DEV")!="1" or request.client.host not in ("127.0.0.1","::1"):
            raise Fault(403,"POLICY_DENIED","Development lane disabled")
        principal=authenticate(request.headers.get("authorization"))
        if principal.role!="participant" or principal.id!="researcher":raise Fault(403,"POLICY_DENIED")
        try:
            data=await request.json();lane=config()["lane"];op=data["op"]
            def read(c,k):return c.execute(select(records.c.body).where(records.c.lane==lane,records.c.kind==k)).scalar_one_or_none()
            def store(c,k,b):
                prior=read(c,k)
                if prior is not None:
                    need(prior==b,"Divergent replay");return prior
                c.execute(insert(records).values(lane=lane,kind=k,body=b));return b
            if op=="intake":
                body=verify(data["packet"],"konnaxion");e=body["envelope"];check(e);d=e["data"]
                need(e["profile"]["id"]=="katalyse.context.intake" and e["correlation_id"]==lane and e["authority"]["claims"]==["mandate:"+lane],"Invalid intake")
                context=body["context"];need(digest(context["context"])==context["digest"]==d["context_digest"] and {k:context["context"][k] for k in scope()}==scope() and digest(body["intention"])==d["intention_digest"],"Intake digest mismatch")
                with service.engine.begin() as c:
                    prior=read(c,"intake")
                    if prior:
                        need(prior["intake"]==body,"Divergent replay");return sign("katalyse",prior["reply"])
                    reply={"envelope":e,"receipts":receipts(e,"intake:"+lane)}
                    store(c,"intake",{"intake":body,"reply":reply})
                return sign("katalyse",reply)
            with service.engine.connect() as c:intake=read(c,"intake")
            need(intake,"No admitted development intake")
            e0=intake["intake"]["envelope"];ctx=e0["data"]["context_digest"]
            if op=="return":
                wid,cid=data["workspace_id"],data["cycle_id"]
                workspace=service.get(principal,"Workspace",wid,wid)
                need(workspace["preferences"]["operator_imported_context_digest"]==ctx and workspace["preferences"]["ik_dev_lane"]==lane,"Workspace not bound to this intake")
                native=app.state.loop.get(principal,wid,cid)
                need(native["intention"]==intake["intake"]["intention"],"Intention mismatch")
                candidate=app.state.loop.export(principal,wid,cid)
                d=candidate["projection_digest"]
                with service.engine.begin() as c:
                    prior=read(c,"return")
                    if prior:
                        need(prior["candidate"]==candidate and prior["envelope"]["data"]["workspace_ref"]==wid,"Divergent replay");return sign("katalyse",prior)
                    e=envelope("katalyse.return.submit",{"context_digest":ctx,"workspace_ref":wid,"cycle_ref":cid,"proposal_ref":"proposal:"+cid,"projection_digest":d,"review_ref":"review:"+cid,"destination":"konstruct"},e0["authority"]["claims"][0],lane,"return:"+lane)
                    body={"envelope":e,"candidate":candidate};store(c,"return",body)
                return sign("katalyse",body)
            if op=="feedback":
                f=verify(data["packet"],"konnaxion");e=f["envelope"];check(e);d=e["data"]
                with service.engine.begin() as c:
                    sent=read(c,"return");need(sent,"No return sent")
                    prior_e=sent["envelope"];r=verify_receipts(prior_e,f["return_receipt"],"konnaxion")
                    need(e["profile"]["id"]=="katalyse.feedback.submit" and e["correlation_id"]==lane and e["authority"]["claims"]==e0["authority"]["claims"] and d["context_digest"]==ctx and d["proposal_interaction_id"]==prior_e["id"] and d["proposal_fingerprint"]==fingerprint(prior_e) and d["projection_digest"]==prior_e["data"]["projection_digest"] and d["destination"]==prior_e["data"]["destination"] and d["owner_receipt_ref"]==r["receipts"][1]["id"] and digest(f["decision"])==d["decision_digest"] and f["decision"]=={"decision":d["decision"],"proposal_interaction_id":prior_e["id"],"projection_digest":d["projection_digest"],"destination":d["destination"]},"Feedback mismatch")
                    prior=read(c,"feedback")
                    if prior:
                        need(prior["feedback"]==f,"Divergent replay");return sign("katalyse",prior["reply"])
                    reply={"envelope":e,"receipts":receipts(e,"feedback:"+lane)}
                    store(c,"feedback",{"feedback":f,"reply":reply})
                return sign("katalyse",reply)
            raise ValueError("Unknown command")
        except Fault:raise
        except (ValueError,KeyError,TypeError,OSError,IntegrityError) as e:raise Fault(409,"IK_DEV_REJECTED","Invalid or divergent development exchange") from e
