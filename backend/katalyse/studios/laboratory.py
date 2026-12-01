import math,statistics,csv,io
from .common import *

def calibration(p):
    from scipy.stats import linregress
    x=numbers(p['reference'],3);y=numbers(p['measured'],len(x),len(x));need(len(set(x))>1,'Reference values must vary')
    fit=linregress(x,y);res=[b-(fit.intercept+fit.slope*a) for a,b in zip(x,y)]
    return {'slope':fit.slope,'intercept':fit.intercept,'r_squared':fit.rvalue**2,'residuals':res,'residual_std':math.sqrt(sum(r*r for r in res)/(len(x)-2)),'note':'Ordinary least squares; instrument acceptance and uncertainty budget are separate.'}

def uncertainty(p):
    components=array(p['components'],1,1000);terms=[]
    for x in components:
        u=number(x['standard_uncertainty']);need(u>=0,'Uncertainty cannot be negative');s=number(x.get('sensitivity',1));terms.append({'name':text(x['name'],100),'variance':(u*s)**2})
    k=positive(p.get('coverage_factor',2));combined=math.sqrt(sum(x['variance'] for x in terms))
    return {'combined_standard_uncertainty':combined,'expanded_uncertainty':k*combined,'coverage_factor':k,'terms':terms,'assumptions':'Independent input uncertainties, first-order propagation, consistent output units'}

def measurements(p):
    rows=array(p['rows'],1,5000);groups={};missing=[]
    for i,r in enumerate(rows):
        key=(text(r['property'],200),text(r['unit'],100));val=r.get('value')
        if val is None:missing.append({'row':i,'reason':text(r['missing_reason'])});continue
        groups.setdefault(key,[]).append(number(val))
    return {'groups':[{'property':k[0],'unit':k[1],'count':len(v),'mean':statistics.mean(v),'sample_sd':statistics.stdev(v) if len(v)>1 else None,'min':min(v),'max':max(v)} for k,v in groups.items()],'missing':missing}
