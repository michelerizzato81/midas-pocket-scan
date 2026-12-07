import { useState } from 'react';
import { Text,View,Pressable,StyleSheet } from 'react-native';
import { MobileWalletProvider,createSolanaDevnet,useMobileWallet } from '@wallet-ui/react-native-kit';
// The operator must explicitly enable this flag in a separate emulator-only build
// after installing a known fake/test wallet. No real-wallet connection or signing.
const WALLET_TEST_ENABLED=false;
const cluster=createSolanaDevnet({label:'Devnet',url:'https://api.devnet.solana.com'});
const identity={name:'MIDAS Pocket Scan test',uri:'https://github.com/michelerizzato81'};
function ConnectOnly(){
 const {account,connect}=useMobileWallet();const [status,setStatus]=useState('No test session.');
 return <View style={s.card}><Text style={s.text}>{account?'Test wallet connected. No requests to sign.':status}</Text><Pressable style={s.button} onPress={()=>{void (async()=>{try{await connect();setStatus('Test connection returned.');}catch{setStatus('Test connection unavailable or declined.');}})();}}><Text style={s.text}>Connect test wallet (devnet)</Text></Pressable></View>;
}
export default function WalletTest(){return <View style={s.body}><Text style={s.title}>Connection test staging</Text><Text style={s.text}>Disabled in this candidate. Enable only in an isolated Android emulator with a fake/test wallet. No transaction or signing routes are included.</Text>{WALLET_TEST_ENABLED&&__DEV__?<MobileWalletProvider cluster={cluster} identity={identity}><ConnectOnly/></MobileWalletProvider>:<Text style={s.note}>Wallet runtime validation pending.</Text>}</View>;}
const s=StyleSheet.create({body:{padding:20,gap:16},title:{color:'#f0f7ff',fontSize:24,fontWeight:'700'},text:{color:'#e2edf8',fontSize:16,lineHeight:24},note:{color:'#79dbbf',fontSize:15},card:{gap:12},button:{padding:14,backgroundColor:'#28485e',borderRadius:8}});
