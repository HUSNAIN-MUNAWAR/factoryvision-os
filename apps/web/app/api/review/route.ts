import {NextRequest,NextResponse} from 'next/server';

const API=process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function POST(request:NextRequest){
  const token=process.env.FACTORYVISION_API_TOKEN;
  if(!token) return NextResponse.json({error:'Review actions are unavailable until FACTORYVISION_API_TOKEN is configured on the web server.'},{status:503});

  const body=await request.json().catch(()=>null) as {findingId?:unknown;decision?:unknown}|null;
  const findingId=body?.findingId;
  const decision=body?.decision;
  if(!Number.isInteger(findingId)||!['pass','reject'].includes(String(decision))) return NextResponse.json({error:'findingId and an explicit pass or reject decision are required.'},{status:400});

  try{
    const response=await fetch(`${API}/findings/${findingId}/review`,{
      method:'POST',
      headers:{'Authorization':`Bearer ${token}`,'Content-Type':'application/json','X-Tenant-ID':'demo-manufacturing'},
      body:JSON.stringify({decision,reviewer:'web-reviewer'}),
      cache:'no-store',
    });
    const payload=await response.json().catch(()=>({error:'API returned no JSON response.'}));
    return NextResponse.json(payload,{status:response.status});
  }catch{
    return NextResponse.json({error:'FactoryVision API is unavailable.'},{status:502});
  }
}
