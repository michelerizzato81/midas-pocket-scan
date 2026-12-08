import { createPublicKey, generateKeyPairSync, sign, verify } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import assert from 'node:assert/strict';

export const MESSAGE='MIDAS Pocket Scan laboratory test only. No transaction, payment, account login or authorization.';
const ALPHABET='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz';
const PREFIX=Buffer.from('302a300506032b6570032100','hex');
function decode58(s){
 if(typeof s!=='string'||s.length<32||s.length>44)throw Error('Invalid public address');
 let n=0n;
 for(const c of s){const i=ALPHABET.indexOf(c);if(i<0)throw Error('Invalid Base58');n=n*58n+BigInt(i);}
 const bytes=[];while(n){bytes.unshift(Number(n&255n));n>>=8n;}
 const z=(s.match(/^1*/)?.[0].length??0);
 const b=Buffer.from([...Array(z).fill(0),...bytes]);if(b.length!==32)throw Error('Invalid address length');return b;
}
function encode58(b){
 let n=BigInt('0x'+b.toString('hex')),s='';
 while(n){s=ALPHABET[Number(n%58n)]+s;n/=58n;}
 let i=0;while(i<b.length&&b[i]===0)i++;
 return '1'.repeat(i)+s;
}
export function verifyEvidence(data){
 if(!data||Object.keys(data).sort().join(',')!=='address,message,payload'||data.message!==MESSAGE)throw Error('Unexpected test message or evidence fields');
 const key=createPublicKey({key:Buffer.concat([PREFIX,decode58(data.address)]),format:'der',type:'spki'});
 if(typeof data.payload!=='string'||data.payload.length>512||!/^[A-Za-z0-9+/]+={0,2}$/.test(data.payload))throw Error('Malformed payload');
 const raw=Buffer.from(data.payload,'base64'),msg=Buffer.from(MESSAGE,'utf8');
 if(raw.toString('base64')!==data.payload)throw Error('Noncanonical payload');
 const sig=raw.length===64?raw:raw.length===msg.length+64&&raw.subarray(0,msg.length).equals(msg)?raw.subarray(msg.length):null;
 if(!sig)throw Error('Unexpected signed payload format');
 return {fixed_nonfinancial_message:true,signature_valid:verify(null,msg,key,sig),signature_bytes:sig.length};
}
function selfTest(){
 const {publicKey,privateKey}=generateKeyPairSync('ed25519');
 const publicBytes=publicKey.export({format:'der',type:'spki'}).subarray(-32);
 const address=encode58(publicBytes);
 const msg=Buffer.from(MESSAGE);
 const sig=sign(null,msg,privateKey);
 const d={address,message:MESSAGE,payload:Buffer.concat([msg,sig]).toString('base64')};
 assert.equal(verifyEvidence(d).signature_valid,true);
 assert.equal(verifyEvidence({...d,payload:sig.toString('base64')}).signature_valid,true);
 const wrong=Buffer.from(sig);wrong[0]^=1;
 assert.equal(verifyEvidence({...d,payload:wrong.toString('base64')}).signature_valid,false);
 assert.throws(()=>verifyEvidence({...d,message:'different'}));
 console.log('4/4 offline cryptographic-verification tests passed; generated disposable keys only.');
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 if(process.argv[2]==='--self-test')selfTest();
 else if(process.argv.length===3){
  const result=verifyEvidence(JSON.parse(readFileSync(process.argv[2],'utf8')));
  console.log(JSON.stringify(result,null,2));if(!result.signature_valid)process.exitCode=2;
 }else throw Error('Use --self-test or a laboratory evidence JSON file');
}
