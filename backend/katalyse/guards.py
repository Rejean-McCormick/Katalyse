"""Domain guards for all studios. External effects remain blocked until owner evidence is verified."""
from datetime import datetime
from .security import Fault,refs
from .catalog import STUDIOS

def require(condition, reason):
    if not condition: raise Fault(422,'INPUT_INVALID',reason)
def instant(s): return datetime.fromisoformat(s.replace('Z','+00:00'))
PARENTS={'study_id':'Study','design_id':'EngineeringDesign','protocol_id':'Protocol','experiment_id':'Experiment','plan_id':None,'build_id':'BuildRun','search_id':'SearchSession','bundle_id':'ContextBundle','corrects_id':'Observation'}
PINNED={'protocol_revision','plan_revision','from_revision'}
EDITABLE={'draft','planned','proposed','requested','invited','queued','staged','open'}
REVIEW_STATES={'approved','assessed','reviewed','finalized','admitted','verified','resolved','rejected'}
# States which assert actual external owner effects. No client-supplied reference can manufacture these.
OWNER_EFFECTS={
 'ExecutionRun':{'admitted','running','succeeded','failed','cancelled','uncertain'},
 'CaptureIntent':{'submitted','committed','rejected','uncertain'},
 'ResourceOffer':{'published'},'AccessRequest':{'approved','reserved','active','ended','cancelled','expired'},
 'ReproducibilityManifest':{'submitted','published','denied','retracted','superseded'},
 'CorpusBinding':{'admitted'},'CooperationAgreementRef':{'verified'},
 'SearchSession':{'running','complete','partial','failed'},
 'Experiment':{'ready','running'},'BuildRun':{'ready','running'},
 'DesignChange':{'applied'},'Substitution':{'applied'}}
SERVER_FIELDS={('Study','active'):{'ethics_ref'},('VerificationCase','reported'):{'result','evidence_refs'},('BuildRun','completed'):{'process_records','inspection_refs'},('BuildRun','failed'):{'process_records','inspection_refs'},('ExecutionRun','admitted'):{'attempt'},('ExecutionRun','succeeded'):{'output_refs','runner_receipt'},('ExecutionRun','failed'):{'runner_receipt'},('ExecutionRun','cancelled'):{'runner_receipt'},('Review','submitted'):{'findings','recommendation'},('ReplicationAttempt','reported'):{'outcome','evidence_refs'},('ReproducibilityManifest','sealed'):{'review_refs'},('Dispute','resolved'):{'disposition'},('Dispute','inconclusive'):{'disposition'},('ContextBundle','reviewed'):{'coverage'},('AccessRequest','approved'):{'decision_ref'},('AccessRequest','reserved'):{'reservation_ref'}}
REQUIRED_RESULTS={('VerificationCase','reported'):{'result','evidence_refs'},('Review','submitted'):{'findings','recommendation'},('ReplicationAttempt','reported'):{'outcome','evidence_refs'},('Dispute','resolved'):{'disposition'},('Dispute','inconclusive'):{'disposition'},('ContextBundle','reviewed'):{'coverage'}}
def check_entity(kind,b,get,principal):
    for field,parent in PARENTS.items():
        if field not in b: continue
        if field=='plan_id': parent='AnalysisPlan' if kind=='ExecutionRun' else 'FabricationPlan'
        obj=get(b[field],parent)
        if field=='corrects_id': require(obj['experiment_id']==b['experiment_id'],'Correction must belong to the same experiment')
        if field=='protocol_id': require(get(b[field],parent,b['protocol_revision'])['status']=='approved','Protocol revision must be approved')
        if field=='plan_id': require(get(b[field],parent,b['plan_revision'])['status']=='approved','Plan revision must be approved')
        if kind=='DesignChange' and field=='design_id': get(b[field],parent,b['from_revision'])
    for a,z in [('planned_start','planned_end'),('requested_start','requested_end'),('valid_from','valid_until')]:
        if a in b and z in b: require(instant(b[a])<instant(b[z]),'Invalid time interval')
    if kind=='Workspace': require(set(b['enabled_studios'])<=set(STUDIOS),'Unknown studio')
    if kind=='Observation':
        require(('quantity' in b) != ('missing_reason' in b),'Explicit value or missingness required')
        if 'quantity' in b: require(bool(b.get('unit')),'Measured quantity requires unit')
        if 'uncertainty' in b: require(b['uncertainty']>=0,'Negative uncertainty')
        if 'instrument_ref' in b: require('calibration_ref' in b,'Instrument requires calibration reference')
    if kind=='ExecutionRun': require(0<b['cpu_seconds']<=86400 and 0<b['memory_bytes']<=64*1024**3,'Run budget outside local limits')
    if kind=='SearchSession': require(0<b['max_results']<=1000,'Search budget outside local limits')
    if kind=='CaptureIntent': require(len(b['digest'])==71 and b['digest'].startswith('sha256:') and all(c in '0123456789abcdef' for c in b['digest'][7:]),'Invalid capture digest')
    if kind in {'AnalysisPlan','ReproducibilityManifest','Experiment','BuildRun'}:
        for f in {'AnalysisPlan':['input_refs','code_ref','environment_ref'],'ReproducibilityManifest':['work_ref','input_refs','method_refs','tool_refs','output_refs'],'Experiment':[],'BuildRun':['material_refs']}[kind]:
            require(all(r['binding']=='pinned' for r in refs(b[f])),'Reproducible input must be pinned: '+f)
    if kind=='Review': require(b['subject_ref']['binding']=='pinned','Review must pin subject revision')
    if kind=='ReplicationAttempt': require(b['original_release_ref']['binding']=='pinned','Replication must pin release')
def transition(kind,old,command,p,owner):
    state=command['to_state']; changes=command.get('changes',{})
    require(set(changes)<=SERVER_FIELDS.get((kind,state),set()),'Transition contains forbidden edits; use revision before execution')
    require(REQUIRED_RESULTS.get((kind,state),set())<=changes.keys(),'Required result fields missing')
    if state in REVIEW_STATES and kind not in {'ExecutionRun','AccessRequest','CorpusBinding','CooperationAgreementRef'}:
        if p.role!='reviewer' or old['created_by']['id']==p.id: raise Fault(403,'APPROVAL_REQUIRED','Independent reviewer required')
    if kind=='Review' and state in {'accepted','submitted','declined'}:
        if old['reviewer_ref']['id']!=p.id: raise Fault(403,'POLICY_DENIED','Assigned reviewer required')
    if kind=='Study' and state=='active' and old['ethics_required']:
        raise Fault(503,'ADAPTER_DISABLED','Ethics authority verification not installed')
    if kind=='Claim' and state=='submitted': require(bool(old['evidence_refs'] or old['counterevidence_refs']),'Claim needs evidence or counterevidence')
    if kind=='VerificationCase' and state=='reported': require(changes.get('result')!='not_run','Report requires an actual result')
    if kind=='Observation' and state=='superseded': raise Fault(422,'INPUT_INVALID','Use a correction record rather than direct supersession')
    if state in OWNER_EFFECTS.get(kind,set()): owner.resolve_receipt(p,command.get('owner_receipt_ref'),{'id':old['id'],'revision':old['revision'],'state':state})
    if command.get('owner_receipt_ref') or command.get('decision_ref'):
        owner.resolve_receipt(p,command.get('owner_receipt_ref') or command.get('decision_ref'),{'id':old['id'],'revision':old['revision'],'state':state})
