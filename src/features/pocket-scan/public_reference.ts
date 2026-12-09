import {parseAddress} from './model.ts';

/** Accept only literal public-address references, never payment intents. */
export type PublicReference={address:string,source:'bare'|'solscan'|'solana_explorer'};
export function parsePublicReference(value:unknown):PublicReference|null{
 if(typeof value!=='string'||value.length>128)return null;
 const bare=parseAddress(value);
 if(bare)return {address:bare,source:'bare'};
 // Exact host and path. No URL normalization, queries, percent encodings,
 // credentials, port, fragment, redirects or navigation.
 const match=/^https:\/\/(solscan\.io\/token|explorer\.solana\.com\/address)\/([1-9A-HJ-NP-Za-km-z]{32,44})\/?$/.exec(value.trim());
 if(!match)return null;
 const address=parseAddress(match[2]);
 if(!address)return null;
 return {address,source:match[1]==='solscan.io/token'?'solscan':'solana_explorer'};
}
export const MAX_SHORTLIST=8;
/** Explicitly selected addresses only. In-memory, never synced or persisted. */
export function addShortlist(previous:readonly string[],candidate:unknown):string[]{
 const address=parseAddress(candidate);
 const validated=Array.from(new Set(previous.filter(x=>parseAddress(x)===x))).slice(0,MAX_SHORTLIST);
 return address?[address,...validated.filter(x=>x!==address)].slice(0,MAX_SHORTLIST):validated;
}
export function sharePublicAddress(value:unknown):string|null{
 const address=parseAddress(value);
 if(!address)return null;
 return 'Pocket Scan — public address (not verified as a mint):\n'+address+'\nhttps://explorer.solana.com/address/'+address;
}
