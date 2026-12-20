const BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080/api';
export const API_ORIGIN=BASE.replace(/\/api\/?$/,'');
export type User = {id:number;name:string;email:string;role:'CITIZEN'|'AUTHORITY'|'TEAM'};
export type Report = {id:number;description:string;latitude:number;longitude:number;status:string;severity:string;priorityScore:number;priorityLevel:string;imagePath:string|null;createdAt:string;reporter?:{id:number;name:string}};
export function token(){return localStorage.getItem('eq_token');}
async function request<T>(path:string, init:RequestInit={}):Promise<T>{
 const headers = new Headers(init.headers);
 const t=token(); if(t) headers.set('Authorization',`Bearer ${t}`);
 if(init.body && !(init.body instanceof FormData)) headers.set('Content-Type','application/json');
 const res=await fetch(`${BASE}${path}`,{...init,headers});
 if(!res.ok){let msg=`Request failed (${res.status})`;try{const d=await res.json();msg=d.message||d.error||msg}catch{} throw new Error(msg);}
 if(res.status===204) return undefined as T;
 return res.json();
}
export const api={
 login:(email:string,password:string)=>request<{token:string;user:User}>('/auth/login',{method:'POST',body:JSON.stringify({email,password})}),
 register:(name:string,email:string,password:string)=>request<{token:string;user:User}>('/auth/register',{method:'POST',body:JSON.stringify({name,email,password})}),
 me:()=>request<User>('/auth/me'),
 reports:()=>request<Report[]>('/reports'),
 myReports:()=>request<Report[]>('/reports/my-reports'),
 createReport:(description:string,latitude:number,longitude:number,image:File)=>{const f=new FormData();f.append('description',description);f.append('latitude',String(latitude));f.append('longitude',String(longitude));f.append('image',image);return request<Report>('/reports',{method:'POST',body:f});},
 dashboard:()=>request<{totalReports:number;openReports:number;criticalReports:number;resolvedReports:number}>('/authority/dashboard'),
 assignTask:(reportId:number,teamEmail:string)=>request('/authority/tasks',{method:'POST',body:JSON.stringify({reportId,teamEmail})}),
 updateTask:(id:number,status:string)=>request(`/tasks/${id}/status`,{method:'PATCH',body:JSON.stringify({status})})
};