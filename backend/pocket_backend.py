#!/usr/bin/env python3
"""Read-only local Pocket Scan backend. Standard library; never exposes a provider key.
For an Android emulator or USB-connected test device, use adb reverse tcp:8769 tcp:8769.
The default listener is loopback-only; no public service or browser client.
"""
import argparse, datetime as dt, json, os, re, stat, sys, time, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from decimal import Decimal
import gateway as g

PORT=8769
RPC="https://api.mainnet-beta.solana.com"
CLASSIC="TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
BODY_LIMIT=1024
RESPONSE_LIMIT=1_000_000
U64=2**64-1

def parse_request(raw):
    if not isinstance(raw,bytes) or not 1<=len(raw)<=BODY_LIMIT:raise ValueError("Invalid request size")
    d=g.loads(raw.decode("utf-8"))
    if not isinstance(d,dict) or set(d)!={"version","network","mint","requestId"}:raise ValueError("Invalid request")
    if type(d["version"]) is not int or d["version"]!=1 or d["network"]!="solana-mainnet" or not isinstance(d["requestId"],str) or not re.fullmatch(r"[a-f0-9]{32}",d["requestId"]):raise ValueError("Invalid request")
    g.pubkey(d["mint"])
    return d

def rpc_account(mint):
    g.pubkey(mint)
    body={"jsonrpc":"2.0","id":1,"method":"getAccountInfo","params":[mint,{"encoding":"jsonParsed","commitment":"finalized"}]}
    req=urllib.request.Request(RPC,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","Accept":"application/json","User-Agent":"MIDAS-Pocket-Backend/1"},method="POST")
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),g.NoRedirect())
    with opener.open(req,timeout=12) as res:
        if res.status!=200:raise ValueError("RPC unavailable")
        raw=res.read(RESPONSE_LIMIT+1)
    if not raw or len(raw)>RESPONSE_LIMIT:raise ValueError("Invalid RPC body size")
    return g.loads(raw.decode("utf-8"))

def project_rpc(r):
    # Return only the public fields consumed by the model, not the raw RPC response.
    if not isinstance(r,dict) or r.get("jsonrpc")!="2.0" or type(r.get("id")) is not int or r["id"]!=1 or "error" in r:raise ValueError("Invalid RPC response")
    result=r["result"];slot=result["context"]["slot"];a=result["value"]
    if type(slot) is not int or not 0<=slot<=2**53-1:raise ValueError("Invalid slot")
    if a is None:return {"jsonrpc":"2.0","id":1,"result":{"context":{"slot":slot},"value":None}},False
    if not isinstance(a,dict):raise ValueError("Invalid account")
    owner=g.pubkey(a["owner"])
    if type(a["executable"]) is not bool:raise ValueError("Invalid account flags")
    small={"owner":owner,"executable":a["executable"],"data":None}
    mint=False
    data=a.get("data")
    if owner==CLASSIC and not a["executable"] and isinstance(data,dict):
        parsed=data.get("parsed")
        if data.get("program")=="spl-token" and isinstance(parsed,dict) and parsed.get("type")=="mint":
            info=parsed.get("info")
            if isinstance(info,dict):
                initialized=info.get("isInitialized")
                dec=info.get("decimals");supply=info.get("supply")
                if type(initialized) is bool and type(dec) is int and 0<=dec<=255 and isinstance(supply,str) and re.fullmatch(r"[0-9]{1,20}",supply) and int(supply)<=U64:
                    allowed={"isInitialized":initialized,"decimals":dec,"supply":supply}
                    for k in ("mintAuthority","freezeAuthority"):
                        if k in info:
                            if info[k] is None:allowed[k]=None
                            else:
                                try:allowed[k]=g.pubkey(info[k])
                                except g.Denied:pass
                    small["data"]={"program":"spl-token","parsed":{"type":"mint","info":allowed}}
                    mint=initialized
    return {"jsonrpc":"2.0","id":1,"result":{"context":{"slot":slot},"value":small}},mint

class Inspector:
    def __init__(self,gate,rpc=rpc_account,clock=time.time,budget=24):
        if gate.mode!="live":raise ValueError("Live gateway required")
        self.gate=gate;self.rpc=rpc;self.clock=clock;self.budget=budget
        self.ids=set();self.last=-float("inf")
    def inspect(self,request):
        now=int(self.clock());rid=request["requestId"]
        if rid in self.ids or len(self.ids)>=self.budget or now-self.last<10:
            raise g.Denied("inspection_budget_or_interval")
        self.ids.add(rid);self.last=now
        rpc,is_mint=project_rpc(self.rpc(request["mint"]))
        price=None
        if is_mint:
            try:
                reply=self.gate.get({"project":"pocket-scan","operation":"token_price","currency":"eur","mints":[request["mint"]]})
                if reply.get("mode")!="live":raise ValueError("Mode mismatch")
                q=g.loads(reply["data_json"])[request["mint"]]
                price={request["mint"]:{"eur":float(q["eur"]),"last_updated_at":q["last_updated_at"]}}
            except g.Denied:price=None
        return {**request,"mode":"imported_unverified","collectedAt":int(self.clock()),"rpc":rpc,"price":price}

class Handler(BaseHTTPRequestHandler):
    server_version="MIDAS"
    sys_version=""
    def log_message(self,*args):pass
    def reply(self,status,data):
        raw=json.dumps(data,allow_nan=False,separators=(",",":")).encode()
        self.send_response(status);self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(raw)));self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff");self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        if self.path=="/health" and self.client_address[0] in self.server.allowed_clients:
            self.reply(200,{"ok":True,"version":1,"service":"pocket-scan"})
        else:self.reply(404,{"error":"unavailable"})
    def do_POST(self):
        self.connection.settimeout(5)
        if self.path!="/v1/inspect" or self.client_address[0] not in self.server.allowed_clients or self.headers.get("Origin") or self.headers.get("Transfer-Encoding"):
            return self.reply(403,{"error":"request_not_allowed"})
        if self.headers.get("Host") not in self.server.allowed_hosts or self.headers.get("Content-Type")!="application/json":
            return self.reply(400,{"error":"invalid_headers"})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 1<=n<=BODY_LIMIT:raise ValueError()
            d=parse_request(self.rfile.read(n))
            out=self.server.inspector.inspect(d)
            self.reply(200,out)
        except g.Denied as e:self.reply(429 if e.code=="inspection_budget_or_interval" else 503,{"error":"inspection_unavailable"})
        except Exception:self.reply(400,{"error":"inspection_unavailable"})

def read_key(path):
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"r",encoding="utf-8") as f:
        s=os.fstat(f.fileno())
        if not stat.S_ISREG(s.st_mode) or s.st_uid!=os.getuid() or s.st_mode&0o077:raise RuntimeError("Private credential required")
        return f.read(1024).strip()

def serve(*,gate,host="127.0.0.1",allowed_client="127.0.0.1",seconds=600,budget=24,report_path=None):
    if not 1<=seconds<=900 or not 1<=budget<=24:raise ValueError("Bounded session required")
    # Default CLI binds loopback. A separately managed private test may supply another address.
    server=HTTPServer((host,PORT),Handler)
    server.timeout=1
    server.allowed_clients={allowed_client}
    server.allowed_hosts={"127.0.0.1:"+str(PORT),"localhost:"+str(PORT),host+":"+str(PORT)}
    inspector=Inspector(gate,budget=budget)
    server.inspector=inspector
    deadline=time.monotonic()+seconds
    print("Private Pocket Scan backend ready",flush=True)
    try:
        while time.monotonic()<deadline and len(inspector.ids)<budget:
            server.handle_request()
    finally:
        server.server_close()
        report={"mode":"bounded_backend_session","requests_attempted":len(inspector.ids),"listener_stopped":True,"gateway":gate.status()}
        if report_path:
            with Path(report_path).open("x") as f:json.dump(report,f,indent=2);f.write("\n")
        print(json.dumps(report,indent=2),flush=True)

def main():
    os.umask(0o077)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--authorized-key-file",type=Path,required=True)
    p.add_argument("--state-dir",type=Path,required=True)
    p.add_argument("--seconds",type=int,default=600)
    p.add_argument("--budget",type=int,default=12)
    p.add_argument("--confirm-authorized",action="store_true",required=True)
    a=p.parse_args()
    root=g.private_root(a.state_dir)
    gate=g.Gate(g.Ledger(root/"request_ledger.sqlite3"),mode="live",upstream=g.authorized_transport(read_key(a.authorized_key_file)),approved=True)
    serve(gate=gate,seconds=a.seconds,budget=a.budget)
if __name__=="__main__":
    try:main()
    except Exception as e:raise SystemExit("Stopped safely ("+type(e).__name__+")")
