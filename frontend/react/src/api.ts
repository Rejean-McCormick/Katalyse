export type Json=unknown;
export interface Page<T>{items:T[];next_cursor?:string|null}
export interface Workspace {id:string;project_ref:{id:string};context_ref:{id:string};scope:string;status:string;enabled_studios:string[]}
export interface Tool {id:string;studio:string;sample:Json}
export interface Job {id:string;tool:string;state:string;created_at:string;attempt:number;input:Json;output:Json;failure:Json}
export interface Entity {entity:string;studio:string;collection:string;initial_state:string;transitions:{from:string;to:string}[];fields:{name:string;type:string;optional:boolean;server_managed:boolean}[]}
export interface RecordData {id:string;revision:number;status:string;workspace_id:string;[key:string]:unknown}
export interface Note {id:string;studio:string;revision:number;body:{title:string;markdown:string;tags:string[];export_allowed:boolean}}
export interface Doc {id:string;title:string;source:string;license:string;digest:string;text?:string;excerpt?:string;export_allowed:boolean}
export class Client {
 constructor(private token:string){}
 async request<T>(path:string,method='GET',data?:unknown,revision?:number):Promise<T>{const h:Record<string,string>={Authorization:`Bearer ${this.token}`};if(method!=='GET'){h['Content-Type']='application/json';h['Idempotency-Key']=crypto.randomUUID();if(revision!==undefined)h['If-Match']=`"${revision}"`}const r=await fetch(path,{method,headers:h,body:data===undefined?undefined:JSON.stringify(data)});const v=await r.json();if(!r.ok)throw new Error(v.message_key||JSON.stringify(v.detail)||`HTTP ${r.status}`);return v as T}
 async download(path:string,data:unknown){const r=await fetch(path,{method:'POST',headers:{Authorization:`Bearer ${this.token}`,'Content-Type':'application/json'},body:JSON.stringify(data)});if(!r.ok)throw Error('Export denied');const u=URL.createObjectURL(await r.blob());const a=document.createElement('a');a.href=u;a.download='katalyse-working-pack.zip';a.click();URL.revokeObjectURL(u)}
}
export const wb=(id:string)=>`/api/workbench/v1/workspaces/${id}`;
