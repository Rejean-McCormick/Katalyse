import random,math
from .common import *

def randomize(p):
    subjects=[text(x,128) for x in array(p['subjects'],2,5000)]
    groups=[text(x,100) for x in array(p['groups'],2,30)]
    need(len(set(subjects))==len(subjects) and len(set(groups))==len(groups),'Identifiers must be unique')
    seed=integer(p['seed'],0,2**32-1);rng=random.Random(seed);rng.shuffle(subjects)
    return {'assignments':[{'subject':s,'group':groups[i%len(groups)]} for i,s in enumerate(subjects)],'seed':seed,'method':'balanced shuffled allocation','note':'Planning aid; not allocation concealment or ethics approval'}

def factorial(p):
    from itertools import product
    factors=mapping(p['factors']);need(1<=len(factors)<=10,'Factor count outside bounds')
    levels=[array(v,2,20) for v in factors.values()]; reps=integer(p.get('replicates',1),1,50)
    need(math.prod(map(len,levels))*reps<=5000,'Design too large')
    runs=[dict(zip(factors,comb),replicate=i+1) for comb in product(*levels) for i in range(reps)]
    seed=integer(p.get('seed',0),0,2**32-1);random.Random(seed).shuffle(runs)
    return {'runs':[dict(r,run_number=i+1) for i,r in enumerate(runs)],'seed':seed,'method':'full factorial, randomized order'}

def sample_size(p):
    from scipy.stats import norm
    alpha=number(p.get('alpha',.05));power=number(p.get('power',.8));effect=positive(p['standardized_effect'])
    need(0<alpha<1 and .5<power<1 and effect>=.001,'Invalid design assumptions')
    n=math.ceil(2*((norm.ppf(1-alpha/2)+norm.ppf(power))/effect)**2)
    return {'per_group':n,'total':2*n,'assumptions':'Normal approximation; two-sided equal-size independent groups, known common variance, no attrition; not a validated protocol'}
