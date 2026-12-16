import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createForm,nativePlan,inferSample} from '../../frontend/structured-forms.mjs';
import {validateShape,safeMapKey,parentKind} from '../../frontend/structured-model.mjs';
// Minimal DOM harness: checks construction, control events and payload recovery.
// Not a browser layout or accessibility qualification.
class Element {
 constructor(tag){this.tagName=tag.toUpperCase();this.children=[];this.value='';this.checked=false;this.hidden=false;this.listeners={};this.classList={add(){}};}
 append(...nodes){for(const child of nodes){child.parent=this;this.children.push(child);}}
 replaceChildren(...nodes){this.children=[];this.append(...nodes);}
 remove(){if(this.parent)this.parent.children=this.parent.children.filter(x=>x!==this);}
 addEventListener(k,fn){this.listeners[k]=fn;}
 dispatch(k){this.listeners[k]?.();}
}
globalThis.document={createElement:tag=>new Element(tag)};
const fixtureRoot=process.env.KATALYSE_ROOT||new URL('../../',import.meta.url).pathname;
const schema=JSON.parse(fs.readFileSync(fixtureRoot+'/docs/technical-reference/openapi.json','utf8')).components.schemas;
const fixtures=JSON.parse(fs.readFileSync(fixtureRoot+'/docs/technical-reference/fixtures/create-examples.json','utf8'));
const samples=JSON.parse(fs.readFileSync(new URL('./tool-samples.json',import.meta.url),'utf8'));
const json=x=>JSON.parse(JSON.stringify(x));
const nodes=n=>[n,...n.children.flatMap(nodes)];
const create=(s,v,options={})=>createForm(s,v,{schemas:schema,...options});
for(const {entity,valid_create,invalid_create_extra_scope} of fixtures)test('native payload: '+entity,()=>{
 const p=nativePlan(schema,entity,'create',null,valid_create);const f=create(p.schema,p.initial,{entity});assert.deepEqual(json(f.read()),valid_create);
 assert.throws(()=>validateShape(p.schema,invalid_create_extra_scope,schema),/not permitted/);
});
for(const [tool,sample] of Object.entries(samples))test('tool sample: '+tool,()=>assert.deepEqual(json(create(inferSample(sample),sample).read()),sample));
for(const [name,s] of Object.entries(schema).filter(([k])=>k.endsWith('Transition')))test('transition projection: '+name,()=>{
 const entity=name.slice(0,-10);for(const b of s.oneOf){const v={from_state:b.properties.from_state.const,to_state:b.properties.to_state.const};const p=nativePlan(schema,entity,'transition',null,v);assert.equal(p.initial.from_state,v.from_state);assert.equal(p.initial.to_state,v.to_state);assert.ok(p.schema.properties.evidence_refs);assert.ok(p.schema.properties.reason);create(p.schema,p.initial,{entity});}
});
test('revision only selected changes; existing values suggested and immutable parents absent',()=>{const p=nativePlan(schema,'Hypothesis','revise',{statement:'Original',study_id:'550e8400-e29b-41d4-a716-446655440000'});assert.ok(!p.schema.properties.changes.properties.study_id);const f=create(p.schema,p.initial,{suggestions:p.suggestions,entity:'Hypothesis'});assert.throws(()=>f.read());const all=nodes(f.element);const reason=all.find(x=>x.tagName==='TEXTAREA');reason.value='Update wording';const statement=all.find(x=>x.tagName==='LABEL'&&x.children.some(c=>c.tagName==='INPUT'&&c.type==='checkbox')&&x.children.some(c=>c.textContent==='Statement'));const toggle=statement.children[0];toggle.checked=true;toggle.dispatch('change');assert.deepEqual(json(f.read()),{reason:'Update wording',changes:{statement:'Original'}});});
test('invalid owner reference cannot pass: pinned needs exact revision',()=>{const ref={owner:'owner',kind:'record',id:'item',scope:'local',binding:'pinned'};assert.throws(()=>create(schema.OwnerRef,ref).read(),/Revision/);assert.deepEqual(json(create(schema.OwnerRef,{...ref,revision:'7'}).read()),{...ref,revision:'7'});});
test('observation alternative is validated',()=>{const f=fixtures.find(x=>x.entity==='Observation').valid_create;assert.throws(()=>validateShape(schema.ObservationCreate,{...f,missing_reason:'missing'},schema));});
test('map preserves null, false, empty strings, nested mixed values; rejects unsafe key additions',()=>{const o={a:null,b:false,c:'',d:[1,{value:'x'},null],nested:{n:0}};assert.deepEqual(json(create(inferSample(o),o).read()),o);assert.equal(safeMapKey('__proto__'),false);});
test('explicit blank numeric and boolean values cannot become zero or false',()=>{const s={type:'object',properties:{n:{type:'number'},b:{type:'boolean'}},required:['n','b']};assert.throws(()=>create(s,{}).read());assert.deepEqual(json(create(s,{n:0,b:false}).read()),{n:0,b:false});});
test('scoped parent lookup mapping distinguishes analysis and fabrication plans',()=>{assert.equal(parentKind('plan_id','ExecutionRun'),'AnalysisPlan');assert.equal(parentKind('plan_id','BuildRun'),'FabricationPlan');});
test('all projected native transition forms recover payloads accepted by their original branch',()=>{
 const value=s=>{if(s.$ref)return value(schema[s.$ref.split('/').pop()]);if('const'in s)return s.const;if(s.enum)return s.enum[0];if(s.type==='object')return Object.fromEntries((s.required||[]).map(k=>[k,value(s.properties[k])]));if(s.type==='array')return [];if(s.type==='boolean')return false;if(['integer','number'].includes(s.type))return s.minimum??1;if(s.format==='uuid')return '550e8400-e29b-41d4-a716-446655440000';if(s.format==='date-time')return '2026-12-15T14:00:00Z';if(s.pattern)return 'sha256:'+'a'.repeat(64);return 'Example value';};
 let count=0;for(const [name,s] of Object.entries(schema).filter(([k])=>k.endsWith('Transition'))){const entity=name.slice(0,-10);for(const branch of s.oneOf){const p=nativePlan(schema,entity,'transition',null,{from_state:branch.properties.from_state.const,to_state:branch.properties.to_state.const});const data=value(p.schema),out=json(create(p.schema,data,{entity}).read());assert.deepEqual(out,data);validateShape(branch,out,schema);count++;}}
 assert.ok(count>100);console.log(`Transition branches round-tripped: ${count}`);
});
test('loop contract and nested evidence-linked synthesis roundtrip',async()=>{
 const {runInNewContext}=await import('node:vm');const context={render(){}};
 const script=fs.readFileSync(new URL('../../frontend/loop.js',import.meta.url),'utf8');
 runInNewContext(script+'\nthis.testSchema={loopEvidence,loopSynthesis,loopObject,cleanEvidence};',context);
 const defs=context.testSchema;const evidence=[{key:'e1',type:'note',id:'550e8400-e29b-41d4-a716-446655440000',revision:3},{key:'e2',type:'job',id:'550e8400-e29b-41d4-a716-446655440001'}];
 const synthesis={summary:'Working synthesis',findings:[{classification:'observation',statement:'Observed output',uncertainty:'Not validated',evidence_keys:['e1','e2']}],limitations:['No independent validation'],contradictions:[],konstruct:[{title:'Next step',description:'Review evidence',evidence_keys:['e1']}],stockage:[],kompendio:[],disclosure_reviewed:false};
 assert.deepEqual(json(create(json(defs.loopSynthesis),synthesis).read()),synthesis);
 const es=json(defs.loopObject({evidence:{type:'array',items:defs.loopEvidence,minItems:1,maxItems:50}}));assert.deepEqual(json(create(es,{evidence}).read()),{evidence});
 assert.deepEqual(json(defs.cleanEvidence([{...evidence[0],kind:null}])),[evidence[0]]);
});
