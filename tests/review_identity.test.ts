import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {REVIEW_PACKAGE,REVIEW_IDENTITY_URI,REVIEW_SIGNER_SHA256,REVIEW_IDENTITY} from '../src/features/pocket-scan/review_identity.ts';
const read=(path:string)=>JSON.parse(readFileSync(new URL('../'+path,import.meta.url),'utf8'));
test('identity review uses a separate package',()=>{
 assert.equal(REVIEW_PACKAGE,'it.midas.pocketscan.identityreview');
 const config=read('app.json').expo;
 assert.equal(config.android.package,REVIEW_PACKAGE);
 assert.equal(config.version,'0.1.3');
 assert.equal(config.android.versionCode,3);
});
test('domain, URI and app-link path are exact',()=>{
 const u=new URL(REVIEW_IDENTITY_URI);
 assert.equal(u.protocol,'https:');assert.equal(u.hostname,'square-dawn-518c.rzzmhl1.workers.dev');
 assert.equal(u.pathname,'/pocket-scan-review/');
 assert.equal(REVIEW_IDENTITY.uri,REVIEW_IDENTITY_URI);
 const filter=read('app.json').expo.android.intentFilters[0];
 assert.equal(filter.autoVerify,true);assert.equal(filter.action,'VIEW');
 assert.deepEqual(filter.data,[{scheme:'https',host:u.hostname,path:u.pathname},{scheme:'https',host:u.hostname,path:u.pathname.replace(/\/$/,'')}]);
 assert.deepEqual(filter.category,['BROWSABLE','DEFAULT']);
});
test('staged asset links match the dedicated public signing certificate only',()=>{
 assert.match(REVIEW_SIGNER_SHA256,/^(?:[0-9A-F]{2}:){31}[0-9A-F]{2}$/);
 const links=read('identity-review/assetlinks.json');
 assert.deepEqual(links,[{relation:['delegate_permission/common.handle_all_urls'],target:{namespace:'android_app',package_name:REVIEW_PACKAGE,sha256_cert_fingerprints:[REVIEW_SIGNER_SHA256]}}]);
 assert.notEqual(REVIEW_SIGNER_SHA256.replaceAll(':','').toLowerCase(),'fac61745dc0903786fb9ede62a962b399f7348f0bb6f899b8332667591033b9c');
});
test('public endpoint evidence is scoped to HTTPS preflight only',()=>{
 const e=read('identity-review/WORKERS_PUBLIC_PREFLIGHT.json');
 assert.equal(e.origin,new URL(REVIEW_IDENTITY_URI).origin);
 assert.equal(e.package_name,REVIEW_PACKAGE);
 assert.equal(e.certificate_sha256,REVIEW_SIGNER_SHA256);
 assert.equal(e.http_status,200);
 assert.equal(e.content_type,'application/json');
 assert.equal(e.statement_exact,true);
 assert.equal(e.google_dal_linked,true);
 assert.equal(e.android_app_links_runtime_verified,false);
 assert.equal(e.wallet_runtime_verified,false);
});
test('original fixed-message Devnet test remains',()=>{
 const s=readFileSync(new URL('../src/app/wallet-test.tsx',import.meta.url),'utf8');
 assert.ok(s.includes('MIDAS Pocket Scan laboratory test only. No transaction, payment, account login or authorization.'));
 assert.ok(s.includes('createSolanaDevnet'));
 assert.ok(s.includes('const identity=REVIEW_IDENTITY;'));
 assert.ok(!s.includes('signTransactions')&&!s.includes('sendTransaction'));
});
