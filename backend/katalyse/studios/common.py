from math import isfinite
from ..security import Fault

def need(ok, message):
    if not ok: raise Fault(422, 'INPUT_INVALID', message)

def number(x):
    need(isinstance(x,(int,float)) and not isinstance(x,bool) and isfinite(x), 'Expected finite number')
    need(abs(x)<=1e100, 'Number exceeds workbench bounds')
    return float(x)

def integer(x,lo,hi):
    need(type(x) is int and lo<=x<=hi, f'Expected integer in [{lo}, {hi}]')
    return x

def text(x,maxlen=5000):
    need(isinstance(x,str) and 0<len(x.strip())<=maxlen,'Expected nonempty bounded text')
    return x.strip()

def array(x,lo=1,hi=10000):
    need(isinstance(x,list) and lo<=len(x)<=hi,'Array length outside bounds')
    return x

def numbers(x,lo=1,hi=10000): return [number(y) for y in array(x,lo,hi)]

def mapping(x):
    need(isinstance(x,dict),'Expected object')
    return x

def positive(x):
    v=number(x);need(v>0,'Expected positive number');return v
