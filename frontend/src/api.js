let csrf=''
export async function api(path,method='GET',body){
  const res=await fetch('/api'+path,{method,credentials:'same-origin',headers:{'Content-Type':'application/json','X-CSRF-Token':csrf},body:body===undefined?undefined:JSON.stringify(body),signal:AbortSignal.timeout(30000)})
  let data
  try{data=await res.json()}catch{throw new Error('Server returned an unexpected response.')}
  if(!res.ok)throw new Error(data.error||'Request failed.')
  if(data.csrf)csrf=data.csrf
  return data
}
