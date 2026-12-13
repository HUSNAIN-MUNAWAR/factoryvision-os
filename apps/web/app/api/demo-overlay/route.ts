import {stat,readFile} from 'node:fs/promises';
import path from 'node:path';
import {NextResponse} from 'next/server';

export const runtime='nodejs';

function artifactCandidates(){
  const configured=process.env.FACTORYVISION_OVERLAY_PATH;
  return [configured,path.resolve(process.cwd(),'..','..','artifacts','runs','demo','overlay.mp4'),path.resolve(process.cwd(),'artifacts','runs','demo','overlay.mp4')].filter((value):value is string=>Boolean(value));
}

export async function GET(){
  for(const candidate of artifactCandidates()){
    try{
      const info=await stat(candidate);
      if(!info.isFile()) continue;
      const data=await readFile(candidate);
      return new NextResponse(data,{headers:{'Content-Type':'video/mp4','Content-Length':String(data.byteLength),'Cache-Control':'private, max-age=300'}});
    }catch{
      // Try the next documented local artifact location.
    }
  }
  return NextResponse.json({error:'The stored demo overlay artifact is unavailable.'},{status:404});
}
