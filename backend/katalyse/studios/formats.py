"""Portable interchange outputs for controlled local work. No untrusted code execution."""
import csv,io,json,math
from .common import *

def table_csv(p):
    cols=[text(x,100) for x in array(p['columns'],1,100)];need(len(set(cols))==len(cols),'Duplicate column')
    rows=array(p['rows'],0,10000);need(len(rows)*len(cols)<=100000,'Too many cells')
    def safe(x):
        if x is None:return ''
        if isinstance(x,str):
            need(len(x)<=2000,'Cell exceeds bound');return "'"+x if x.lstrip().startswith(('=','+','-','@')) or x.startswith(('\t','\r')) else x
        return number(x)
    o=io.StringIO(newline='');w=csv.writer(o,lineterminator='\n');w.writerow([safe(c) for c in cols])
    for r in rows:w.writerow([safe(x) for x in array(r,len(cols),len(cols))])
    return {'filename':'table.csv','media_type':'text/csv','content':o.getvalue(),'rows':len(rows),'note':'Spreadsheet-formula strings are escaped; keep the original typed data for reproducibility.'}

def notebook(p):
    title=text(p['title'],200);description=text(p['description'],10000);values=numbers(p['values'],1,10000)
    # Fixed source, no user supplied Python is incorporated into executable expressions.
    code='import numpy as np\nvalues = np.array('+json.dumps(values,allow_nan=False)+', dtype=float)\nprint({"mean": float(values.mean()), "count": int(values.size)})\n'
    doc={'nbformat':4,'nbformat_minor':5,'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}},'cells':[{'id':'intro','cell_type':'markdown','metadata':{},'source':['# '+title+'\n',description]},{'id':'analysis','cell_type':'code','metadata':{},'execution_count':None,'outputs':[],'source':code.splitlines(True)}]}
    # User markdown is text in notebook, may render HTML; exported file is never rendered here.
    return {'filename':'analysis.ipynb','media_type':'application/x-ipynb+json','content':json.dumps(doc,ensure_ascii=False,indent=2),'note':'Notebook template; execution is external and not claimed.'}

def openscad(p):
    kind=p.get('shape','box');need(kind in ['box','cylinder'],'Unsupported shape')
    if kind=='box':
        dims=numbers(p['dimensions_mm'],3,3);need(all(0<x<=1e5 for x in dims),'Invalid dimensions');body='cube('+json.dumps(dims)+', center=false);\n';volume=math.prod(dims)
    else:
        radius=positive(p['radius_mm']);height=positive(p['height_mm']);need(max(radius,height)<=1e5,'Invalid dimensions');body=f'cylinder(h={height}, r={radius}, $fn=96);\n';volume=math.pi*radius**2*height
    return {'filename':'geometry.scad','media_type':'text/plain','content':'// Katalyse parametric exchange; millimetres\n'+body,'nominal_volume_mm3':volume,'note':'Analytic primitive only; opens in OpenSCAD, no fabrication or fit validation.'}

def bibtex(p):
    items=array(p['records'],1,250);parts=[]
    def esc(v):
        v=text(v,2000);return ''.join({'\\':r'\textbackslash{}','{':r'\{','}':r'\}','%':r'\%','&':r'\&','#':r'\#','_':r'\_','$':r'\$','^':r'\textasciicircum{}','~':r'\textasciitilde{}'}.get(ch,ch) for ch in v)
    for i,r in enumerate(items):
        fields={'title':esc(r['title'])};authors=r.get('authors',[])
        if authors:fields['author']=' and '.join(esc(a) for a in array(authors,1,50))
        if r.get('year') is not None:fields['year']=str(integer(r['year'],1000,3000))
        if r.get('doi'):fields['doi']=esc(r['doi'])
        parts.append('@misc{katalyse'+str(i+1)+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in fields.items())+'\n}')
    return {'filename':'references.bib','media_type':'application/x-bibtex','content':'\n\n'.join(parts)+'\n','note':'User-supplied bibliographic metadata; verify original sources and citation accuracy.'}
