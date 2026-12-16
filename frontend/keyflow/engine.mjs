/** KeyFlow local draft compiler. No code execution, network, storage or publication. */
const object = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const own = (o,k) => Object.prototype.hasOwnProperty.call(o,k);
const fieldId = /^[a-z][a-z0-9_]{0,127}$/;
const identifier = /^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}$/;
const locale = /^[a-zA-Z]{2,8}(?:-[a-zA-Z0-9]{1,8})*$/;
const text = x => typeof x === 'string' && x.trim().length > 0;
const types = new Set(['text','textarea','email','phone','date','datetime','number','integer','boolean','select','multi_select','radio','checkbox','checkbox_group','consent','display','hidden']);
const choices = new Set(['select','radio','multi_select','checkbox_group']);
const many = new Set(['multi_select','checkbox_group']);
const booleans = new Set(['boolean','checkbox','consent']);
const numeric = new Set(['number','integer']);
const present = v => v !== undefined && v !== null && v !== '' && !(Array.isArray(v)&&v.length===0);
const error = (issues,path,message) => issues.push({path,message});
const safeKey = k => typeof k==='string' && identifier.test(k) && !['constructor','prototype','__proto__'].includes(k);
const asList = x => Array.isArray(x) ? x : [];
const supportedRootKeys=new Set(['blueprint_version','blueprint_type','metadata','form','languages','blocks','fields','translations','workflow','publishing','ai']);
const supportedFieldKeys = new Set(['id','field_id','type','required','required_by_default','label_key','help_key','placeholder_key','options','min_value','max_value','min_length','max_length','default_value','sensitivity','description','owner','status','version']);
export const fieldTypes = [...types];
export function compile(blueprint, registry={blocks:[],fields:[],translations:[]}) {
  const errors=[], warnings=[];
  if (!object(blueprint)) return {ok:false,errors:[{path:'$',message:'Expected a JSON object.'}],warnings};
  if(Object.keys(blueprint).some(k=>!supportedRootKeys.has(k)))error(errors,'$','Unsupported root setting.');
  if(own(blueprint,'fields')&&(!Array.isArray(blueprint.fields)||blueprint.fields.length))error(errors,'fields','Top-level field declarations are not supported; declare fields in blocks.');
  if(blueprint.blueprint_version !== '1.0') error(errors,'blueprint_version','Only version 1.0 is supported.');
  if(blueprint.blueprint_type && blueprint.blueprint_type!=='form') error(errors,'blueprint_type','Only form blueprints are supported.');
  const form = blueprint.form;
  if(!object(form)||!safeKey(form.id||'')||!text(form.domain)||!text(form.title_key)) error(errors,'form','Form id, domain and title_key are required.');
  if(form?.status!=='draft') error(errors,'form.status','This runtime previews drafts only.');
  const langs=blueprint.languages;
  if(!object(langs)||!locale.test(langs.source||'')||!Array.isArray(langs.targets)||langs.targets.some(x=>typeof x!=='string'||!locale.test(x))) error(errors,'languages','Provide a valid source and target locale list.');
  const workflow=blueprint.workflow;
  if(workflow && (!object(workflow)||!Array.isArray(workflow.statuses)||!workflow.statuses.includes(workflow.initial_status)||new Set(workflow.statuses).size!==workflow.statuses.length)) error(errors,'workflow','Invalid workflow status declaration.');
  if(blueprint.publishing && (!object(blueprint.publishing)||!Array.isArray(blueprint.publishing.targets))) error(errors,'publishing','Targets must be an array.');
  if(Array.isArray(blueprint.publishing?.targets)&&blueprint.publishing.targets.some(x=>x!=='web_form')) error(warnings,'publishing.targets','Only local Web preview is implemented; no publishing is performed.');
  if(blueprint.ai?.content_status || blueprint.metadata?.generated_by) error(warnings,'ai','Generated material is a draft and requires human review.');
  if(!Array.isArray(blueprint.blocks)||!blueprint.blocks.length||blueprint.blocks.length>100) return {ok:false,errors:[...errors,{path:'blocks',message:'Provide 1–100 blocks.'}],warnings};
  const defs = new Map(asList(registry.fields).filter(f=>object(f)&&fieldId.test(f.field_id||'')).map(f=>[f.field_id,f]));
  const lib = new Map(asList(registry.blocks).filter(b=>object(b)&&safeKey(b.block_id||'')).map(b=>[b.block_id,b]));
  const seen = new Set(), blockIds = new Set(), blocks=[];
  const translations=new Map();
  for(const t of [...asList(registry.translations),...asList(blueprint.translations)]) {
    if(!object(t)||!text(t.key)) {error(errors,'translations','Each translation needs a key.');continue}
    if(translations.has(t.key)){error(errors,'translations','Duplicate translation key: '+t.key);continue}
    translations.set(t.key,t);
  }
  for(const [i,raw] of asList(blueprint.blocks).entries()) {
    const path='blocks['+i+']';
    if(!object(raw)){error(errors,path,'Expected block object.');continue}
    const id=raw.id||raw.block_id;
    if(!safeKey(id||'')||blockIds.has(id)){error(errors,path,'Invalid or duplicate block ID.');continue}
    blockIds.add(id);
    const existing=lib.get(id);
    if(raw.reuse_existing&&!existing){error(errors,path,'Unknown reusable block: '+id);continue}
    if(raw.condition || raw.overrides || raw.block_version || raw.requires_validation) error(errors,path,'Conditional, overridden, pinned or reviewed blocks are not executable in this preview.');
    const block=raw.reuse_existing?existing:raw;
    if(block.condition||block.requires_validation)error(errors,path,'Conditional or reviewed blocks are not executable in this preview.');
    if(raw.reuse_existing && raw.fields) error(errors,path,'Cannot redefine reusable block fields.');
    if(block.sensitivity && block.sensitivity!=='normal') error(errors,path,'Sensitive block preview is not enabled.');
    if(!text(block.title_key)||!Array.isArray(block.fields)||!block.fields.length) {error(errors,path,'Block title_key and fields are required.');continue}
    const fields=[];
    for(const [j,f] of block.fields.entries()) {
      const fp=path+'.fields['+j+']';
      if(!object(f)){error(errors,fp,'Expected field object.');continue}
      let field={...f};
      if(f.field_id&&!f.type){const d=defs.get(f.field_id);if(!d){error(errors,fp,'Unknown field ID.');continue}
        if(Object.keys(f).some(k=>!['field_id','required','order'].includes(k)))error(errors,fp,'Unsupported field override.');
        field={...d,required:f.required??d.required_by_default};}
      const fid=field.id||field.field_id;
      if(typeof fid!=='string'||!fieldId.test(fid)||!safeKey(fid)||seen.has(fid)){error(errors,fp,'Invalid or duplicate field ID.');continue}
      seen.add(fid);
      if(!types.has(field.type)){error(errors,fp,'Unsupported field type: '+String(field.type));continue}
      if(Object.keys(field).some(k=>!supportedFieldKeys.has(k)))error(errors,fp,'Unsupported field setting; no validation rule is silently dropped.');
      if(field.sensitivity && field.sensitivity!=='normal')error(errors,fp,'Sensitive field preview is not enabled.');
      if(!text(field.label_key))error(errors,fp,'label_key is required.');
      if(field.required_by_default!==undefined&&typeof field.required_by_default!=='boolean')error(errors,fp,'required_by_default must be boolean.');
      if(field.required!==undefined && typeof field.required!=='boolean')error(errors,fp,'required must be boolean.');
      if(field.type==='hidden'&&!own(field,'default_value'))error(errors,fp,'Hidden field requires a literal default.');
      if(field.type==='hidden'&&typeof field.default_value!=='string')error(errors,fp,'Hidden default must be text.');
      if(field.type==='display'&&field.required)error(errors,fp,'Display-only field cannot be required.');
      
      const options=choices.has(field.type)?asList(field.options):[];
      if(choices.has(field.type)&&(!options.length||options.some(o=>!object(o)||!safeKey(o.key||''))||new Set(options.map(o=>o?.key)).size!==options.length))error(errors,fp,'Choices need unique stable option keys.');
      for(const k of ['min_value','max_value','min_length','max_length']) if(own(field,k)&&(!Number.isFinite(field[k])||(k.endsWith('length')&&(!Number.isInteger(field[k])||field[k]<0))))error(errors,fp+'.'+k,'Invalid bound.');
      if(field.min_value>field.max_value||field.min_length>field.max_length)error(errors,fp,'Minimum exceeds maximum.');
      fields.push({...field,id:fid,required:field.required??field.required_by_default??false,options});
    }
    blocks.push({id,title_key:block.title_key,fields});
  }
  if(seen.size>500)error(errors,'blocks','Maximum 500 fields.');
  const model={form, languages:langs, blocks, translations,workflow};
  return {ok:errors.length===0,errors,warnings,model:errors.length?undefined:model};
}
export function translate(model,key,language) {
  if(!key)return {text:'',status:'missing',language:null};
  const row=model.translations.get(key);
  // Fallback follows ecosystem reference: English is marked, never stored as a translation.
  if(text(row?.[language])) return {text:row[language],language,status:row.status?.[language]||'unverified'};
  if(language!=='en'&&text(row?.en)) return {text:row.en,language:'en',status:'fallback'};
  return {text:key,language:null,status:'missing'};
}
export function validate(model, answers) {
  const errors=[], data=Object.create(null), known=new Set();
  if(!object(answers))return {ok:false,errors:[{path:'$',message:'Expected answers object.'}]};
  for(const f of model.blocks.flatMap(b=>b.fields)){
    const k=f.id; known.add(k);
    if(f.type==='display'){if(own(answers,k))error(errors,k,'Display field is not a response.');continue}
    const v=own(answers,k)?answers[k]:f.type==='hidden'?f.default_value:undefined;
    if(f.type==='hidden'&&v!==f.default_value){error(errors,k,'Hidden value mismatch.');continue}
    if(!present(v)){if(f.required)error(errors,k,'Required.');continue}
    let valid=true;
    if(numeric.has(f.type))valid=typeof v==='number'&&Number.isFinite(v)&&(f.type!=='integer'||Number.isInteger(v))&&!(v<f.min_value||v>f.max_value);
    else if(booleans.has(f.type))valid=typeof v==='boolean'&&(!(f.type==='consent'&&f.required)||v===true);
    else if(choices.has(f.type)){
      const allowed=new Set(f.options.map(o=>o.key));valid=many.has(f.type)?Array.isArray(v)&&new Set(v).size===v.length&&v.every(x=>allowed.has(x)):allowed.has(v);
    } else {
      valid=typeof v==='string'&&v.trim()!==''&&!(v.length<f.min_length||v.length>f.max_length);
      if(valid&&f.type==='email')valid=/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v);
      if(valid&&f.type==='date')valid=/^\d{4}-\d{2}-\d{2}$/.test(v)&&!Number.isNaN(Date.parse(v))&&new Date(v).toISOString().slice(0,10)===v;
      if(valid&&f.type==='datetime')valid=/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?$/.test(v)&&!Number.isNaN(Date.parse(v));
    }
    if(!valid)error(errors,k,'Invalid value or constraint.');else data[k]=v;
  }
  for(const k of Object.keys(answers))if(!known.has(k))error(errors,k,'Unknown field.');
  return errors.length?{ok:false,errors}:{ok:true,errors:[],values:data};
}
