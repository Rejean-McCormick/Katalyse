"""Operator-run read-only real HTTP handoff, using the existing owner login.
Never transfers credentials into Katalyse, or persists the project as a demo workspace.
"""
import argparse,json,os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from katalyse.integrations.konnaxion_context import validate_context

ORIGIN='http://127.0.0.1:21131'
BASE=ORIGIN+'/api/u/fakeplant/w/fp-electromecanique-informatique/keenkonnect/projects/'
def auth(c):
    try:return c.request.get(ORIGIN+'/api/users/me/',timeout=8000).status==200
    except Exception:return False
def main(args):
    report={'status':'FAIL','scope':'real Konnaxion owner read; no Katalyse admission'}
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=False)
            try:
                ctx=browser.new_context()
                saved=Path(os.getenv('LOCALAPPDATA') or Path.home())/'FakePlant-Qualification/session.json'
                if saved.is_file():
                    try:
                        cookies=[c for c in json.loads(saved.read_text(encoding='utf-8-sig')).get('cookies',[]) if c.get('domain')=='127.0.0.1' and c.get('name') in ('sessionid','csrftoken')]
                        ctx.add_cookies(cookies)
                    except (ValueError,OSError):pass
                if not auth(ctx):
                    page=ctx.new_page();page.goto(ORIGIN+'/accounts/login/')
                    print('Complete the existing Konnaxion login, then press Enter.',flush=True)
                    input()
                    if not auth(ctx):raise RuntimeError('Owner login not confirmed')
                ids=[]
                if args.project_id:ids=[str(args.project_id)]
                else:
                    response=ctx.request.get(BASE,timeout=20000)
                    if not response.ok:raise RuntimeError('Project list HTTP '+str(response.status))
                    rows=response.json()
                    if isinstance(rows,dict):rows=rows.get('results',[])
                    if not isinstance(rows,list):raise RuntimeError('Unknown project list')
                    # Try only projects returned by this owner, preferentially a training project.
                    rows=sorted(rows,key=lambda r:0 if any(x in str(r.get('title','')).casefold() for x in ('vidéo','video','formation','training')) else 1)
                    ids=[str(r['id']) for r in rows if type(r.get('id')) is int and r['id']>0][:25]
                for pid in ids:
                    r=ctx.request.get(BASE+pid+'/katalyse-context/',timeout=15000)
                    if r.status in (403,404):continue
                    if not r.ok:raise RuntimeError(f'Owner context HTTP {r.status}')
                    result=validate_context(r.json())
                    c=result['context']
                    if c['universe']!='fakeplant' or c['world']!='fp-electromecanique-informatique' or c['project_id']!=pid:raise RuntimeError('Context scope mismatch')
                    # No demo identity or persistent Katalyse workspace is created.
                    report.update(status='PASS',project_id=pid,world=c['world'],release_id=c['release_id'],
                                  digest=result['digest'],admission=result['admission'],owner_acceptance=False)
                    break
                else:raise RuntimeError('No authorized project found in the selected World')
            finally:browser.close()
    except Exception as exc:report['error']=str(exc)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return int(report['status']!='PASS')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--project-id',type=int);p.add_argument('--report',type=Path,required=True)
    raise SystemExit(main(p.parse_args()))
