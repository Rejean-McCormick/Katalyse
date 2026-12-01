"""Development principal provider only. No production policy substitution."""
import os, hmac, json, hashlib
from dataclasses import dataclass
from uuid import uuid4
class Fault(Exception):
    def __init__(self,status,code,detail=None):
        self.status=status;self.code=code;self.detail=detail or code.lower()
        super().__init__(self.detail)
@dataclass(frozen=True)
class Principal:
    id:str
    scope:str
    role:str
    def ref(self): return {'owner':'demo-identity','kind':'actor','id':self.id,'scope':self.scope,'binding':'live'}
def authenticate(header):
    if os.getenv('KATALYSE_MODE','disabled') != 'demo':
        raise Fault(503,'OWNER_UNAVAILABLE','Qualified identity and policy bridge not installed')
    if not header or not header.startswith('Bearer '): raise Fault(401,'POLICY_DENIED','Bearer authentication required')
    token=header[7:]
    # Tokens are explicit configuration, never hardcoded or accepted from query parameters.
    for env,actor,scope,role in [('KATALYSE_DEMO_TOKEN','researcher','demo-lab','participant'),('KATALYSE_REVIEWER_TOKEN','reviewer','demo-lab','reviewer'),('KATALYSE_OTHER_TOKEN','other','other-lab','participant')]:
        expected=os.getenv(env,'')
        if expected and hmac.compare_digest(expected,token): return Principal(actor,scope,role)
    raise Fault(401,'POLICY_DENIED','Unknown principal')
def canonical(value): return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(value): return hashlib.sha256(canonical(value).encode()).hexdigest()
def refs(value):
    if isinstance(value,dict):
        if {'owner','kind','id','scope','binding'} <= value.keys(): yield value
        else:
            for v in value.values(): yield from refs(v)
    elif isinstance(value,list):
        for v in value: yield from refs(v)
def scope_check(value,principal):
    for r in refs(value):
        if r['scope']!=principal.scope: raise Fault(403,'POLICY_DENIED','Reference scope mismatch')
