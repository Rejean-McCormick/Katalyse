// Katalyse UI adapter. KeyFlow is a pinned local draft validation module;
// native OpenAPI, server guards and permissions remain authoritative.
import {compile,validate,translate} from './keyflow/engine.mjs';
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
export const isObject=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
export const copy=x=>x===undefined?undefined:structuredClone(x);
export const OMIT=Symbol('omitted');
export const human=s=>String(s).replace(/([a-z0-9])([A-Z])/g,'$1 $2').replaceAll('_',' ').replaceAll('-',' ').replace(/^./,x=>x.toUpperCase());
export function resolveSchema(s,schemas={}){
 if(!s)return {};
 if(s.$ref){const name=s.$ref.split('/').pop();if(!schemas[name])throw Error('Unresolved schema: '+name);return schemas[name];}
 return s;
}
export function schemaKind(s){
 if(own(s,'const'))return 'const';
 if(Array.isArray(s.enum))return 'enum';
 return s.type|| (s.properties?'object':'any');
}
// Generate a tiny KeyFlow blueprint for each compatible scalar. The
// original enum value stays unchanged; option IDs are reversible internal keys.
export function scalarContract(s,title){
 const kind=schemaKind(s);let type,options;
 if(kind==='enum'){type='select';options=s.enum.map((_,i)=>({key:'option-'+i}));}
 else if(['integer','number','boolean'].includes(kind))type=kind;
 else if(kind==='string')type='text';
 else return null;
 const field={id:'value',type,label_key:'field.value.label',required:true};
 if(options)field.options=options;
 // KeyFlow never replaces date-time/UUID/digest and other native checks.
 if(typeof s.minimum==='number')field.min_value=s.minimum;
 if(typeof s.maximum==='number')field.max_value=s.maximum;
 if(typeof s.minLength==='number')field.min_length=s.minLength;
 if(typeof s.maxLength==='number')field.max_length=s.maxLength;
 const b={blueprint_version:'1.0',blueprint_type:'form',form:{id:'KAT-SCALAR',domain:'katalyse',title_key:'form.title',status:'draft'},languages:{source:'en',targets:[]},blocks:[{id:'scalar',title_key:'block.title',fields:[field]}],translations:[{key:'field.value.label',en:title,status:{en:'draft'}}]};
 const result=compile(b);if(!result.ok)throw Error('KeyFlow projection failed: '+result.errors.map(x=>x.message).join('; '));
 return {model:result.model,label:translate(result.model,'field.value.label','en').text,kind,enum:s.enum};
}
export function validateScalar(s,v,title='Value',contract=scalarContract(s,title)){
 const k=schemaKind(s);
 if(k==='const'){if(v!==s.const)throw Error(title+': exact value required.');return v;}
 // An empty string is allowed only where the host schema explicitly permits it,
 // for example an open-ended tool input. Native required strings have minLength.
 if(k==='string'&&typeof v==='string'&&v.trim()===''&&(s.minLength===undefined||s.minLength===0)&&!s.pattern&&!s.format)return v;
 if(contract){
  let input=v;
  if(k==='enum'){const i=s.enum.findIndex(x=>Object.is(x,v));if(i<0)throw Error(title+': select a valid option.');input='option-'+i;}
  const r=validate(contract.model,{value:input});if(!r.ok)throw Error(title+': '+r.errors[0].message);
 }
 if(k==='string'){
  if(s.format==='uuid'&&!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(v))throw Error(title+': a valid UUID is required.');
  if(s.format==='date-time'&&(!/^\d{4}-\d\d-\d\dT\d\d:\d\d(?::\d\d(?:\.\d+)?)?(?:Z|[+-]\d\d:\d\d)$/i.test(v)||!Number.isFinite(Date.parse(v))))throw Error(title+': use an ISO timestamp with timezone, e.g. 2026-12-15T14:00:00Z.');
  if(s.pattern&&!new RegExp(s.pattern).test(v))throw Error(title+': invalid format.');
 }
 return v;
}
export const PARENTS={study_id:'Study',design_id:'EngineeringDesign',protocol_id:'Protocol',experiment_id:'Experiment',plan_id:null,build_id:'BuildRun',search_id:'SearchSession',bundle_id:'ContextBundle',corrects_id:'Observation'};
export function parentKind(name,entity){return name==='plan_id'?(entity==='ExecutionRun'?'AnalysisPlan':'FabricationPlan'):PARENTS[name];}
const IMMUTABLE=new Set([...Object.keys(PARENTS),'protocol_revision','plan_revision','from_revision','project_ref','context_ref','subject_ref','reviewer_ref','operator_ref','source_platform_ref','original_release_ref','offer_ref','idempotency_key','digest','staged_output_ref','rights_ref']);
const SERVER_FIELDS={
 'Study:active':['ethics_ref'],'VerificationCase:reported':['result','evidence_refs'],'BuildRun:completed':['process_records','inspection_refs'],'BuildRun:failed':['process_records','inspection_refs'],'ExecutionRun:admitted':['attempt'],'ExecutionRun:succeeded':['output_refs','runner_receipt'],'ExecutionRun:failed':['runner_receipt'],'ExecutionRun:cancelled':['runner_receipt'],'Review:submitted':['findings','recommendation'],'ReplicationAttempt:reported':['outcome','evidence_refs'],'ReproducibilityManifest:sealed':['review_refs'],'Dispute:resolved':['disposition'],'Dispute:inconclusive':['disposition'],'ContextBundle:reviewed':['coverage'],'AccessRequest:approved':['decision_ref'],'AccessRequest:reserved':['reservation_ref']
};
const REQUIRED_RESULTS={
 'VerificationCase:reported':['result','evidence_refs'],'Review:submitted':['findings','recommendation'],'ReplicationAttempt:reported':['outcome','evidence_refs'],'Dispute:resolved':['disposition'],'Dispute:inconclusive':['disposition'],'ContextBundle:reviewed':['coverage']
};
export const EDITABLE=new Set(['draft','planned','proposed','requested','invited','queued','staged','open']);
export function nativePlan(schemas,entity,action,record,values={}){
 const base=schemas[entity+({create:'Create',revise:'Revision',transition:'Transition'}[action])];
 if(!base)throw Error('No matching native schema.');
 if(action==='create')return {schema:base,initial:copy(values),suggestions:{}};
 if(action==='revise'){
  const changes=base.properties.changes;
  const properties=Object.fromEntries(Object.entries(changes.properties).filter(([k])=>!IMMUTABLE.has(k)));
  return {schema:{...base,properties:{...base.properties,changes:{...changes,properties}}},initial:{reason:'',changes:{}},suggestions:{changes:Object.fromEntries(Object.keys(properties).filter(k=>own(record||{},k)).map(k=>[k,record[k]]))}};
 }
 const branch=base.oneOf.find(s=>s.properties.from_state.const===values.from_state&&s.properties.to_state.const===values.to_state);
 if(!branch)throw Error('Transition not in native contract.');
 const properties={...branch.properties}, key=entity+':'+values.to_state;
 const allowed=SERVER_FIELDS[key]||[],requiredResult=REQUIRED_RESULTS[key]||[];
 const required=[...branch.required];
 if(!allowed.length)delete properties.changes;
 else {
  properties.changes={...properties.changes,properties:Object.fromEntries(Object.entries(properties.changes.properties).filter(([k])=>allowed.includes(k))),required:requiredResult};
  if(requiredResult.length&&!required.includes('changes'))required.push('changes');
 }
 return {schema:{...branch,properties,required},initial:{from_state:values.from_state,to_state:values.to_state,reason:'',evidence_refs:[],...(requiredResult.length?{changes:{}}:{})},suggestions:{}};
}
export function validateShape(s,v,schemas={},path='Form'){
 s=resolveSchema(s,schemas);
 const k=schemaKind(s);
 if(k==='object'){
  if(!isObject(v))throw Error(path+': object expected.');
  if(s.minProperties!==undefined&&Object.keys(v).length<s.minProperties)throw Error(path+': add at least '+s.minProperties+' field(s).');
  if(s.maxProperties!==undefined&&Object.keys(v).length>s.maxProperties)throw Error(path+': too many fields.');
  for(const name of s.required||[])if(!own(v,name))throw Error(path+' / '+human(name)+': required.');
  for(const [name,val] of Object.entries(v)){
   if(s.properties&&own(s.properties,name))validateShape(s.properties[name],val,schemas,path+' / '+human(name));
   else if(s.additionalProperties===false)throw Error(path+' / '+human(name)+': not permitted.');
   else if(isObject(s.additionalProperties))validateShape(s.additionalProperties,val,schemas,path+' / '+human(name));
  }
  if(s.oneOf){const count=s.oneOf.filter(b=>(b.required||[]).every(k=>own(v,k))&&!(b.not?.required||[]).some(k=>own(v,k))).length;if(count!==1)throw Error(path+': choose exactly one valid alternative, e.g. quantity + unit OR missing reason.');}
  if(s.allOf)for(const b of s.allOf){if(b.if&&Object.entries(b.if.properties||{}).every(([k,x])=>v[k]===x.const))for(const n of b.then?.required||[])if(!own(v,n))throw Error(path+' / '+human(n)+': required by binding.');}
 }else if(k==='array'){
  if(!Array.isArray(v))throw Error(path+': list expected.');
  if(v.length<(s.minItems||0)||v.length>(s.maxItems??Infinity))throw Error(path+': invalid number of items.');
  v.forEach((x,i)=>validateShape(s.items||{},x,schemas,path+' / '+(i+1)));
 }else if(k==='any')return v;
 else if(k==='null'){if(v!==null)throw Error(path+': null expected.');}
 else validateScalar(s,v,path);
 return v;
}
// Tool catalog has runnable samples, not exhaustive tool input schemas.
// This is a presentation inference, not a new authoritative validator.
// Keep keys optional, allow additional fields, and provide expert import.
export function inferSample(v){
 if(Array.isArray(v))return {type:'array',items:mergeSamples(v.map(inferSample))};
 if(isObject(v))return {type:'object',properties:Object.fromEntries(Object.entries(v).map(([k,x])=>[k,inferSample(x)])),additionalProperties:true};
 if(v===null)return {};
 return {type:typeof v==='number'?'number':typeof v};
}
function mergeSamples(items){
 if(!items.length)return {};
 if(items.some(x=>schemaKind(x)!==schemaKind(items[0])))return {};
 if(items[0].type==='object'){
  const keys=new Set(items.flatMap(x=>Object.keys(x.properties||{})));
  return {type:'object',properties:Object.fromEntries([...keys].map(k=>[k,mergeSamples(items.filter(x=>own(x.properties||{},k)).map(x=>x.properties[k]))])),additionalProperties:true};
 }
 if(items[0].type==='array')return {type:'array',items:mergeSamples(items.map(x=>x.items))};
 return items[0];
}
export function safeMapKey(k){return typeof k==='string'&&k.trim()!==''&&!['__proto__','prototype','constructor'].includes(k);}
