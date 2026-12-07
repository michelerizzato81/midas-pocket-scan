import {useRef,useState} from 'react';
import {Platform,Pressable,StyleSheet,Text,View} from 'react-native';
import {createInspector} from './gateway_contract';
import {createLocalBackendTransport} from './local_backend_transport';
import {parseAddress,type Inspection} from './model';
const clock=()=>Math.floor(Date.now()/1000);
let seq=0;
const inspect=createInspector({enabled:Platform.OS==='android',mode:'imported_unverified',transport:createLocalBackendTransport((u,i)=>fetch(u,i)),clock});
export default function BackendInspector({selectedAddress}:{selectedAddress:string}){
 const [busy,setBusy]=useState(false),[result,setResult]=useState<Inspection|null>(null),[status,setStatus]=useState('Ready for a selected public mint.');
 const running=useRef(false);
 const mint=parseAddress(selectedAddress);
 const visible=result&&result.mint===mint?result:null;
 async function run(){
  if(!mint||running.current||Platform.OS!=='android')return;
  running.current=true;setBusy(true);setResult(null);setStatus('Requesting selected public mint...');
  try{
   const rid=Date.now().toString(16).padStart(16,'0')+(++seq).toString(16).padStart(16,'0');
   const r=await inspect(mint,rid,true);
   setResult(r.inspection);
   setStatus(r.inspection.account==='mint'?'Selected mint response validated.':'Selected account is unavailable or not a supported mint.');
  }catch{setStatus('Local backend unavailable. Check adb reverse and authorized backend; no automatic retry.');}
  finally{running.current=false;setBusy(false);}
 }
 return <View style={s.card}>
  <Text style={s.heading}>Live token evidence</Text>
  <Text style={s.note}>One press sends the selected public address to your local backend for finalized Solana RPC and, for a validated mint, CoinGecko market data. The API key remains on the backend. No connected wallet address is sent.</Text>
  <Text style={s.note}>Selected mint: {mint??'No valid public address selected'}</Text>
  <Pressable style={s.button} disabled={!mint||busy||Platform.OS!=='android'} onPress={()=>void run()}><Text style={s.buttonText}>Inspect selected public mint</Text></Pressable>
  <Text accessibilityLiveRegion="polite" style={s.text}>{status}</Text>
  {visible&&<View style={{gap:6}}>
   <Text style={s.note}>BACKEND / IMPORTED UNVERIFIED</Text>
   <Text style={s.text}>Diagnostic mint: {visible.mint}</Text>
   <Text style={s.text}>Account: {visible.account}</Text>
   <Text style={s.text}>Finalized RPC slot: {visible.slot??'unavailable'}</Text>
   <Text style={s.text}>Decimals: {visible.decimals??'unavailable'}</Text>
   <Text style={s.text}>Mint authority: {visible.mintAuthority}</Text>
   <Text style={s.text}>Freeze authority: {visible.freezeAuthority}</Text>
   <Text style={s.text}>Price status: {visible.priceStatus}</Text>
   <Text style={s.text}>Quote EUR: {visible.priceEUR??'unavailable'}</Text>
   <Text style={s.note}>Quote timestamp: {visible.priceTime===null?'unavailable':new Date(visible.priceTime*1000).toISOString()}</Text>
   <Text style={s.note}>Data by CoinGecko API. Current indicative quote, not executable price or a safety guarantee. Provider provenance is not independently authenticated.</Text>
  </View>}
 </View>;
}
const s=StyleSheet.create({card:{backgroundColor:'#182b3d',borderRadius:15,padding:15,gap:12,borderWidth:1,borderColor:'#38536b'},heading:{fontSize:19,fontWeight:'700',color:'#f0f7ff'},text:{fontSize:15,lineHeight:22,color:'#e2edf8'},note:{fontSize:13,lineHeight:19,color:'#b3c4d6'},button:{backgroundColor:'#79dbbf',padding:13,borderRadius:8},buttonText:{color:'#102031',fontWeight:'700',fontSize:15,textAlign:'center'}});
