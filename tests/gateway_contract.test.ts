import test from 'node:test';
import assert from 'node:assert/strict';
import {CLASSIC_TOKEN_PROGRAM,DEMO_MINT} from '../src/features/pocket-scan/model.ts';
import {makeRequest,validateResponse,createInspector,type InspectRequest} from '../src/features/pocket-scan/gateway_contract.ts';
const now=1760000000;
const id='0123456789abcdef0123456789abcdef';
const id2='0123456789abcdef0123456789abcdee';
const request=makeRequest(DEMO_MINT,id);
function fixture(req:InspectRequest=request) {
 return {...req,mode:'synthetic',collectedAt:now,
  rpc:{jsonrpc:'2.0',id:1,result:{context:{slot:123456},value:{owner:CLASSIC_TOKEN_PROGRAM,executable:false,data:{program:'spl-token',parsed:{type:'mint',info:{isInitialized:true,decimals:6,supply:'5000000000',mintAuthority:null,freezeAuthority:null}}}}}},
  price:{[req.mint]:{eur:0.125,last_updated_at:now-30}}};
}
test('exact valid synthetic envelope',()=>{
 const r=validateResponse(request,fixture(),'synthetic',now);
 assert.equal(r.inspection.account,'mint');assert.equal(r.inspection.priceStatus,'available');
 assert.equal(r.inspection.mintAuthority,'revoked');
 assert.equal(r.inspection.mode,'synthetic');assert.equal(r.providerProvenanceIndependentlyVerified,false);
});
test('invalid input',()=>assert.throws(()=>makeRequest('https://example.invalid',id)));
test('invalid correlation identifier',()=>assert.throws(()=>makeRequest(DEMO_MINT,'bad')));
test('response mint mismatch',()=>assert.throws(()=>validateResponse(request,{...fixture(),mint:'11111111111111111111111111111111'},'synthetic',now)));
test('response requestId mismatch',()=>assert.throws(()=>validateResponse(request,{...fixture(),requestId:id2},'synthetic',now)));
test('response network mismatch',()=>assert.throws(()=>validateResponse(request,{...fixture(),network:'devnet'},'synthetic',now)));
test('unexpected response field',()=>assert.throws(()=>validateResponse(request,{...fixture(),unexpected:true},'synthetic',now)));
test('no synthetic-as-live relabeling',()=>assert.throws(()=>validateResponse(request,fixture(),'imported_unverified',now)));
test('stale envelope rejected',()=>assert.throws(()=>validateResponse(request,{...fixture(),collectedAt:now-61},'synthetic',now)));
test('future envelope rejected',()=>assert.throws(()=>validateResponse(request,{...fixture(),collectedAt:now+6},'synthetic',now)));
test('invalid RPC id',()=>{const r=fixture();r.rpc.id=2;assert.throws(()=>validateResponse(request,r,'synthetic',now));});
test('missing quote is missing',()=>assert.equal(validateResponse(request,{...fixture(),price:null},'synthetic',now).inspection.priceStatus,'missing'));
test('quote of other mint is missing',()=>assert.equal(validateResponse(request,{...fixture(),price:{'other':{eur:1,last_updated_at:now}}},'synthetic',now).inspection.priceStatus,'missing'));
test('stale price rejected by model',()=>{const r=fixture();r.price[request.mint].last_updated_at=now-301;assert.equal(validateResponse(request,r,'synthetic',now).inspection.priceStatus,'stale');});
test('disabled gateway never calls transport',async()=>{let calls=0;const f=createInspector({enabled:false,mode:'synthetic',transport:async r=>{calls++;return fixture(r)},clock:()=>now});await assert.rejects(f(DEMO_MINT,id,true));assert.equal(calls,0);});
test('no consent never calls transport',async()=>{let calls=0;const f=createInspector({enabled:true,mode:'synthetic',transport:async r=>{calls++;return fixture(r)},clock:()=>now});await assert.rejects(f(DEMO_MINT,id,false));assert.equal(calls,0);});
test('one shot then interval limit',async()=>{let calls=0;let t=now;const f=createInspector({enabled:true,mode:'synthetic',transport:async r=>{calls++;return {...fixture(r),collectedAt:t}},clock:()=>t});assert.equal((await f(DEMO_MINT,id,true)).inspection.account,'mint');await assert.rejects(f(DEMO_MINT,id2,true));t+=10;await f(DEMO_MINT,id2,true);assert.equal(calls,2);});
test('identifier reuse rejected',async()=>{let t=now;const f=createInspector({enabled:true,mode:'synthetic',transport:async r=>({...fixture(r),collectedAt:t}),clock:()=>t});await f(DEMO_MINT,id,true);t+=10;await assert.rejects(f(DEMO_MINT,id,true));});
test('no concurrent requests',async()=>{let release:(r:unknown)=>void=()=>{};const f=createInspector({enabled:true,mode:'synthetic',transport:()=>new Promise(r=>{release=r}),clock:()=>now});const p=f(DEMO_MINT,id,true);await assert.rejects(f(DEMO_MINT,id2,true));release(fixture());await p;});
test('transport error is not retried',async()=>{let calls=0;const f=createInspector({enabled:true,mode:'synthetic',transport:async()=>{calls++;throw Error('offline')},clock:()=>now});await assert.rejects(f(DEMO_MINT,id,true));assert.equal(calls,1);});
