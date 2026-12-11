"""Bounded context projection. Digest integrity is not proof of owner admission."""
import hashlib,hmac,json,re
from datetime import datetime

FIELDS={'format','authority','universe','world','release_id','project_id','title','status','updated_at','read_only','delegation'}
def validate_context(packet):
    if not isinstance(packet,dict) or set(packet)!={'context','digest'}:raise ValueError('Unexpected packet')
    c=packet['context']
    if not isinstance(c,dict) or set(c)!=FIELDS:raise ValueError('Unexpected context')
    if c['format']!='konnaxion.katalyse-context-preview/1' or c['authority']!='konnaxion' or c['read_only'] is not True or c['delegation'] is not False:raise ValueError('Invalid boundary')
    for key in ('universe','world'):
        if not isinstance(c[key],str) or not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,99}',c[key]):raise ValueError('Invalid scope')
    if type(c['release_id']) is not int or c['release_id']<1:raise ValueError('Invalid release')
    if not isinstance(c['project_id'],str) or not re.fullmatch(r'[1-9][0-9]{0,19}',c['project_id']):raise ValueError('Invalid project')
    if not isinstance(c['title'],str) or not 0<len(c['title'])<=200 or c['status'] not in ('idea','progress','completed','validated'):raise ValueError('Invalid project metadata')
    if not isinstance(c['updated_at'],str) or len(c['updated_at'])>64 or datetime.fromisoformat(c['updated_at']).tzinfo is None:raise ValueError('Invalid revision time')
    actual='sha256:'+hashlib.sha256(json.dumps(c,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
    if not isinstance(packet['digest'],str) or not hmac.compare_digest(actual,packet['digest']):raise ValueError('Digest mismatch')
    return {'context':c,'digest':actual,'admission':'not_admitted','owner_acceptance':False,'authorization_delegated':False}
