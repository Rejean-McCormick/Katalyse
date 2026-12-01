from datetime import datetime,timezone
from .common import *

def dt(s):
    d=datetime.fromisoformat(text(s,50).replace('Z','+00:00'));need(d.tzinfo is not None,'Timezone required');return d.astimezone(timezone.utc)

def windows(p):
    start,end=dt(p['start']),dt(p['end']);need(start<end,'Invalid interval');busy=[]
    for r in array(p.get('busy',[]),0,1000):
        a,b=dt(r['start']),dt(r['end']);need(a<b,'Invalid busy interval');a,b=max(a,start),min(b,end)
        if a<b:busy.append((a,b))
    cur=start;free=[]
    for a,b in sorted(busy):
        if cur<a:free.append((cur,a))
        cur=max(cur,b)
    if cur<end:free.append((cur,end))
    return {'windows':[{'start':a.isoformat(),'end':b.isoformat()} for a,b in free],'note':'Computed from submitted schedule, not live owner availability or a reservation.'}

def capability(p):
    dimensions=['operate','diagnose','maintain','interpret','validate','adapt','govern','transmit','remember','reconfigure'];out={d:{'before':None,'after':None} for d in dimensions}
    for row in array(p['observations'],1,100):
        d=row['dimension'];need(d in out,'Unknown dimension');when=row['phase'];need(when in ('before','after'),'Unknown phase');need(out[d][when] is None,'Duplicate observation');out[d][when]={'finding':text(row['finding']),'evidence':array(row.get('evidence',[]),0,100),'uncertainty':text(row['uncertainty'])}
    return {'dimensions':out,'missing':[d for d,v in out.items() if None in v.values()],'note':'Qualitative comparison, no aggregate score or inferred causal effect.'}
