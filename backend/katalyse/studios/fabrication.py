import math,csv,io
from .common import *

def bom(p):
    rows=array(p['items'],1,2000);units=integer(p.get('build_quantity',1),1,100000);merged={}
    for row in rows:
        key=(text(row['part'],200),text(row.get('unit','each'),40));qty=positive(row['quantity']);scrap=number(row.get('scrap_fraction',0));need(0<=scrap<1,'Invalid scrap fraction');price=number(row.get('unit_cost',0));need(price>=0,'Negative cost');stock=number(row.get('stock',0));need(stock>=0,'Negative stock')
        a=merged.setdefault(key,{'part':key[0],'unit':key[1],'required':0,'stock':stock,'unit_cost':price});need(a['stock']==stock and a['unit_cost']==price,'Conflicting stock or cost for same part');a['required']+=qty*units/(1-scrap)
    for a in merged.values():
        if a['unit']=='each':a['required']=math.ceil(a['required'])
        a['shortage']=max(0,a['required']-a['stock']);a['purchase_cost']=a['shortage']*a['unit_cost']
    return {'items':list(merged.values()),'purchase_cost':sum(x['purchase_cost'] for x in merged.values()),'currency':text(p.get('currency','CAD'),10),'note':'Planning estimate only; no inventory reservation or procurement.'}

def schedule(p):
    import networkx as nx
    tasks=array(p['operations'],1,1000);g=nx.DiGraph();dur={}
    for row in tasks:
        name=text(row['id'],100);need(name not in dur,'Duplicate operation');dur[name]=positive(row['duration_hours']);g.add_node(name)
    for row in tasks:
        for dep in array(row.get('after',[]),0,1000):need(dep in dur,'Unknown dependency');g.add_edge(dep,row['id'])
    need(nx.is_directed_acyclic_graph(g),'Dependency cycle');end={};start={}
    for n in nx.topological_sort(g):start[n]=max((end[k] for k in g.predecessors(n)),default=0);end[n]=start[n]+dur[n]
    total=max(end.values());late={}
    for n in reversed(list(nx.topological_sort(g))):late[n]=min((late[k] for k in g.successors(n)),default=total)-dur[n]
    return {'duration_hours':total,'operations':[{'id':n,'start':start[n],'finish':end[n],'float_hours':late[n]-start[n],'critical':abs(late[n]-start[n])<1e-8} for n in g.nodes],'note':'Precedence plan, unlimited resources; not a machine booking.'}
