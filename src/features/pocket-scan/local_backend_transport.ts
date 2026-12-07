import {type Transport} from './gateway_contract.ts';
export const LOCAL_BACKEND_URL='http://127.0.0.1:8769/v1/inspect';
type Fetcher=(url:string,init:RequestInit)=>Promise<Response>;
export function createLocalBackendTransport(fetcher:Fetcher):Transport {
  return async request=>{
    const ctrl=new AbortController();
    const timer=setTimeout(()=>ctrl.abort(),28000);
    try {
      const r=await fetcher(LOCAL_BACKEND_URL,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(request),signal:ctrl.signal,redirect:'error'});
      if(!r.ok||r.redirected||(r.url&&r.url!==LOCAL_BACKEND_URL))throw Error('Local backend unavailable');
      const declared=r.headers.get('content-length');
      if(declared!==null&&(!/^\d+$/.test(declared)||Number(declared)>1000000))throw Error('Invalid response size');
      const raw=await r.text();
      if(raw.length>1000000)throw Error('Oversized response');
      return JSON.parse(raw) as unknown;
    }finally{clearTimeout(timer)}
  };
}
