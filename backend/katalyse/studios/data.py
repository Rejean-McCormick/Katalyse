from .common import *

def describe(p):
    import numpy as np
    from scipy import stats
    a=np.array(numbers(p['values'],1,10000));return {'n':len(a),'mean':float(a.mean()),'median':float(np.median(a)),'std_sample':float(a.std(ddof=1)) if len(a)>1 else None,'quantiles':dict(zip(['q25','q75'],np.quantile(a,[.25,.75]).tolist())),'min':float(a.min()),'max':float(a.max()),'missing':0}

def regression(p):
    from scipy.stats import linregress
    x=numbers(p['x'],3);y=numbers(p['y'],len(x),len(x));need(len(set(x))>1,'X must vary');r=linregress(x,y)
    return {'slope':r.slope,'intercept':r.intercept,'r_squared':r.rvalue**2,'p_value':r.pvalue,'standard_error':r.stderr,'predictions':[r.intercept+r.slope*v for v in x],'assumptions':'Linear model; inferential statistics assume independent, homoskedastic, normally distributed errors.'}

def compare_groups(p):
    from scipy import stats
    import numpy as np
    a=np.array(numbers(p['a'],2));b=np.array(numbers(p['b'],2));need(a.var(ddof=1)+b.var(ddof=1)>0,'Degenerate variance')
    t=stats.ttest_ind(a,b,equal_var=False);ci=t.confidence_interval()
    return {'mean_difference':float(a.mean()-b.mean()),'statistic':float(t.statistic),'p_value':float(t.pvalue),'df':float(t.df),'confidence_95':[float(ci.low),float(ci.high)],'method':'Welch independent two-sample t-test','note':'Does not establish causality or validate a hypothesis.'}

def correlation(p):
    import numpy as np
    from scipy.stats import pearsonr
    x=numbers(p['x'],3);y=numbers(p['y'],len(x),len(x));need(len(set(x))>1 and len(set(y))>1,'Both variables must vary');r=pearsonr(x,y)
    return {'r':float(r.statistic),'p_value':float(r.pvalue),'n':len(x)}

def integrate(p):
    from scipy.integrate import trapezoid
    x=numbers(p['x'],2);y=numbers(p['y'],len(x),len(x));need(all(b>a for a,b in zip(x,x[1:])),'X must strictly increase')
    return {'integral':float(trapezoid(y,x=x)),'method':'Trapezoidal numerical quadrature'}
