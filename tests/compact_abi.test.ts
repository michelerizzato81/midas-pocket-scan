import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);
const {compactProperties}=require('../plugins/compact-abi-policy.js');
const abi={type:'property',key:'reactNativeArchitectures',value:'arm64-v8a'};
test('compact branch opts into exact ABI plugin',()=>{
 const c=JSON.parse(readFileSync(new URL('../app.json',import.meta.url),'utf8')).expo;
 assert.equal(c.plugins.filter((p:unknown)=>p==='./plugins/with-compact-abi.js').length,1);
 assert.equal(c.version,'0.1.3');assert.equal(c.android.versionCode,3);
});
test('replaces all ABI declarations, preserves other properties and comments',()=>{
 const keep=[{type:'comment',value:'test comment'},{type:'property',key:'newArchEnabled',value:'true'}];
 const rows=[...keep,{...abi,value:'x86,x86_64,arm64-v8a,armeabi-v7a'},{...abi,value:'x86'}];
 assert.deepEqual(compactProperties(rows),[...keep,abi]);assert.equal(rows.length,4);
});
test('idempotent and works for missing ABI property',()=>{
 assert.deepEqual(compactProperties([]),[abi]);assert.deepEqual(compactProperties([abi]),[abi]);
 assert.throws(()=>compactProperties(null),TypeError);
});
