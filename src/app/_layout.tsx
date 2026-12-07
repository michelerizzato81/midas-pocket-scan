import { Stack } from 'expo-router/stack';
export default function Layout(){return <Stack screenOptions={{headerStyle:{backgroundColor:'#101d2b'},headerTintColor:'#eaf3ff',contentStyle:{backgroundColor:'#101d2b'}}}><Stack.Screen name="index" options={{title:'MIDAS Pocket Scan'}}/><Stack.Screen name="wallet-test" options={{title:'Wallet test staging'}}/></Stack>;}
