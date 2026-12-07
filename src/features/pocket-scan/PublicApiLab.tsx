import {useRef,useState} from 'react';
import {Platform,Pressable,StyleSheet,Text,View} from 'react-native';
import {createInspector} from './gateway_contract';
import {createPublicDiagnostic,PUBLIC_TEST_MINT} from './public_transport';
import type {Inspection} from './model';

const MODEL=(Platform.constants as {Model?:string}).Model;
const LAB_EMULATOR=Platform.OS==='android'&&MODEL==='sdk_gphone64_arm64';
const clock=()=>Math.floor(Date.now()/1000);
let sequence=0;
const inspect=createInspector({enabled:LAB_EMULATOR,mode:'imported_unverified',transport:createPublicDiagnostic((url,init)=>fetch(url,init),clock),clock});
export default function PublicApiLab(){
  const [busy,setBusy]=useState(false);
  const [result,setResult]=useState<Inspection|null>(null);
  const [status,setStatus]=useState('Not run. Public API test only; no Analyst access.');
  const running=useRef(false);
  async function run(){
    if(!LAB_EMULATOR||running.current)return;
    running.current=true;setBusy(true);setResult(null);setStatus('Requesting fixed public USDC evidence...');
    try{
      const requestId=Date.now().toString(16).padStart(16,'0')+(++sequence).toString(16).padStart(16,'0');
      const r=await inspect(PUBLIC_TEST_MINT,requestId,true);
      setResult(r.inspection);
      setStatus(r.inspection.account==='mint'?'Public mint response validated.':'Public mint evidence unavailable or unsupported.');
    }catch{setStatus('Public diagnostic unavailable. No automatic retry.');}
    finally{running.current=false;setBusy(false);}
  }
  return <View style={s.card}>
    <Text style={s.heading}>Public API diagnostic — lab only</Text>
    <Text style={s.note}>One press sends only the fixed public USDC mint to Solana RPC and, for a validated mint, CoinGecko public API. No wallet address, credentials or signing request. The scanned address above is not transmitted.</Text>
    {LAB_EMULATOR?<Pressable style={s.button} disabled={busy} onPress={()=>void run()}><Text style={s.buttonText}>Run public USDC diagnostic</Text></Pressable>:<Text style={s.note}>Disabled outside the dedicated emulator model.</Text>}
    <Text accessibilityLiveRegion="polite" style={s.text}>{status}</Text>
    {result&&<View style={{gap:6}}>
      <Text style={s.note}>PUBLIC / IMPORTED UNVERIFIED — not Analyst evidence</Text>
      <Text style={s.text}>Diagnostic mint: {result.mint}</Text>
      <Text style={s.text}>Account: {result.account}</Text>
      <Text style={s.text}>Finalized RPC slot: {result.slot??'unavailable'}</Text>
      <Text style={s.text}>Decimals: {result.decimals??'unavailable'}</Text>
      <Text style={s.text}>Mint authority: {result.mintAuthority}</Text>
      <Text style={s.text}>Freeze authority: {result.freezeAuthority}</Text>
      <Text style={s.text}>Price status: {result.priceStatus}</Text>
      <Text style={s.text}>Quote EUR: {result.priceEUR??'unavailable'}</Text>
      <Text style={s.note}>Quote timestamp: {result.priceTime===null?'unavailable':new Date(result.priceTime*1000).toISOString()}</Text>
      <Text style={s.note}>Provider provenance is not independently authenticated. Authority state does not establish safety or investment quality.</Text>
    </View>}
  </View>;
}
const s=StyleSheet.create({card:{backgroundColor:'#182b3d',borderRadius:15,padding:15,gap:12,borderWidth:1,borderColor:'#38536b'},heading:{fontSize:19,fontWeight:'700',color:'#f0f7ff'},text:{fontSize:15,lineHeight:22,color:'#e2edf8'},note:{fontSize:13,lineHeight:19,color:'#b3c4d6'},button:{backgroundColor:'#79dbbf',padding:13,borderRadius:8},buttonText:{color:'#102031',fontWeight:'700',fontSize:15,textAlign:'center'}});
