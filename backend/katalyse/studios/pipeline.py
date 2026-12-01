"""Bounded declarative DAG for local tools; no eval, shell or user code."""
from .common import *

def execute(p):
    from .registry import TOOLS
    from ..jobs import run_tool,environment
    from ..security import digest
    import networkx as nx
    nodes=array(p['steps'],1,12);by_id={};graph=nx.DiGraph()
    def dependencies(v):
        if isinstance(v,dict):
            if '$step' in v:
                need(set(v)<= {'$step','path'},'Step reference cannot contain other fields');yield text(v['$step'],80)
            else:
                for x in v.values():yield from dependencies(x)
        elif isinstance(v,list):
            for x in v:yield from dependencies(x)
    for s in nodes:
        name=text(s['id'],80);need(name not in by_id,'Duplicate step identifier');tool=text(s['tool'],100);need(tool in TOOLS and tool not in ['data.pipeline','explorer.metadata-search'],'Tool not allowed in local pipeline');mapping(s['input']);by_id[name]=s;graph.add_node(name)
    for name,s in by_id.items():
        for dep in dependencies(s['input']):need(dep in by_id,'Unknown step reference');graph.add_edge(dep,name)
    need(nx.is_directed_acyclic_graph(graph),'Pipeline cycle');outputs={};ledger=[]
    def resolve(v):
        if isinstance(v,dict):
            if '$step' in v:
                result=outputs[v['$step']];path=array(v.get('path',[]),0,20)
                for key in path:
                    if isinstance(result,dict):need(isinstance(key,str) and key in result,'Unknown output field');result=result[key]
                    elif isinstance(result,list):result=result[integer(key,0,len(result)-1)]
                    else:raise Fault(422,'INPUT_INVALID','Cannot traverse scalar output')
                return result
            return {k:resolve(x) for k,x in v.items()}
        if isinstance(v,list):return [resolve(x) for x in v]
        return v
    for name in nx.topological_sort(graph):
        step=by_id[name];inp=resolve(step['input']);result=run_tool(step['tool'],inp);outputs[name]=result;ledger.append({'id':name,'tool':step['tool'],'dependencies':list(graph.predecessors(name)),'input_digest':'sha256:'+digest(inp),'output_digest':'sha256:'+digest(result)})
    return {'steps':ledger,'outputs':outputs,'environment':environment(),'note':'All steps are local bounded tools. No physical or external owner effects.'}
