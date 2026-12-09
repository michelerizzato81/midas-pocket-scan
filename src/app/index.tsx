import { CameraView,useCameraPermissions } from 'expo-camera';
import BackendInspector from '../features/pocket-scan/BackendInspector';
import { Link,useFocusEffect } from 'expo-router';
import { useCallback,useRef,useState } from 'react';
import { Platform,Pressable,ScrollView,Share,StyleSheet,Text,TextInput,View } from 'react-native';
import { demo,parseAddress,type DemoKind,type Inspection } from '../features/pocket-scan/model';
import {addShortlist,parsePublicReference,sharePublicAddress} from '../features/pocket-scan/public_reference';
const cases:[DemoKind,string][]=[['authorities','Authorities present'],['revoked','Authorities revoked'],['stale','Stale quote'],['missing','Missing quote'],['unsupported','Unsupported program']];
export default function Screen(){
 const [permission,requestPermission]=useCameraPermissions();
 const [scan,setScan]=useState(false),[input,setInput]=useState(''),[message,setMessage]=useState('Enter a public address or supported explorer link, or scan a QR.');
 const [report,setReport]=useState<Inspection|null>(null);
 const [shortlist,setShortlist]=useState<string[]>([]);
 const lock=useRef(false);
 useFocusEffect(useCallback(()=>()=>{lock.current=true;setScan(false);},[]));
 const validate=(value:string)=>{
  setReport(null);
  const ref=parsePublicReference(value);
  if(!ref){setInput('');setMessage('Rejected: use a public address or an exact supported explorer link. Payment requests are not accepted. Never enter private keys or seed phrases.');return;}
  setInput(ref.address);
  setMessage('Public address format accepted; not yet verified as a mint. No request has been sent.');
 };
 const share=async()=>{const message=sharePublicAddress(input);if(!message||Platform.OS!=='android')return;try{await Share.share({message});}catch{setMessage('Android sharing is unavailable.');}};

 const openCamera=async()=>{try{const p=permission?.granted?permission:await requestPermission();if(p.granted){lock.current=false;setScan(true);}else setMessage('Camera permission denied. Manual address input is available.');}catch{setMessage('Camera unavailable. Use manual input.');}};
 return <ScrollView contentContainerStyle={s.body}>
  <Text style={s.kicker}>MIDAS / 0.1.3 / DEVELOPMENT CANDIDATE</Text>
  <Text style={s.title}>Inspect before you act.</Text>
  <Text style={s.text}>Read-only token evidence. Never enter private keys or seed phrases. Address format cannot establish key type or ownership. No orders. A selected public address is sent only after explicit inspection consent to the local backend. The separate laboratory route permits only a fixed nonfinancial Fake Wallet message.</Text>
  <View style={s.card}>
   <Text style={s.heading}>Public Solana address</Text>
   <TextInput style={s.input} value={input} onChangeText={v=>{setInput(v);setReport(null);setMessage('Validate or normalize the public reference before inspection.');}} autoCapitalize="none" autoCorrect={false} maxLength={128} placeholder="Address or supported explorer link" placeholderTextColor="#9bafc3" accessibilityLabel="Public Solana address"/>
   <Pressable style={s.secondary} onPress={()=>{const m="EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v";setInput(m);validate(m);}}><Text style={s.text}>Use canonical USDC example</Text></Pressable>
   <Pressable style={s.button} onPress={()=>validate(input)}><Text style={s.buttonText}>Validate format</Text></Pressable>
   <Pressable style={s.secondary} onPress={()=>void openCamera()}><Text style={s.text}>Scan public-address QR</Text></Pressable>
   {scan&&<View><CameraView style={s.camera} facing="back" barcodeScannerSettings={{barcodeTypes:['qr']}} onBarcodeScanned={e=>{if(lock.current)return;lock.current=true;setScan(false);validate(e.data);}}/><Pressable style={s.secondary} onPress={()=>{lock.current=true;setScan(false);}}><Text style={s.text}>Close camera</Text></Pressable></View>}
   <Text style={s.note} accessibilityLiveRegion="polite">{message}</Text>
   <Text style={s.note}>Supported links: exact HTTPS Solscan token and Solana Explorer address links, without parameters. The app extracts the address locally; it does not open the link.</Text>
   <Pressable style={s.secondary} disabled={!parseAddress(input)} onPress={()=>setShortlist(old=>addShortlist(old,input))}><Text style={s.text}>Keep address in session shortlist</Text></Pressable>
   <Pressable style={s.secondary} disabled={!parseAddress(input)||Platform.OS!=='android'} onPress={()=>void share()}><Text style={s.text}>Share public address via Android</Text></Pressable>
   {!!shortlist.length&&<View style={{gap:8}}>
    <Text style={s.heading}>Session shortlist</Text>
    <Text style={s.note}>Explicitly saved public addresses only. Up to eight, kept in memory until the app state is discarded. Not inspected automatically.</Text>
    {shortlist.map(a=><Pressable key={a} style={s.secondary} onPress={()=>validate(a)}><Text style={s.text}>{a}</Text></Pressable>)}
    <Pressable style={s.secondary} onPress={()=>setShortlist([])}><Text style={s.text}>Clear shortlist</Text></Pressable>
   </View>}
  </View>
  <View style={s.card}><Text style={s.heading}>Offline demonstration</Text><Text style={s.note}>All sample addresses, amounts, prices and slots are synthetic. They do not describe the address above.</Text>
  {cases.map(([kind,label])=><Pressable key={kind} style={s.secondary} onPress={()=>setReport(demo(kind))}><Text style={s.text}>{label}</Text></Pressable>)}
  </View>
  {report&&<View style={s.card}><Text style={s.kicker}>SYNTHETIC EVIDENCE</Text><Text style={s.heading}>Account: {report.account.replaceAll('_',' ')}</Text>
  <Text style={s.text}>Mint authority: {report.mintAuthority}</Text><Text style={s.text}>Freeze authority: {report.freezeAuthority}</Text><Text style={s.text}>RPC slot: {report.slot??'unavailable'}</Text><Text style={s.text}>Quote timestamp: {report.priceTime===null?'unavailable':new Date(report.priceTime*1000).toISOString()}</Text><Text style={s.text}>Decimals: {report.decimals??'unavailable'}</Text><Text style={s.text}>Raw supply: {report.rawSupply??'unavailable'}</Text><Text style={s.text}>Price EUR: {report.priceEUR===null?'unavailable':String(report.priceEUR)}</Text><Text style={s.note}>Quote status: {report.priceStatus}. Authority state alone does not establish token safety, liquidity or investment quality.</Text></View>}
  <Link href="/wallet-test" asChild><Pressable style={s.secondary}><Text style={s.text}>Mobile Wallet Adapter — test staging</Text></Pressable></Link>
  <BackendInspector selectedAddress={input}/>
 </ScrollView>;
}
const s=StyleSheet.create({body:{padding:18,gap:16,paddingBottom:40},kicker:{fontSize:12,color:'#79dbbf',fontWeight:'700'},title:{fontSize:34,lineHeight:40,fontWeight:'800',color:'#f0f7ff'},heading:{fontSize:19,fontWeight:'700',color:'#f0f7ff'},text:{fontSize:15,lineHeight:22,color:'#e2edf8'},note:{fontSize:13,lineHeight:19,color:'#b3c4d6'},card:{backgroundColor:'#182b3d',borderRadius:15,padding:15,gap:12,borderWidth:1,borderColor:'#38536b'},input:{backgroundColor:'#101d2b',color:'#f0f7ff',borderColor:'#4b647b',borderWidth:1,borderRadius:8,padding:12,fontSize:15},button:{backgroundColor:'#79dbbf',padding:13,borderRadius:8},buttonText:{color:'#102031',fontWeight:'700',fontSize:15,textAlign:'center'},secondary:{borderColor:'#54718a',borderWidth:1,borderRadius:8,padding:12},camera:{width:'100%',height:260,borderRadius:8,overflow:'hidden'}});
