'use client';

import {useState} from 'react';

type Decision='pass'|'reject';

export default function ReviewActions({findingId,currentDecision,reviewStatus}:{findingId:number;currentDecision:string;reviewStatus:string}){
  const [status,setStatus]=useState(reviewStatus);
  const [decision,setDecision]=useState(currentDecision);
  const [error,setError]=useState('');
  const [busy,setBusy]=useState<Decision|''>('');
  const completed=status !== 'pending';

  async function submit(decision:Decision){
    setError('');
    setBusy(decision);
    try{
      const response=await fetch('/api/review',{
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({findingId,decision}),
      });
      const payload=await response.json().catch(()=>({}));
      if(!response.ok) throw new Error(typeof payload.error==='string'?payload.error:'Review could not be saved.');
      setDecision(decision);
      setStatus('completed');
    }catch(caught){
      setError(caught instanceof Error?caught.message:'Review could not be saved.');
    }finally{
      setBusy('');
    }
  }

  if(completed) return <div className="reviewActions"><span className="reviewComplete">REVIEWED · {decision.toUpperCase()}</span></div>;

  return <div className="reviewActions">
    <button type="button" onClick={()=>submit('pass')} disabled={busy!==''}>ACCEPT AS PASS</button>
    <button type="button" onClick={()=>submit('reject')} disabled={busy!==''}>{busy==='reject'?'SAVING…':'MARK REJECT'}</button>
    {error&&<small className="reviewError" role="alert">{error}</small>}
  </div>;
}
