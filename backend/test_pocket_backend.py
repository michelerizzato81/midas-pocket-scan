import json,unittest
import gateway as g
import pocket_backend as b
M=g.USDC
ID='0123456789abcdef0123456789abcdef'
NOW=1796659200
def request(m=M,r=ID):
 return {'version':1,'network':'solana-mainnet','mint':m,'requestId':r}
def account(valid=True):
 return {'jsonrpc':'2.0','id':1,'result':{'context':{'slot':123456},'value':{'owner':b.CLASSIC,'executable':False,'data':{'program':'spl-token','parsed':{'type':'mint','info':{'isInitialized':valid,'decimals':6,'supply':'1000000000','mintAuthority':None,'freezeAuthority':None}}}}}}
class FakeGate:
 mode='live'
 def __init__(self):self.calls=[]
 def get(self,d):
  self.calls.append(d)
  return {'mode':'live','data_json':json.dumps({d['mints'][0]:{'eur':0.9,'last_updated_at':NOW}})}
class Tests(unittest.TestCase):
 def test_parse(self):self.assertEqual(b.parse_request(json.dumps(request()).encode()),request())
 def test_bad_address(self):
  with self.assertRaises((ValueError,g.Denied)):b.parse_request(json.dumps(request('https://invalid')).encode())
 def test_extra_field(self):
  with self.assertRaises(ValueError):b.parse_request(json.dumps({**request(),'key':'not permitted'}).encode())
 def test_wrong_network(self):
  with self.assertRaises(ValueError):b.parse_request(json.dumps({**request(),'network':'devnet'}).encode())
 def test_duplicate_keys(self):
  with self.assertRaises(ValueError):b.parse_request(b'{"version":1,"version":1}')
 def test_rpc_match(self):
  small,m=b.project_rpc(account());self.assertTrue(m);self.assertEqual(small['result']['context']['slot'],123456)
 def test_invalid_mint_no_market(self):
  g1=FakeGate();x=b.Inspector(g1,lambda _:account(False),lambda:NOW).inspect(request())
  self.assertIsNone(x['price']);self.assertEqual(len(g1.calls),0)
 def test_market_match(self):
  g1=FakeGate();x=b.Inspector(g1,lambda _:account(),lambda:NOW).inspect(request())
  self.assertEqual(x['price'][M]['eur'],0.9);self.assertEqual(g1.calls[0]['mints'],[M])
  self.assertEqual(x['mode'],'imported_unverified')
 def test_duplicate_request(self):
  i=b.Inspector(FakeGate(),lambda _:account(),lambda:NOW);i.inspect(request())
  with self.assertRaises(g.Denied):i.inspect(request())
 def test_rate_limit(self):
  i=b.Inspector(FakeGate(),lambda _:account(),lambda:NOW);i.inspect(request())
  with self.assertRaises(g.Denied):i.inspect(request(r='a'*32))
 def test_rpc_error(self):
  with self.assertRaises(ValueError):b.project_rpc({'jsonrpc':'2.0','id':2})
 def test_missing_account(self):
  small,m=b.project_rpc({'jsonrpc':'2.0','id':1,'result':{'context':{'slot':1},'value':None}})
  self.assertFalse(m);self.assertIsNone(small['result']['value'])
if __name__=='__main__':unittest.main()
