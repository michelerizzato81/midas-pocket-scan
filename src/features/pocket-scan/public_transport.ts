import { inspectEvidence, requestPlan } from './model.ts';
import { makeRequest, type InspectRequest, type Transport } from './gateway_contract.ts';

export const PUBLIC_TEST_MINT = 'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v';
export const PUBLIC_PRICE_URL = 'https://api.coingecko.com/api/v3/simple/token_price/solana?contract_addresses='+PUBLIC_TEST_MINT+'&vs_currencies=eur&include_last_updated_at=true';
type Fetcher = (url:string, init:RequestInit)=>Promise<Response>;
type Obj = Record<string,unknown>;
const obj = (x:unknown):Obj|null => typeof x==='object' && x!==null && !Array.isArray(x) ? x as Obj : null;

export function createPublicDiagnostic(fetcher:Fetcher, clock:()=>number):Transport {
  async function get(url:string, options:RequestInit):Promise<unknown> {
    const controller=new AbortController();
    const timer=setTimeout(()=>controller.abort(),12000);
    try {
      const response=await fetcher(url,{...options,signal:controller.signal,redirect:'error',headers:{Accept:'application/json',...(options.method==='POST'?{'Content-Type':'application/json'}:{})}});
      // Fetch may serialize the fixed, bare RPC origin with its canonical trailing slash.
      // Permit only that exact spelling; no other origin, path, query or redirect is accepted.
      const sameUrl=!response.url || response.url===url ||
        (url==='https://api.mainnet-beta.solana.com' && response.url===url+'/');
      if(!response.ok || response.redirected || !sameUrl) throw new Error('Public provider response unavailable');
      const declared=response.headers.get('content-length');
      if(declared!==null && (!/^\d+$/.test(declared)||Number(declared)>1000000)) throw new Error('Invalid response size');
      const raw=await response.text();
      if(raw.length>1000000) throw new Error('Response exceeds diagnostic limit');
      return JSON.parse(raw) as unknown;
    } finally { clearTimeout(timer); }
  }
  return async (request:InspectRequest)=>{
    const checked=makeRequest(request.mint,request.requestId);
    if(request.version!==1 || request.network!==checked.network || checked.mint!==PUBLIC_TEST_MINT)
      throw new Error('Only the fixed public USDC diagnostic is permitted');
    const plan=requestPlan(checked.mint);
    const rpc=await get(plan.rpc.url,{method:'POST',body:JSON.stringify(plan.rpc.body)});
    const envelope=obj(rpc);
    if(!envelope || envelope.jsonrpc!=='2.0' || envelope.id!==1 || envelope.error!==undefined) throw new Error('Invalid RPC response');
    const state=inspectEvidence(checked.mint,rpc,null,'imported_unverified',clock());
    let price:unknown=null;
    // Do not request a market quote for an account that failed mint validation.
    if(state.account==='mint'){
      try {
        const raw=await get(PUBLIC_PRICE_URL,{method:'GET'});
        price=obj(raw);
      } catch { price=null; }
    }
    return {...checked,mode:'imported_unverified',collectedAt:clock(),rpc,price};
  };
}
