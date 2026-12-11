"""Read-only owner development check for the Atlas-47 pilot, not IK admission."""
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

ORIGIN="http://127.0.0.1:21131"
BASE=ORIGIN+"/api/u/fakeplant/w/fp-electromecanique-informatique/keenkonnect/"

def require(ok,message):
    if not ok: raise ValueError(message)

def digest(value):
    return "sha256:"+hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def validate(r,d):
    require(r["status"]=="PASS" and r["world"]=="fp-electromecanique-informatique" and r["release"]==132 and r["project_id"]==4,"Wrong pilot scope")
    require(r["owner_acceptance"] is False and r["canonical_artifact"] is False and r["author_review_denied"] is True and r["cross_owner_admission"]=="not_admitted","Invalid pilot boundaries")
    require(d["format"]=="fakeplant.katalyse.operator-proposal/1" and d["owner_acceptance"] is False and d["local_demo_review"] is True,"Invalid candidate")
    c=d["source"]["context"]
    require(c["universe"]=="fakeplant" and c["world"]==r["world"] and c["release_id"]==132 and c["project_id"]=="4" and "atlas-47" in c["title"].lower(),"Wrong candidate context")
    require(digest(c)==d["source"]["digest"]==r["context_digest"]==d["snapshot"]["context_digest"],"Context digest mismatch")
    require(digest(d["snapshot"])==d["snapshot_digest"]==r["snapshot_digest"],"Snapshot digest mismatch")
    p=d["package"]
    require(digest(p["projection"])==p["projection_digest"]==p["review"]["projection_digest"]==r["projection_digest"],"Projection digest mismatch")
    require(p["owner_acceptance"] is False and p["canonical_artifact"] is False and p["delivery_state"]=="not_dispatched" and p["review"]["decision"]=="approve","Invalid proposal boundaries")
    require(p["projection"]["cycle_id"]==r["cycle"],"Cycle mismatch")
    task=d["snapshot"]["tasks"]
    counts={s:sum(t["status"]==s for t in task) for s in ("todo","doing","done")}
    require(len(task)>0 and sum(counts.values())==len(task) and counts==r["counts"] and len({t["id"] for t in task})==len(task),"Task mismatch")
    require(len(d["snapshot"]["resource_ids"])==r["resource_count"] and abs(counts["done"]/len(task)-r["completion_ratio"])<1e-9,"Calculation mismatch")
    return p

def local_db(path,r,p):
    require(path.is_file(),"Local atelier absent")
    with sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) as db:
        cycle=db.execute("SELECT workspace_id,body FROM knowledge_cycle WHERE id=?",(r["cycle"],)).fetchone()
        require(cycle and cycle[0]==r["workspace"],"Cycle absent")
        c=json.loads(cycle[1])
        require(c["state"]=="reviewed" and c["projection_digest"]==r["projection_digest"] and c["projection"]==p["projection"] and c["review"]==p["review"],"Cycle state mismatch")
        job=db.execute("SELECT workspace_id,state,tool,output FROM workbench_job WHERE id=?",(r["job"],)).fetchone()
        require(job and tuple(job[:3])==(r["workspace"],"succeeded","data.describe"),"Job absent or incomplete")
        v=json.loads(job[3])["value"]
        require(v["n"]==sum(r["counts"].values()) and abs(v["mean"]-r["completion_ratio"])<1e-9,"Job calculation mismatch")

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**kw): return None

def live_read(r,d):
    path=Path(os.environ["LOCALAPPDATA"])/"FakePlant-Qualification/session.json"
    cookie=next((c["value"] for c in load(path)["cookies"] if c.get("domain")=="127.0.0.1" and c.get("name")=="sessionid"),None)
    require(cookie and all(x not in cookie for x in "\r\n;"),"Saved owner session unavailable")
    opener=build_opener(ProxyHandler({}),NoRedirect())
    def get(url):
        with opener.open(Request(url,headers={"Cookie":"sessionid="+cookie,"Accept":"application/json"}),timeout=10) as resp:
            b=resp.read(2_000_001);require(len(b)<=2_000_000,"Response too large");return json.loads(b)
    get(ORIGIN+"/api/users/me/")
    context=get(BASE+"projects/4/katalyse-context/")
    require(context["context"]==d["source"]["context"] and context["digest"]==r["context_digest"],"Project context changed since pilot")
    rid=r["resource_id"];require(type(rid) is int and rid>0,"Bad resource id")
    resource=get(BASE+f"resources/{rid}/")
    expected="Katalyse-pilot-v1:"+r["snapshot_digest"]+"\n"+d["summary"]+"\n"+d["recommendation"]+"\nProposition de travail; non acceptee. "+r["projection_digest"]
    require(str(resource["project"])=="4" and resource["title"]=="Katalyse - Proposition de revue Atlas-47" and resource["description"]==expected and bool(resource["file"]),"Owner return resource mismatch")

def main():
    try:
        candidates=sorted(Path.home().joinpath("Downloads").glob("Katalyse-Atlas47-*/rapport.json"),key=lambda p:p.stat().st_mtime,reverse=True)
        for f in candidates:
            r=load(f)
            if r.get("status")=="PASS":break
        else: raise ValueError("No completed pilot report in Downloads")
        d=load(f.parent/"proposition-atlas47.txt")
        package=validate(r,d)
        local_db(f.parent/"atelier.sqlite",r,package)
        live_read(r,d)
        print("KATALYSE_FAKEPLANT_RETURN_PASS: project=4 release=132 resource="+str(r["resource_id"])+"; stored cycle/job and live resource metadata verified; historical snapshot; no IK admission")
        return 0
    except Exception as e:
        # Do not print network URLs, credentials, or raw private source rows.
        print("KATALYSE_FAKEPLANT_RETURN_FAIL: "+(str(e) if type(e) is ValueError else type(e).__name__))
        return 1
if __name__=="__main__":raise SystemExit(main())
