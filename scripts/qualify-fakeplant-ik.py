"""Read-only cross-owner persistence/contract check; historical HMAC keys destroyed."""
import hashlib,json,os,re,sqlite3,sys
from pathlib import Path
from urllib.request import Request,build_opener,ProxyHandler,HTTPRedirectHandler
from urllib.parse import urljoin,urlsplit
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"backend"))
from katalyse.integrations.katalyse_ik_common import SCOPE,digest,fingerprint,validator
ORIGIN="http://127.0.0.1:21131"
BASE=ORIGIN+"/api/u/fakeplant/w/fp-electromecanique-informatique/keenkonnect/"
PREFIX="Katalyse-IK-dev-v1:"
def need(ok,msg):
    if not ok:raise ValueError(msg)
def load(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def packet(p,issuer,lane):
    # Cannot independently authenticate destroyed ephemeral MAC keys.
    need(set(p)=={"lane","issuer","body","mac"} and p["lane"]==lane and p["issuer"]==issuer and re.fullmatch("[a-f0-9]{64}",p["mac"]) is not None,"Malformed historical packet")
    return p["body"]
def historical_check(e):
    # This verifier is for persisted evidence only. The runtime check(e)
    # requires the live lane and its ephemeral keys. Do not recreate them.
    v=validator()  # independently verifies pinned IK contracts/runtime
    try:v.validate_envelope(e)
    except Exception as exc:raise ValueError("Historical IK envelope rejected") from exc
    need(e["data"]["scope"]==SCOPE,"Historical project scope mismatch")
    return v

def validate(r,p):
    need(r["status"]=="PASS" and r["world"]==SCOPE["world"] and r["release"]==132 and r["project_id"]==4,"Wrong report scope")
    need(all(r[k]=="PASS" for k in ("intake","return","feedback","replay")) and all(r[k] is True for k in ("author_review_denied","tampered_signature_rejected","expired_lane_rejected")) and all(r[k] is False for k in ("production_admitted","active_index_changed","canonical_artifact")),"Wrong reported qualification")
    lane=r["lane"];need(re.fullmatch("[a-f0-9]{32}",lane) is not None,"Invalid lane")
    pairs=[("intake","konnaxion","katalyse.context.intake"),("return","katalyse","katalyse.return.submit"),("feedback","konnaxion","katalyse.feedback.submit")]
    result={}
    for k,source,profile in pairs:
        b=packet(p[k],source,lane);e=b["envelope"];v=historical_check(e)
        need(e["profile"]["id"]==profile and e["correlation_id"]==lane and e["authority"]["claims"]==["mandate:"+lane] and e["data"]["context_digest"]==r["context_digest"],"Envelope scope mismatch")
        receipt=packet(p[k+"_receipt"],"katalyse" if source=="konnaxion" else "konnaxion",lane)
        need(receipt["envelope"]==e and len(receipt["receipts"])==2,"Receipt missing")
        for q,status in zip(receipt["receipts"],("accepted","succeeded")):
            v.validate_bound_receipt(e,q);need(q["status"]==status,"Receipt status mismatch")
        result[k]=b;result[k+"_receipt"]=receipt
    i=result["intake"];ret=result["return"];f=result["feedback"]
    e=ret["envelope"];d=e["data"];fd=f["envelope"]["data"]
    need(digest(i["context"]["context"])==i["context"]["digest"]==r["context_digest"] and {k:i["context"]["context"][k] for k in SCOPE}==SCOPE and digest(i["intention"])==i["envelope"]["data"]["intention_digest"],"Intake content mismatch")
    c=ret["candidate"]
    need(digest(c["projection"])==c["projection_digest"]==c["review"]["projection_digest"]==r["projection_digest"]==d["projection_digest"] and c["projection"]["cycle_id"]==r["cycle"]==d["cycle_ref"] and d["workspace_ref"]==r["workspace"],"Candidate mismatch")
    need(c["review"]["decision"]=="approve" and c["owner_acceptance"] is False and c["canonical_artifact"] is False and c["delivery_state"]=="not_dispatched" and d["destination"]=="konstruct","Proposal boundary mismatch")
    rr=result["return_receipt"]["receipts"][1]
    need(rr["data"]["owner_record_ref"]==r["resource_ref"] and fd["proposal_interaction_id"]==e["id"] and fd["proposal_fingerprint"]==fingerprint(e) and fd["projection_digest"]==d["projection_digest"] and fd["destination"]==d["destination"] and fd["owner_receipt_ref"]==rr["id"],"Feedback linkage mismatch")
    need(f["return_receipt"]==p["return_receipt"] and fd["decision"]==r["owner_decision"]=="changes_requested" and digest(f["decision"])==fd["decision_digest"] and f["decision"]=={"decision":fd["decision"],"proposal_interaction_id":e["id"],"projection_digest":d["projection_digest"],"destination":d["destination"]},"Decision mismatch")
    return result
def local_db(path,r,b):
    need(path.is_file(),"Atelier absent")
    with sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) as db:
        records=dict((kind,json.loads(body)) for kind,body in db.execute("SELECT kind,body FROM ik_fakeplant_draft_record WHERE lane=?",(r["lane"],)))
        need(records=={"intake":{"intake":b["intake"],"reply":b["intake_receipt"]},"return":b["return"],"feedback":{"feedback":b["feedback"],"reply":b["feedback_receipt"]}},"Katalyse IK persistence mismatch")
        row=db.execute("SELECT workspace_id,body FROM knowledge_cycle WHERE id=?",(r["cycle"],)).fetchone()
        need(row and row[0]==r["workspace"],"Cycle absent")
        c=json.loads(row[1]);proposal=b["return"]["candidate"]
        need(c["state"]=="reviewed" and c["projection"]==proposal["projection"] and c["review"]==proposal["review"] and c["projection_digest"]==r["projection_digest"],"Cycle mismatch")
        job=db.execute("SELECT workspace_id,state,tool,output FROM workbench_job WHERE id=?",(r["job"],)).fetchone()
        need(job and tuple(job[:3])==(r["workspace"],"succeeded","data.describe"),"Job absent")
        v=json.loads(job[3])["value"];counts=r["counts"]
        need(v["n"]==sum(counts.values()) and abs(v["mean"]-r["completion_ratio"])<1e-9 and abs(counts["done"]/sum(counts.values())-r["completion_ratio"])<1e-9,"Calculation mismatch")
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):return None
def read_owner(r,b):
    state=load(Path(os.environ["LOCALAPPDATA"])/"FakePlant-Qualification/session.json")
    cookie=next((c["value"] for c in state["cookies"] if c.get("domain")=="127.0.0.1" and c.get("name")=="sessionid"),None)
    need(cookie and not any(x in cookie for x in "\r\n;"),"Owner session unavailable")
    op=build_opener(ProxyHandler({}),NoRedirect())
    def get(url):
        with op.open(Request(url,headers={"Cookie":"sessionid="+cookie,"Accept":"application/json"}),timeout=10) as response:
            raw=response.read(4_000_001);need(len(raw)<=4_000_000,"Response too large");return json.loads(raw)
    get(ORIGIN+"/api/users/me/")
    need(get(BASE+"projects/4/katalyse-context/")==b["intake"]["context"],"Live context changed")
    rid=r["resource_ref"];need(re.fullmatch("resource:[1-9][0-9]*",rid) is not None,"Bad resource ref")
    direct=get(BASE+"resources/"+rid.split(":")[1]+"/")
    title=PREFIX+r["lane"]+":return"
    expected={"submission":b["return"],"reply":b["return_receipt"]}
    need(str(direct["project"])=="4" and direct["title"]==title and direct["description"].startswith(PREFIX) and json.loads(direct["description"][len(PREFIX):])==expected,"Konnaxion resource mismatch")
    url=BASE+"resources/?project=4";found={}
    for _ in range(20):
        need(urlsplit(url)._replace(query="",fragment="").geturl()==BASE+"resources/","Bad pagination")
        page=get(url)
        batch=page if isinstance(page,list) else page["results"]
        for x in batch:
            if str(x.get("project"))=="4" and x.get("title","").startswith(PREFIX+r["lane"]+":"):
                k=x["title"].rsplit(":",1)[1]
                need(k not in found,"Duplicate owner record")
                found[k]=json.loads(x["description"][len(PREFIX):])
        if isinstance(page,list) or not page.get("next"):break
        url=urljoin(url,page["next"])
    else:raise ValueError("Pagination limit")
    need(found=={"intake":b["intake"],"return":expected,"feedback":b["feedback"]},"Konnaxion owner records mismatch")
def main():
    try:
        reports=sorted((Path.home()/"Downloads").glob("Katalyse-IK-Owners-*/rapport.json"),key=lambda p:p.stat().st_mtime,reverse=True)
        for p in reports:
            r=load(p)
            if r.get("status")=="PASS":break
        else:raise ValueError("No successful IK owner pilot report")
        b=validate(r,load(p.parent/"ik-proof.json"))
        local_db(p.parent/"atelier.sqlite",r,b);read_owner(r,b)
        print("KATALYSE_IK_DEV_READBACK_PASS: 3 profile exchanges, 6 bound receipts, 2 owner stores, no duplicates; MAC evidence historical only; no production admission")
        return 0
    except Exception as e:
        from urllib.error import HTTPError
        detail=str(e) if type(e) is ValueError else ("HTTP "+str(e.code) if isinstance(e,HTTPError) else type(e).__name__)
        print("KATALYSE_IK_DEV_READBACK_FAIL: "+detail);return 1
if __name__=="__main__":raise SystemExit(main())
