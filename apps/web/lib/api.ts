const API=process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
export async function getJson<T>(path:string):Promise<T>{
  try{
    const headers:Record<string,string>={'X-Tenant-ID':'demo-manufacturing'};
    const token=process.env.FACTORYVISION_API_TOKEN;
    if(token) headers.Authorization=`Bearer ${token}`;
    const r=await fetch(`${API}${path}`,{headers,cache:'no-store'});
    if(!r.ok) throw new Error(`${r.status}`);
    return await r.json() as T
  }
  catch{return [] as T}
}
