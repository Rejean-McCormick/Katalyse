"""Bounded metadata connectors; never ingest remote full text or claim source custody."""
import os,json,re
from urllib.parse import urlencode
from urllib.request import Request,urlopen,HTTPRedirectHandler,build_opener
from urllib.error import URLError,HTTPError
from .common import *
from ..service import now

PROVIDERS={
 'crossref':{'url':'https://api.crossref.org/works','docs':'https://www.crossref.org/documentation/retrieve-metadata/rest-api/'},
 'europe-pmc':{'url':'https://www.ebi.ac.uk/europepmc/webservices/rest/search','docs':'https://europepmc.org/RestfulWebService'},
}
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kw): return None

def fetch(provider,query,limit):
    need(provider in PROVIDERS,'Unknown provider');need(os.getenv('KATALYSE_ALLOW_PUBLIC_SEARCH')=='1','Public search disabled; operator must enable egress')
    params={'query.bibliographic':query,'rows':limit,'select':'DOI,title,author,published,URL,type,license'} if provider=='crossref' else {'query':query,'format':'json','pageSize':limit,'resultType':'lite'}
    contact=os.getenv('KATALYSE_SEARCH_CONTACT','');
    if contact and provider=='crossref':params['mailto']=contact
    url=PROVIDERS[provider]['url']+'?'+urlencode(params);headers={'Accept':'application/json','User-Agent':'Katalyse/0.2 (bounded metadata search'+('; '+contact if contact else '')+')'}
    try:
        with build_opener(NoRedirect).open(Request(url,headers=headers),timeout=12) as response:
            raw=response.read(2_000_001)
        need(len(raw)<=2_000_000,'Provider response exceeds bound');return json.loads(raw),url
    except (HTTPError,URLError,TimeoutError,ValueError) as e:raise Fault(503,'SOURCE_UNAVAILABLE',f'{provider} search unavailable') from e

def metadata_search(p):
    query=text(p['query'],500);provider=text(p['provider'],40);limit=integer(p.get('limit',10),1,25)
    need(p.get('public_query_confirmed') is True,'Confirm query contains no private or sensitive information')
    data,url=fetch(provider,query,limit);records=[]
    if provider=='crossref':
        for r in data.get('message',{}).get('items',[])[:limit]:
            if not isinstance(r,dict):continue
            doi=r.get('DOI');title=(r.get('title') or ['Untitled'])[0]
            records.append({'id':doi,'title':title,'authors':[' '.join(filter(None,[a.get('given'),a.get('family')])) for a in (r.get('author') or [])[:30]],'year':((r.get('published') or {}).get('date-parts') or [[None]])[0][0],'doi':doi,'source_url':r.get('URL'),'license_indicators':[a.get('URL') for a in (r.get('license') or [])[:10]],'type':r.get('type')})
    else:
        for r in data.get('resultList',{}).get('result',[])[:limit]:
            records.append({'id':str(r.get('source',''))+':'+str(r.get('id','')),'title':r.get('title'),'authors':r.get('authorString'),'year':r.get('pubYear'),'doi':r.get('doi'),'source_url':('https://europepmc.org/article/'+str(r.get('source'))+'/'+str(r.get('id'))) if r.get('source') and r.get('id') else None,'open_access_indicator':r.get('isOpenAccess')})
    return {'provider':provider,'query':query,'retrieved_at':now(),'request_url':url,'records':records,'coverage':'Bounded metadata only; no full text fetched; rights and claims not verified'}
