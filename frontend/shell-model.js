'use strict';
// Presentation metadata only; the catalog, workspace and server guards own access and transitions.
const studios={
 research:['Research Studio','Define studies, hypotheses, protocols and claims.','Plan research'],
 engineering:['Engineering Studio','Specify requirements, designs and verification cases.','Design & verify'],
 laboratory:['Laboratory Studio','Record experiments, observations, samples and deviations.','Run experiments'],
 fabrication:['Fabrication Studio','Plan builds, inspect results and manage substitutions.','Plan & build'],
 data:['Data Studio','Plan analyses, compute results and compare runs.','Analyze data'],
 validation:['Validation Studio','Review findings, manage replication and reproducibility.','Review evidence'],
 explorer:['Knowledge Explorer','Find sources, check quotations and assemble context.','Explore knowledge'],
 exchange:['Resource Exchange','Manage offers, access requests and capability evidence.','Coordinate resources'],
 core:['Artifacts & workspace','Inspect workspace settings and prepare capture intents.','Manage records']
};
const projectionViews={research:['Evidence matrix','evidence-matrix'],engineering:['Engineering trace','engineering-trace'],exchange:['Capability observatory','capability-observatory']};
const corePages={overview:['Overview','Workspace overview'],loop:['Knowledge loop','Knowledge loop'],timeline:['Activity','Project activity'],runs:['Local runs','Local execution history'],assemblies:['Assemblies','Technology & corpus assemblies']};
const studioPanes=key=>key==='core'?[['records','Records']]:[['records','Records'],['tools','Tools & runs'],['notes','Working notes'],...(key==='explorer'?[['corpus','Local corpus']]:[]),...(projectionViews[key]?[['projection',projectionViews[key][0]]]:[])];
const label=s=>String(s??'').replace(/([a-z0-9])([A-Z])/g,'$1 $2').replaceAll('_',' ').replaceAll('-',' ').replace(/^./,x=>x.toUpperCase());
const shortText=(value,max=160)=>{const s=String(value??'');return s.length>max?s.slice(0,max-1)+'…':s;};
const workspaceName=w=>w?.preferences?.display_name||w?.project_ref?.id||'Workspace';
function studioEnabled(w,key){return key==='core'?!!w:!!w?.enabled_studios?.includes(key)}
function allowedView(w,key){return key==='overview'||key==='assemblies'||((key==='loop'||key==='timeline'||key==='runs')&&!!w)||studioEnabled(w,key)}
function normalizeView(w,state,entities){if(!allowedView(w,state.studio))return {studio:'overview',pane:'records',selected:''};const panes=studioPanes(state.studio);let pane=panes.some(([k])=>k===state.pane)?state.pane:'records';const kinds=entities.filter(x=>x.studio===state.studio);return {studio:state.studio,pane,selected:kinds.some(x=>x.entity===state.selected)?state.selected:kinds[0]?.entity||''}}
function nativeRecordTitle(ent,r){if(ent.entity==='Workspace')return workspaceName(r);const keys=['title','name','question','statement','objective','property','description','summary','intention','requirement','finding'];for(const key of keys){if(typeof r[key]==='string'&&r[key].trim())return r[key];}for(const f of ent.fields||[]){if(f.type==='text'&&!f.server_managed&&typeof r[f.name]==='string'&&r[f.name].trim())return r[f.name];}return label(ent.entity)+' '+String(r.id||'').slice(0,8)}
function summarizeOverview(cycles,jobs){return {working:cycles===null?null:cycles.filter(x=>['working','changes_requested'].includes(x.state)).length,review:cycles===null?null:cycles.filter(x=>x.state==='prepared').length,running:jobs===null?null:jobs.filter(x=>['queued','running'].includes(x.state)).length}}
function filterNativeRows(rows,query,state){const q=String(query||'').trim().toLowerCase();return rows.filter(r=>(!state||r.status===state)&&(!q||JSON.stringify(r).toLowerCase().includes(q)))}
function statusTone(s){return ['failed','rejected','denied','withdrawn','cancelled'].includes(s)?'danger':['prepared','submitted','queued','running','requested','changes_requested','uncertain','paused','pending'].includes(s)?'warning':['completed','succeeded','reviewed','approved','committed','active','verified'].includes(s)?'success':'neutral'}
