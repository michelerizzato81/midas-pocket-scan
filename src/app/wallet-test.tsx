import { useState } from 'react';
import { canOpenReviewWallet } from '../features/pocket-scan/review_wallet_access';
import { Platform,Text,View,Pressable,StyleSheet,ScrollView } from 'react-native';
import { QueryClient,QueryClientProvider } from '@tanstack/react-query';
import { getBase64Decoder } from '@solana/kit';
import { MobileWalletProvider,createSolanaDevnet,useMobileWallet } from '@wallet-ui/react-native-kit';

// Review-only Devnet test. Keep transaction and arbitrary-message operations absent.
const MODEL=(Platform.constants as {Model?:string}).Model;
const MESSAGE='MIDAS Pocket Scan laboratory test only. No transaction, payment, account login or authorization.';
const cluster=createSolanaDevnet({label:'Devnet',url:'https://api.devnet.solana.com'});
const identity={name:'MIDAS Pocket Scan Lab - Fake Wallet only',uri:'https://github.com/michelerizzato81/midas-pocket-scan'};
const queryClient=new QueryClient({defaultOptions:{queries:{retry:false}}});

function LabControls(){
 const {account,connect,disconnect,signMessages}=useMobileWallet();
 const [status,setStatus]=useState('Not connected');
 const [busy,setBusy]=useState(false);
 const [evidence,setEvidence]=useState('');
 const connectTest=async()=>{
  if(busy)return;setBusy(true);setEvidence('');
  try{const a=await connect();if(!a?.address)throw Error('Missing test address');setStatus('Test wallet connection returned.');}
  catch{setStatus('Test connection unavailable or declined.');}finally{setBusy(false);}
 };
 const signTest=async()=>{
  if(!account||busy)return;setBusy(true);setEvidence('');
  try{
   const msg=new TextEncoder().encode(MESSAGE);
   const payload=await signMessages(msg);
   if(!payload||!(payload instanceof Uint8Array)||payload.length!==64&&payload.length!==msg.length+64)throw Error('Unexpected signed payload');
   if(payload.length===msg.length+64&&!msg.every((v,i)=>payload[i]===v))throw Error('Message mismatch');
   const record={address:String(account.address),message:MESSAGE,payload:getBase64Decoder().decode(payload)};
   setEvidence(JSON.stringify(record));
   setStatus('Test signature returned; independent cryptographic verification pending.');
  }catch{setStatus('Test signature unavailable, invalid format or declined.');}finally{setBusy(false);}
 };
 const disconnectTest=async()=>{
  if(busy)return;setBusy(true);setEvidence('');
  try{await disconnect();setStatus('Disconnected.');}catch{setStatus('Disconnect unavailable.');}finally{setBusy(false);}
 };
 return <View style={s.card}>
  <Text style={s.text} accessibilityLiveRegion="polite">{status}</Text>
  <Text style={s.note}>{account?'Connected public test address: '+String(account.address):'No test account connected.'}</Text>
  {!account?<Pressable style={s.button} disabled={busy} onPress={()=>void connectTest()}><Text style={s.text}>Connect Fake Wallet</Text></Pressable>:<>
   <Text style={s.text}>Fixed message:</Text><Text style={s.note}>{MESSAGE}</Text>
   <Pressable style={s.button} disabled={busy} onPress={()=>void signTest()}><Text style={s.text}>Sign fixed test message</Text></Pressable>
   <Pressable style={s.button} disabled={busy} onPress={()=>void disconnectTest()}><Text style={s.text}>Disconnect test wallet</Text></Pressable>
  </>}
  {evidence?<View style={s.card}><Text style={s.note}>PUBLIC TEST SIGNATURE ONLY</Text><Text selectable testID="wallet-evidence" accessibilityLabel={evidence} style={s.note}>{evidence}</Text></View>:null}
 </View>;
}
export default function WalletTest(){
 const [acknowledged,setAcknowledged]=useState(false);
 const enabled=canOpenReviewWallet(Platform.OS,MODEL,acknowledged);
 return <ScrollView contentContainerStyle={s.body}><Text style={s.title}>Isolated wallet laboratory</Text><Text style={s.text}>Use only the official Fake Wallet on an isolated Android test device or emulator. Do not select any wallet holding real funds. The app cannot independently verify which wallet the system chooser opens. Devnet only; fixed nonfinancial test message; no transactions or arbitrary signing.</Text>
 {enabled?<QueryClientProvider client={queryClient}><MobileWalletProvider cluster={cluster} identity={identity}><LabControls/></MobileWalletProvider></QueryClientProvider>:Platform.OS===\'android\'?<View style={s.card}><Text style={s.note}>Before enabling this review flow, install the official Fake Wallet in an isolated test profile and ensure no personal wallet is selected. This action only enables the test controls; connecting and signing each require a separate user action.</Text><Pressable style={s.button} onPress={()=>setAcknowledged(true)}><Text style={s.text}>I am using an isolated Devnet test wallet</Text></Pressable></View>:<Text style={s.note}>Wallet test unavailable on this platform.</Text>}
 </ScrollView>;
}
const s=StyleSheet.create({body:{padding:20,gap:16,paddingBottom:40},title:{color:'#f0f7ff',fontSize:24,fontWeight:'700'},text:{color:'#e2edf8',fontSize:16,lineHeight:24},note:{color:'#79dbbf',fontSize:15},card:{gap:12},button:{padding:14,backgroundColor:'#28485e',borderRadius:8}});
