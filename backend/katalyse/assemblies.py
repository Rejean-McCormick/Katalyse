"""Runtime inventory of actual local packages, distinct from admitted owner assemblies."""
import importlib.metadata as md,os
from .studios.registry import TOOLS
from .studios.explorer import PROVIDERS
from .jobs import environment
PACKAGES={'numpy':('https://numpy.org/','BSD-3-Clause','Numerical arrays and linear algebra'), 'scipy':('https://scipy.org/','BSD-3-Clause','Statistical tests and numerical integration'), 'networkx':('https://networkx.org/','BSD-3-Clause','Dependency graphs and scheduling')}
def inventory():
    out=[]
    for name,(url,license_hint,purpose) in PACKAGES.items():
        try:dist=md.distribution(name);version=dist.version;license_metadata=dist.metadata.get('License-Expression') or dist.metadata.get('License') or 'not declared'
        except md.PackageNotFoundError:version=None;license_metadata=None
        out.append({'id':name,'kind':'technology','version':version,'source':url,'license_hint':license_hint,'installed_license_metadata':str(license_metadata)[:500] if license_metadata else None,'purpose':purpose,'state':'local-test-available' if version else 'not-installed','qualified':False,'contracts':{'identity_access':'workbench scope (demo only)','canonical_ids':'local job ID, not upstream identity','events':'local persisted job state','artifacts':'scratch output; capture unconnected','portability':'input/output digests and runtime version; no full environment lock'}})
    for name,p in PROVIDERS.items():out.append({'id':name,'kind':'metadata-connector','state':'enabled-for-controlled-test' if os.getenv('KATALYSE_ALLOW_PUBLIC_SEARCH')=='1' else 'disabled','source':p['docs'],'qualified':False,'purpose':'Bounded public bibliographic metadata search; rights not inferred'})
    return {'items':out,'environment':environment(),'admitted_owner_assemblies':0}
