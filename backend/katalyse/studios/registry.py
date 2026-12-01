from . import research,engineering,laboratory,fabrication,data,validation,exchange
# Each entry supplies the exact callable and a runnable sample, not a fictitious external effect.
TOOLS={
 'research.randomize':(research.randomize,{'subjects':['S1','S2','S3','S4'],'groups':['control','treatment'],'seed':42}),
 'research.factorial':(research.factorial,{'factors':{'temperature':[20,30],'pressure':[1,2]},'replicates':2,'seed':42}),
 'research.sample-size':(research.sample_size,{'standardized_effect':0.5,'alpha':0.05,'power':0.8}),
 'engineering.beam':(engineering.beam,{'length_m':1,'force_n':100,'young_pa':200e9,'inertia_m4':1e-8,'outer_fiber_m':0.01}),
 'engineering.tolerance':(engineering.tolerance,{'dimensions':[{'nominal':10,'tolerance':0.1},{'nominal':20,'tolerance':0.2}]}),
 'engineering.linear-system':(engineering.linear_system,{'matrix':[[2,1],[1,3]],'rhs':[4,7]}),
 'engineering.rc-filter':(engineering.rc_filter,{'resistance_ohm':1000,'capacitance_f':1e-6,'frequencies_hz':[10,100,1000]}),
 'laboratory.calibration':(laboratory.calibration,{'reference':[1,2,3,4],'measured':[1.1,2.1,2.9,4.1]}),
 'laboratory.uncertainty':(laboratory.uncertainty,{'components':[{'name':'instrument','standard_uncertainty':0.2},{'name':'repeatability','standard_uncertainty':0.1}]}),
 'laboratory.measurements':(laboratory.measurements,{'rows':[{'property':'temperature','unit':'C','value':20},{'property':'temperature','unit':'C','value':21},{'property':'temperature','unit':'C','missing_reason':'sensor offline'}]}),
 'fabrication.bom':(fabrication.bom,{'build_quantity':2,'items':[{'part':'bolt','quantity':4,'stock':5,'unit_cost':0.5}]}),
 'fabrication.schedule':(fabrication.schedule,{'operations':[{'id':'cut','duration_hours':2},{'id':'assemble','duration_hours':3,'after':['cut']}]}),
 'data.describe':(data.describe,{'values':[1,2,3,4,5]}),
 'data.regression':(data.regression,{'x':[1,2,3,4],'y':[2,4,5,8]}),
 'data.compare-groups':(data.compare_groups,{'a':[2,3,4,5],'b':[4,5,6,7]}),
 'data.correlation':(data.correlation,{'x':[1,2,3,4],'y':[2,3,5,6]}),
 'data.integrate':(data.integrate,{'x':[0,1,2],'y':[0,1,4]}),
 'validation.compare':(validation.compare,{'expected':[1,2,3],'observed':[1.01,2.1,3],'absolute_tolerance':0.05}),
 'validation.evidence-check':(validation.evidence_check,{'criteria':[{'id':'R1','finding':'unverified','evidence':[]}]}),
 'exchange.windows':(exchange.windows,{'start':'2026-12-01T09:00:00Z','end':'2026-12-01T17:00:00Z','busy':[{'start':'2026-12-01T10:00:00Z','end':'2026-12-01T12:00:00Z'}]}),
 'exchange.capability':(exchange.capability,{'observations':[{'dimension':'operate','phase':'before','finding':'Training required','uncertainty':'Not yet measured','evidence':[]}]}),
}
from .explorer import metadata_search
TOOLS['explorer.metadata-search']=(metadata_search,{'provider':'crossref','query':'reproducible research','limit':10,'public_query_confirmed':False})
from . import formats
TOOLS.update({
 'data.csv-export':(formats.table_csv,{'columns':['x','y'],'rows':[[1,2],[2,4],[3,6]]}),
 'data.notebook-export':(formats.notebook,{'title':'Descriptive statistics','description':'Check recorded inputs before executing the notebook.','values':[1,2,3]}),
 'engineering.openscad-export':(formats.openscad,{'shape':'box','dimensions_mm':[10,20,30]}),
 'research.bibtex-export':(formats.bibtex,{'records':[{'title':'Example user-entered reference','authors':['A. Example'],'year':2024}]}),
})
from .pipeline import execute as pipeline_execute
TOOLS['data.pipeline']=(pipeline_execute,{'steps':[{'id':'fit','tool':'data.regression','input':{'x':[1,2,3,4],'y':[2,4,5,8]}},{'id':'compare','tool':'validation.compare','input':{'expected':[2,4,5,8],'observed':{'$step':'fit','path':['predictions']},'absolute_tolerance':1}}]})
