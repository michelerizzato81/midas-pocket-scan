import test from 'node:test';
import assert from 'node:assert/strict';
import {createLocalBackendTransport,LOCAL_BACKEND_URL} from '../src/features/pocket-scan/local_backend_transport.ts';
import {makeRequest,createInspector} from '../src/features/pocket-scan/gateway_contract.ts';
import {CLASSIC_TOKEN_PROGRAM,DEMO_MINT} from '../src/features/pocket-scan/model.ts';
const now=1760000000;
const id='0123456789abcdef0123456789abcdef';
const request=makeRequest(DEMO_MINT,id);
function fixture(){return {...request,mode:'imported_unverified',collectedAt:now,rpc:{jsonrpc:'2.0',id:1,result:{context:{slot:123456},value:{owner:CLASSIC_TOKEN_PROGRAM,executable:false,data:{program:'spl-token',parsed:{type:'mint',info:{isInitialized:true,decimals:6,supply:'5000000000',mintAuthority:null,freezeAuthority:null}}}}}},price:{[DEMO_MINT]:{eur:0.91,last_updated_at:now-30}}};}
function response(data:unknown){return new Response(JSON.stringify(data),{status:200});}
test('only exact loopback origin, selected mint and no credentials',async()=>{
 const calls:RequestInit[]=[];
 const t=createLocalBackendTransport(async(url,init)=>{assert.equal(url,LOCAL_BACKEND_URL);calls.push(init);return response(fixture())});
 const i=createInspector({enabled:true,mode:'imported_unverified',transport:t,clock:()=>now});
 const r=await i(DEMO_MINT,id,true);
 assert.equal(r.inspection.account,'mint');assert.equal(r.inspection.priceStatus,'available');
 assert.deepEqual(JSON.parse(String(calls[0].body)),request);assert.equal(calls[0].method,'POST');assert.equal(calls.length,1);
 assert.ok(!JSON.stringify(calls[0].headers).toLowerCase().includes('key'));
});
test('failed backend not retried',async()=>{let calls=0;const t=createLocalBackendTransport(async()=>{calls++;return new Response('',{status:503})});await assert.rejects(t(request));assert.equal(calls,1);});
test('redirect refused',async()=>{const r=response(fixture());Object.defineProperty(r,'redirected',{value:true});await assert.rejects(createLocalBackendTransport(async()=>r)(request));});
test('wrong response URL refused',async()=>{const r=response(fixture());Object.defineProperty(r,'url',{value:'https://example.invalid/'});await assert.rejects(createLocalBackendTransport(async()=>r)(request));});
test('declared size limit',async()=>{await assert.rejects(createLocalBackendTransport(async()=>new Response('{}',{headers:{'content-length':'1000001'}}))(request));});
test('no consent no connection',async()=>{let calls=0;const t=createLocalBackendTransport(async()=>{calls++;return response(fixture())});await assert.rejects(createInspector({enabled:true,mode:'imported_unverified',transport:t,clock:()=>now})(DEMO_MINT,id,false));assert.equal(calls,0);});
