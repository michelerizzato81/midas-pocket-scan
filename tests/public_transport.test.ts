import test from 'node:test';
import assert from 'node:assert/strict';
import {CLASSIC_TOKEN_PROGRAM,DEMO_MINT} from '../src/features/pocket-scan/model.ts';
import {createInspector,makeRequest} from '../src/features/pocket-scan/gateway_contract.ts';
import {PUBLIC_TEST_MINT,PUBLIC_PRICE_URL,createPublicDiagnostic} from '../src/features/pocket-scan/public_transport.ts';
const now=1760000000;
const id='0123456789abcdef0123456789abcdef';
const rpc={jsonrpc:'2.0',id:1,result:{context:{slot:123456},value:{owner:CLASSIC_TOKEN_PROGRAM,executable:false,data:{program:'spl-token',parsed:{type:'mint',info:{isInitialized:true,decimals:6,supply:'5000000000',mintAuthority:null,freezeAuthority:null}}}}}};
const price={[PUBLIC_TEST_MINT]:{eur:0.91,last_updated_at:now-30}};
const response=(data:unknown,status=200)=>new Response(JSON.stringify(data),{status,headers:{'Content-Type':'application/json'}});
function harness(replies:Response[]){
 const calls:{url:string,init:RequestInit}[]=[];
 const transport=createPublicDiagnostic(async(url,init)=>{calls.push({url,init});const r=replies.shift();if(!r)throw Error('Unexpected request');return r},()=>now);
 const run=createInspector({enabled:true,mode:'imported_unverified',transport,clock:()=>now});
 return {calls,transport,run};
}
test('real transport request shape, mocked provider replies',async()=>{
 const h=harness([response(rpc),response(price)]);
 const out=await h.run(PUBLIC_TEST_MINT,id,true);
 assert.equal(out.inspection.account,'mint');assert.equal(out.inspection.priceStatus,'available');
 assert.equal(out.inspection.mode,'imported_unverified');
 assert.equal(h.calls.length,2);
 assert.equal(h.calls[0].url,'https://api.mainnet-beta.solana.com');
 const sent=JSON.parse(String(h.calls[0].init.body));
 assert.equal(sent.method,'getAccountInfo');assert.equal(sent.params[0],PUBLIC_TEST_MINT);assert.equal(sent.params[1].commitment,'finalized');
 assert.equal(h.calls[1].url,PUBLIC_PRICE_URL);assert.equal(h.calls[1].init.method,'GET');
 assert.equal(h.calls[1].init.body,undefined);
 assert.ok(h.calls.every(x=>!JSON.stringify(x.init.headers).toLowerCase().includes('api-key')));
});
test('other mint cannot leave the device',async()=>{const h=harness([]);await assert.rejects(h.transport(makeRequest(DEMO_MINT,id)));assert.equal(h.calls.length,0);});
test('devnet rejected before request',async()=>{const h=harness([]);await assert.rejects(h.transport({...makeRequest(PUBLIC_TEST_MINT,id),network:'devnet' as 'solana-mainnet'}));assert.equal(h.calls.length,0);});
test('bad RPC id rejected without quote',async()=>{const h=harness([response({...rpc,id:2})]);await assert.rejects(h.run(PUBLIC_TEST_MINT,id,true));assert.equal(h.calls.length,1);});
test('missing account prevents quote request',async()=>{const h=harness([response({...rpc,result:{context:{slot:1},value:null}})]);const r=await h.run(PUBLIC_TEST_MINT,id,true);assert.equal(r.inspection.account,'unavailable');assert.equal(h.calls.length,1);});
test('provider quote failure is missing, never fabricated',async()=>{const h=harness([response(rpc),response({},429)]);assert.equal((await h.run(PUBLIC_TEST_MINT,id,true)).inspection.priceStatus,'missing');assert.equal(h.calls.length,2);});
test('wrong mint quote cannot be attributed',async()=>{const h=harness([response(rpc),response({[DEMO_MINT]:{eur:1,last_updated_at:now}})]);assert.equal((await h.run(PUBLIC_TEST_MINT,id,true)).inspection.priceStatus,'missing');});
test('stale quote rejected',async()=>{const h=harness([response(rpc),response({[PUBLIC_TEST_MINT]:{eur:1,last_updated_at:now-301}})]);assert.equal((await h.run(PUBLIC_TEST_MINT,id,true)).inspection.priceStatus,'stale');});
test('redirected RPC rejected',async()=>{const r=response(rpc);Object.defineProperty(r,'redirected',{value:true});const h=harness([r]);await assert.rejects(h.run(PUBLIC_TEST_MINT,id,true));assert.equal(h.calls.length,1);});
test('declared oversize rejected',async()=>{const h=harness([new Response('{}',{headers:{'content-length':'1000001'}})]);await assert.rejects(h.run(PUBLIC_TEST_MINT,id,true));assert.equal(h.calls.length,1);});
test('no explicit consent means no requests',async()=>{const h=harness([]);await assert.rejects(h.run(PUBLIC_TEST_MINT,id,false));assert.equal(h.calls.length,0);});

test('canonical RPC trailing slash accepted',async()=>{
 const r=response(rpc);
 Object.defineProperty(r,'url',{value:'https://api.mainnet-beta.solana.com/'});
 const h=harness([r,response(price)]);
 assert.equal((await h.run(PUBLIC_TEST_MINT,id,true)).inspection.priceStatus,'available');
 assert.equal(h.calls.length,2);
});
test('alternate RPC path rejected',async()=>{
 const r=response(rpc);
 Object.defineProperty(r,'url',{value:'https://api.mainnet-beta.solana.com/other'});
 const h=harness([r]);
 await assert.rejects(h.run(PUBLIC_TEST_MINT,id,true));
 assert.equal(h.calls.length,1);
});
test('different RPC origin rejected',async()=>{
 const r=response(rpc);
 Object.defineProperty(r,'url',{value:'https://example.invalid/'});
 const h=harness([r]);
 await assert.rejects(h.run(PUBLIC_TEST_MINT,id,true));
 assert.equal(h.calls.length,1);
});
test('canonical spelling does not permit redirects',async()=>{
 const r=response(rpc);
 Object.defineProperty(r,'url',{value:'https://api.mainnet-beta.solana.com/'});
 Object.defineProperty(r,'redirected',{value:true});
 const h=harness([r]);
 await assert.rejects(h.run(PUBLIC_TEST_MINT,id,true));
 assert.equal(h.calls.length,1);
});
test('changed market endpoint yields missing quote',async()=>{
 const r=response(price);
 Object.defineProperty(r,'url',{value:'https://api.coingecko.com/api/v3/other'});
 const h=harness([response(rpc),r]);
 assert.equal((await h.run(PUBLIC_TEST_MINT,id,true)).inspection.priceStatus,'missing');
});
