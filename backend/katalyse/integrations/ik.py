"""Inspect exact supplied IK profiles, without fabricating Katalyse admission."""
import json,hashlib
from pathlib import Path
from ..catalog import ROOT
from ..security import Fault
BASE=ROOT/'contracts/upstream/interaction-kernel'

def catalog():
    lock=json.loads((BASE/'lock.json').read_text());profiles=[]
    for f in lock['files']:
        data=(BASE/f['path']).read_bytes()
        if hashlib.sha256(data).hexdigest()!=f['sha256']:raise Fault(503,'CONTRACT_MISMATCH','Pinned IK source bytes changed')
        if f['path'].endswith('/profile.json'):
            a=json.loads(data);profiles.append({'id':a['id'],'version':a['version'],'source_systems':a.get('source_systems',[]),'target_systems':a.get('target_systems',[]),'katalyse_allowed_as_source':'katalyse' in a.get('source_systems',[]),'katalyse_allowed_as_target':'katalyse' in a.get('target_systems',[]),'sha256':f['sha256']})
    return {'profiles':profiles,'source':lock['source'],'adopted':False,'note':'Snapshot profile scope is evidence, not authorization or live connectivity.'}
