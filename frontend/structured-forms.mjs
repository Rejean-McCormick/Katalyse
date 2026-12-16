import {resolveSchema,schemaKind,scalarContract,validateShape,inferSample,nativePlan,parentKind,isObject,safeMapKey,copy,human,EDITABLE} from './structured-model.mjs';
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
const node=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
let counter=0;
const controlId=()=>`kat-field-${++counter}`;
const btn=(text,fn)=>{const b=node('button',text,'sf-button');b.type='button';b.addEventListener('click',fn);return b;};
function option(select,label,value){const o=node('option',label);o.value=value;select.append(o);}
function labeled(title,input){const l=node('label',title,'sf-label');input.id=controlId();l.htmlFor=input.id;l.append(input);return l;}
const textType=name=>/^(description|summary|rationale|reason|statement|question|objective|text|markdown|comment|limitations?|uncertainty|findings?|method_rationale|disposition)$/i.test(name);
function valueKind(v){if(v===null)return 'null';if(Array.isArray(v))return 'array';if(isObject(v))return 'object';return ['number','boolean','string'].includes(typeof v)?typeof v:'string';}
export function createForm(schema,initial={},options={}){
 const schemas=options.schemas||{};
 function build(raw,value,name,suggestion,trail=[]){
  const s=resolveSchema(raw,schemas),kind=schemaKind(s),title=human(name),host=node('div',undefined,'sf-node');
  if(kind==='const'){host.append(node('div',title,'sf-caption'),node('div',human(s.const),'sf-static'));return {element:host,read:()=>s.const};}
  if(kind==='any'){
   const selector=node('select'),slot=node('div');for(const k of ['string','number','boolean','array','object','null'])option(selector,human(k),k);selector.value=valueKind(value);let child;
   function choose(v){child=build({type:selector.value},v,name,undefined,trail);slot.replaceChildren(child.element);}
   choose(value);selector.addEventListener('change',()=>choose(undefined));host.append(labeled('Value type',selector),slot);return {element:host,read:()=>child.read()};
  }
  if(kind==='null'){host.append(node('p','Null','muted'));return {element:host,read:()=>null};}
  if(kind==='object'){
   const source=isObject(value)?value:{},ref=own(s.properties||{},'owner')&&own(s.properties||{},'binding');
   const group=node('fieldset',undefined,'sf-group');group.append(node('legend',title));if(ref)group.append(node('p','Use the exact owner-issued reference. A pinned binding requires its revision; Katalyse verifies authority on submission.','muted'));
   if(s.oneOf)group.append(node('p','Enter quantity and unit, or a missing reason. Do not combine both alternatives.','muted'));
   const fields=[],known=s.properties||{};const grid=node('div',undefined,'sf-grid');
   for(const [key,prop] of Object.entries(known)){
    const required=(s.required||[]).includes(key)||schemaKind(resolveSchema(prop,schemas))==='const';
    const v=own(source,key)?source[key]:ref&&key==='scope'?options.scope:undefined;
    const item=node('div',undefined,'sf-field');const child=build(prop,v===undefined?copy(suggestion?.[key]):v,key,suggestion?.[key],trail.concat(key));
    let toggle;if(!required){toggle=node('input');toggle.type='checkbox';toggle.checked=own(source,key)&&v!==undefined;const l=node('label',undefined,'sf-toggle');l.append(toggle,node('span',human(key)));item.append(l);child.element.hidden=!toggle.checked;toggle.addEventListener('change',()=>{child.element.hidden=!toggle.checked;});}
    else item.classList.add('sf-required');item.append(child.element);grid.append(item);fields.push([key,child,toggle]);
   }
   group.append(grid);
   const extra=[];
   if(s.additionalProperties!==false){
    const map=node('div',undefined,'sf-map');
    function add(key='',val){const row=node('div',undefined,'sf-entry'),keyInput=node('input');keyInput.value=key;const child=build(isObject(s.additionalProperties)?s.additionalProperties:{},val,'Value',undefined,trail.concat(key));const item={row,keyInput,child};extra.push(item);row.append(labeled('Property name',keyInput),child.element,btn('Remove property',()=>{extra.splice(extra.indexOf(item),1);row.remove();}));map.append(row);}
    for(const [k,v] of Object.entries(source))if(!own(known,k))add(k,v);
    group.append(map,btn('Add property',()=>add()));
   }
   host.append(group);return {element:host,read:()=>{const result=Object.create(null);for(const [k,c,t] of fields)if(!t||t.checked)result[k]=c.read();for(const {keyInput,child} of extra){const k=keyInput.value;if(!safeMapKey(k))throw Error('Property name must be non-empty and safe.');if(own(result,k)||own(known,k))throw Error('Duplicate property: '+k);result[k]=child.read();}return result;}};
  }
  if(kind==='array'){
   const group=node('fieldset',undefined,'sf-group');group.append(node('legend',title));const rows=node('div',undefined,'sf-list'),items=[];
   const itemName=({evidence:'Evidence',findings:'Finding',limitations:'Limitation',contradictions:'Contradiction',success_criteria:'Criterion',evidence_keys:'Evidence key',konstruct:'Proposal',stockage:'Proposal',kompendio:'Proposal'})[name]||'Item';
   function add(v){const row=node('div',undefined,'sf-entry');const child=build(s.items||{},v,itemName,undefined,trail.concat('*'));const item={row,child};items.push(item);row.append(child.element,btn('Remove item',()=>{items.splice(items.indexOf(item),1);row.remove();}));rows.append(row);}
   if(name==='enabled_studios'&&options.studios){const inputs=[];for(const key of options.studios){const c=node('input');c.type='checkbox';c.checked=Array.isArray(value)&&value.includes(key);const l=node('label',undefined,'sf-toggle');l.append(c,node('span',human(key)));group.append(l);inputs.push([key,c]);}host.append(group);return {element:host,read:()=>inputs.filter(([,c])=>c.checked).map(([k])=>k)};}
   for(const v of Array.isArray(value)?value:[])add(v);
   group.append(rows,btn('Add '+itemName.toLowerCase(),()=>{if(items.length<(s.maxItems??Infinity))add(undefined);}));host.append(group);return {element:host,read:()=>items.map(x=>x.child.read()),add};
  }
  const contract=scalarContract(s,title);let i,read;
  if(kind==='enum'||kind==='boolean'){
   i=node('select');option(i,'Choose…','');const vals=kind==='boolean'?[true,false]:s.enum;vals.forEach((v,k)=>option(i,human(v),String(k)));const index=vals.findIndex(x=>Object.is(x,value));i.value=index<0?'':String(index);read=()=>i.value===''?undefined:vals[Number(i.value)];
  }else if(kind==='number'||kind==='integer'){
   i=node('input');i.type='number';i.step=kind==='integer'?'1':'any';if(s.minimum!==undefined)i.min=s.minimum;if(s.maximum!==undefined)i.max=s.maximum;i.value=value??'';read=()=>i.value===''?undefined:Number(i.value);
  }else {
   i=node(textType(name)?'textarea':'input');if(i.tagName==='INPUT')i.type='text';i.value=value??'';if(s.maxLength)i.maxLength=s.maxLength;if(s.format==='date-time')i.placeholder='2026-12-15T14:00:00Z';if(s.format==='uuid')i.spellcheck=false;read=()=>i.value;
  }
  const labelText=contract?.label||title;
  if(s.format==='date-time'){const local=node('input');local.type='datetime-local';local.step='1';const refresh=()=>{const d=new Date(i.value);local.value=Number.isFinite(d.getTime())?new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,19):'';};refresh();local.addEventListener('input',()=>{const d=new Date(local.value);i.value=Number.isFinite(d.getTime())?d.toISOString():'';});i.addEventListener('input',refresh);const exact=node('details');exact.append(node('summary','Exact timestamp and timezone'),labeled('ISO timestamp',i));host.append(labeled(labelText+' (local time)',local),node('small','New selections are converted to UTC using the browser timezone.','muted'),exact);return {element:host,read};}
  const parent=parentKind(name,options.entity),choices=options.choices?.(name,trail);
  if((parent&&options.parentOptions)||choices){
   const select=node('select'),manual=node('details'),summary=node('summary','Enter exact ID / value');manual.append(summary,labeled(labelText,i));host.append(labeled(labelText+' — available records',select),manual);option(select,'Choose…','');
   const populate=list=>{select.replaceChildren();option(select,'Choose…','');for(const x of list)option(select,x.label,x.id);if(i.value&&!list.some(x=>x.id===i.value))option(select,'Current value (exact reference)',i.value);select.value=i.value;};
   select.addEventListener('change',()=>{i.value=select.value;});i.addEventListener('input',()=>{select.value=i.value;});
   if(choices)populate(choices);else{option(select,'Loading records…','');select.disabled=true;Promise.resolve(options.parentOptions(parent)).then(list=>{populate(list);select.disabled=false;}).catch(()=>{populate([]);manual.open=true;select.disabled=false;host.append(node('small','Records could not be loaded. Enter an exact ID.','muted'));});}
  }else host.append(labeled(labelText,i));
  if(parent&&options.parentOptions)host.append(node('small','Up to 100 accessible records; enter an exact ID for other records.','muted'));
  return {element:host,read};
 }
 const root=build(schema,initial,options.title||'Details',options.suggestions,[]);root.element.classList.add('structured-form');
 return {element:root.element,readDraft:root.read,read:()=>validateShape(schema,root.read(),schemas,options.title||'Form')};
}
export function renderValue(value){
 if(value===null||value===undefined)return node('span','Not set','muted');
 if(Array.isArray(value)){if(!value.length)return node('span','None','muted');const list=node('ol',undefined,'sf-values');for(const v of value.slice(0,100)){const li=node('li');li.append(renderValue(v));list.append(li);}if(value.length>100)list.append(node('li',`${value.length-100} more items — see Technical JSON for the full result.`,'muted'));return list;}
 if(isObject(value)){const dl=node('dl',undefined,'sf-record');for(const [k,v] of Object.entries(value)){const row=node('div',undefined,'sf-record-row'),dt=node('dt',human(k)),dd=node('dd');dd.append(renderValue(v));row.append(dt,dd);dl.append(row);}return dl;}
 return node('span',typeof value==='boolean'?(value?'Yes':'No'):String(value),'sf-value');
}
export function recordView(value){const host=node('div',undefined,'sf-result');host.append(renderValue(value));const d=node('details');d.append(node('summary','Technical JSON (read-only)'),node('pre',JSON.stringify(value,null,2)));host.append(d);return host;}
export {inferSample,nativePlan,EDITABLE,human};
if(typeof window!=='undefined')window.KatalyseForms={createForm,renderValue,recordView,inferSample,nativePlan,EDITABLE,human};
