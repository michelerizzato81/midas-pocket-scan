export const CLASSIC_TOKEN_PROGRAM = 'TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA';
const ALPHABET = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz';
const U64_MAX = (1n << 64n) - 1n;
export type EvidenceMode = 'synthetic' | 'imported_unverified';
type Obj = Record<string, unknown>;
const obj = (x: unknown): Obj | null => typeof x === 'object' && x !== null && !Array.isArray(x) ? x as Obj : null;
export function parseAddress(input: unknown): string | null {
  if(typeof input !== 'string' || input.length > 128) return null;
  const s = input.trim();
  if(s.length < 32 || s.length > 44) return null;
  let n = 0n;
  for(const c of s){const i = ALPHABET.indexOf(c); if(i < 0) return null; n = n*58n + BigInt(i);}
  let bytes = 0;
  while(n > 0n){n >>= 8n; bytes++;}
  const zeros = s.match(/^1*/)?.[0].length ?? 0;
  return bytes + zeros === 32 ? s : null;
}
export function requestPlan(input: unknown) {
  const mint = parseAddress(input);
  if(!mint) throw new Error('Invalid public address');
  return {
    rpc: {url:'https://api.mainnet-beta.solana.com',method:'POST',body:{jsonrpc:'2.0',id:1,method:'getAccountInfo',params:[mint,{encoding:'jsonParsed',commitment:'finalized'}]}},
    price: {url:'https://pro-api.coingecko.com/api/v3/simple/token_price/solana?contract_addresses='+encodeURIComponent(mint)+'&vs_currencies=eur&include_last_updated_at=true',method:'GET'},
    executionEnabled:false,
  } as const;
}
type Authority = 'present'|'revoked'|'unknown';
type AccountState = 'unavailable'|'unsupported_program'|'not_mint'|'uninitialized'|'mint';
export type Inspection = {
  mint:string; mode:EvidenceMode; account:AccountState; slot:number|null;
  mintAuthority:Authority;freezeAuthority:Authority; decimals:number|null; rawSupply:string|null;
  priceEUR:number|null; priceTime:number|null; priceStatus:'available'|'missing'|'stale'|'invalid'|'not_applicable';
};
function authority(x:unknown):Authority {return x===null?'revoked':typeof x==='string' && parseAddress(x)===x?'present':'unknown';}
export function inspectEvidence(input:unknown,rpc:unknown,price:unknown,mode:EvidenceMode,nowSeconds:number):Inspection {
  const mint=parseAddress(input);
  if(!mint) throw new Error('Invalid public address');
  if(mode!=='synthetic'&&mode!=='imported_unverified')throw new Error('Unsupported evidence mode');
  if(!Number.isSafeInteger(nowSeconds)||nowSeconds<0)throw new Error('Invalid evaluation time');
  const out:Inspection={mint,mode,account:'unavailable',slot:null,mintAuthority:'unknown',freezeAuthority:'unknown',decimals:null,rawSupply:null,priceEUR:null,priceTime:null,priceStatus:'not_applicable'};
  const envelope=obj(rpc);
  if(!envelope||envelope.error!==undefined)return out;
  const result=obj(envelope.result), ctx=obj(result?.context), account=obj(result?.value);
  if(typeof ctx?.slot!=='number'||!Number.isSafeInteger(ctx.slot)||ctx.slot<0||!account)return out;
  out.slot=ctx.slot;
  if(account.owner!==CLASSIC_TOKEN_PROGRAM){out.account='unsupported_program';return out;}
  const data=obj(account.data), parsed=obj(data?.parsed), info=obj(parsed?.info);
  if(data?.program!=='spl-token'||parsed?.type!=='mint'||!info||account.executable!==false){out.account='not_mint';return out;}
  if(info.isInitialized!==true){out.account=info.isInitialized===false?'uninitialized':'unavailable';return out;}
  if(typeof info.decimals!=='number'||!Number.isInteger(info.decimals)||info.decimals<0||info.decimals>255||
     typeof info.supply!=='string'||!/^\d{1,20}$/.test(info.supply)||BigInt(info.supply)>U64_MAX) return out;
  out.account='mint';out.decimals=info.decimals;out.rawSupply=info.supply;
  out.mintAuthority=authority(info.mintAuthority);out.freezeAuthority=authority(info.freezeAuthority);
  const quotes=obj(price);
  const q=quotes && Object.prototype.hasOwnProperty.call(quotes,mint)?obj(quotes[mint]):null;
  if(!q||q.eur===undefined||q.last_updated_at===undefined){out.priceStatus='missing';return out;}
  const n=typeof q.eur==='number'?q.eur:NaN;const time=q.last_updated_at;
  if(!Number.isFinite(n)||n<=0||typeof time!=='number'||!Number.isSafeInteger(time)||time<0||time>nowSeconds+30){out.priceStatus='invalid';return out;}
  if(nowSeconds-time>300){out.priceStatus='stale';return out;}
  out.priceEUR=n;out.priceTime=time;out.priceStatus='available';return out;
}
export const DEMO_MINT='11111111111111111111111111111112';
export const DEMO_NOW=1760000000;
export type DemoKind='authorities'|'revoked'|'stale'|'missing'|'unsupported';
export function demo(kind:DemoKind):Inspection {
  const active=kind==='authorities';
  const info={isInitialized:true,decimals:6,supply:'5000000000',mintAuthority:active?DEMO_MINT:null,freezeAuthority:active?DEMO_MINT:null};
  const rpc={result:{context:{slot:123456},value:{owner:kind==='unsupported'?'unsupported-program':CLASSIC_TOKEN_PROGRAM,executable:false,data:{program:'spl-token',parsed:{type:'mint',info}}}}};
  const market=kind==='missing'?{}:{[DEMO_MINT]:{eur:0.125,last_updated_at:DEMO_NOW-(kind==='stale'?900:30)}};
  return inspectEvidence(DEMO_MINT,rpc,market,'synthetic',DEMO_NOW);
}
