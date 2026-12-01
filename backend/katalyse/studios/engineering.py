import math
from .common import *

def beam(p):
    # Ideal simply-supported beam, central point load, linear elasticity, SI.
    L=positive(p['length_m']);F=positive(p['force_n']);E=positive(p['young_pa']);I=positive(p['inertia_m4']);c=positive(p['outer_fiber_m'])
    M=F*L/4;return {'reaction_n':F/2,'max_moment_nm':M,'max_stress_pa':M*c/I,'deflection_m':F*L**3/(48*E*I),'assumptions':'Simply supported, central static point load, small deflections, Euler–Bernoulli, no buckling or safety factor. Not a design certification.'}

def tolerance(p):
    items=array(p['dimensions'],1,1000);values=[(number(x['nominal']),positive(x['tolerance'])) for x in items]
    return {'nominal_sum':sum(x for x,t in values),'worst_case':sum(t for x,t in values),'rss':math.sqrt(sum(t*t for x,t in values)),'note':'All dimensions must use the same unit; RSS assumes independent centered variation.'}

def linear_system(p):
    import numpy as np
    rows=array(p['matrix'],1,100);a=np.asarray([numbers(r,len(rows),len(rows)) for r in rows]);b=np.asarray(numbers(p['rhs'],len(rows),len(rows)))
    try: x=np.linalg.solve(a,b)
    except np.linalg.LinAlgError: raise Fault(422,'INPUT_INVALID','Singular matrix')
    return {'solution':x.tolist(),'residual_norm':float(np.linalg.norm(a@x-b)),'condition_number':float(np.linalg.cond(a))}

def rc_filter(p):
    r=positive(p['resistance_ohm']);c=positive(p['capacitance_f']);freq=numbers(p['frequencies_hz'],1,1000);need(min(freq)>=0,'Frequency must be nonnegative')
    return {'cutoff_hz':1/(2*math.pi*r*c),'response':[{'hz':f,'gain':1/math.hypot(1,2*math.pi*f*r*c),'phase_rad':-math.atan(2*math.pi*f*r*c)} for f in freq],'model':'ideal first-order RC low pass'}
