const API_BASE=import.meta.env.VITE_API_URL||'http://localhost:8000/api';
export const normalizeReport=r=>({...r,name:r.name||r.item_name,type:r.type||r.report_type,color:r.color||r.colour,date:r.date||r.report_date});
async function request(path,options={}){const res=await fetch(API_BASE+path,{credentials:'include',headers:{'Content-Type':'application/json',...(options.headers||{})},...options});if(!res.ok){let message='Request failed';try{message=(await res.json()).detail||message}catch{};throw new Error(message)}return res.status===204?null:res.json()}
export const api={
 me:()=>request('/auth/me'),
 register:(data)=>request('/auth/register',{method:'POST',body:JSON.stringify(data)}),
 login:(data)=>request('/auth/login',{method:'POST',body:JSON.stringify(data)}),
 logout:()=>request('/auth/logout',{method:'POST'}),
 reports:(params='')=>request('/reports'+params).then(rows=>rows.map(normalizeReport)),
 report:(data)=>request('/reports',{method:'POST',body:JSON.stringify(data)}).then(x=>({...x,report:normalizeReport(x.report),matches:x.matches.map(m=>({...m,report:normalizeReport(m.report)}))})),
 matches:(id)=>request(`/reports/${id}/matches`),
 claims:()=>request('/claims/my'),
 claim:(data)=>request('/claims',{method:'POST',body:JSON.stringify(data)}),
 adminClaims:()=>request('/admin/claims'),
 updateClaim:(id,status)=>request(`/admin/claims/${id}/status?status_value=${encodeURIComponent(status)}`,{method:'PUT'})
};
