#!/usr/bin/env python3
"""Loopback-only bounded read-only query HTTP service and local parity client."""
import argparse,http.client,io,json,re,socket,sys
from hashlib import sha256
from http.server import BaseHTTPRequestHandler,HTTPServer
from urllib.parse import parse_qsl
from inspect_evidence import ROOT,checked,require
import source_impact,claim_comparison,query_graph,license_inventory
from export_claim_evidence import export_claim
PREFIX="/query/v0.1/"
MAX_TARGET=4096
MAX_BODY=2*1024*1024
TIMEOUT=5
MAX_HEADER_LINE=8192
MAX_HEADERS_BYTES=16384
MAX_HEADERS=32
EXTRA_PINS={"repositories.json":"a407a0d4c0dd60f47f81a1dfa2e081de2e9b482bd482d2b2fd53ef23a6f9a65b",
            "verification-record.schema.json":"2f85bb8e9fa5c19d5e32d321fdbfcf9490c0d943179a864d7da857a5d0dba705",
            "lean-bindings.json":"ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356"}
def encode(d):return (json.dumps(d,ensure_ascii=False,allow_nan=False,sort_keys=True,indent=2)+"\n").encode()
def digest(raw):return sha256(raw).hexdigest()
class QueryError(ValueError):
    def __init__(self,status,reason):super().__init__(reason);self.status=status;self.reason=reason
def route(target):
    if len(target)>MAX_TARGET:raise QueryError(414,"request_target_too_long")
    if not target.isascii() or not target.startswith(PREFIX) or "#" in target or any(ord(c)<33 or ord(c)>126 for c in target):
        raise QueryError(400,"invalid_request_target")
    path,_,query=target.partition("?")
    name=path.removeprefix(PREFIX)
    if name not in ("capabilities","claim","graph","impact","comparison","license"):
        raise QueryError(404,"unknown_route")
    if re.search(r"%(?![0-9A-Fa-f]{2})",query):raise QueryError(400,"invalid_percent_escape")
    try:pairs=parse_qsl(query,keep_blank_values=True,strict_parsing=True,max_num_fields=16,encoding="utf-8",errors="strict")
    except (ValueError,UnicodeError):raise QueryError(400,"invalid_query")
    params={}
    for key,value in pairs:
        if not re.fullmatch(r"[a-z_]+",key) or not re.fullmatch(r"[!-~]{1,2048}|[ -~]{1,2048}",value):
            raise QueryError(400,"invalid_query_value")
        params.setdefault(key,[]).append(value)
    return name,params
def dispatch(target):
    name,p=route(target)
    allowed={"capabilities":set(),"claim":{"id"},"graph":{"start","end","predicate","max_hops","max_paths","max_expansions"},
             "impact":{"kind","value","hops","max_expansions"},"comparison":{"claim","hops","max_paths","max_expansions"},"license":{"query"}}[name]
    if set(p)-allowed or any(len(v)!=1 for k,v in p.items() if k not in ("claim","predicate")):
        raise QueryError(400,"unknown_or_duplicate_parameter")
    def one(k,default=None):
        v=p.get(k)
        if v is None:
            if default is None:raise QueryError(400,"missing_parameter")
            return default
        if len(v)!=1:raise QueryError(400,"duplicate_parameter")
        return v[0]
    def integer(k,default,lo,hi):
        v=one(k,str(default))
        if not re.fullmatch(r"[0-9]{1,5}",v) or not lo<=int(v)<=hi:raise QueryError(400,"out_of_range_parameter")
        return int(v)
    # Exact current profile, no received paths or network-selected sources.
    data=source_impact.snapshot()
    for file,pin in EXTRA_PINS.items():checked(ROOT,"registry/"+file,pin)
    if name=="capabilities":
        return {"format":"LIBRARY-LOCAL-QUERY-CAPABILITIES/0.1","routes": ["capabilities","claim","graph","impact","comparison","license"],
                "loopback_only":True,"read_only":True,"backend_replay":False,"public_hosting":False,"authenticated":False}
    if name=="claim":return export_claim(one("id"),with_replay=False)
    if name=="graph":
        pred=p.get("predicate",[])
        if len(set(pred))!=len(pred):raise QueryError(400,"duplicate_predicate")
        return query_graph.query(ROOT/"registry",one("start"),one("end"),pred,integer("max_hops",4,1,6),integer("max_paths",20,1,50),integer("max_expansions",5000,1,5000),{k:source_impact.PINS[k] for k in query_graph.SOURCES})
    if name=="impact":return source_impact.query(data,one("kind"),one("value"),integer("hops",1,0,4),integer("max_expansions",500,1,500))
    if name=="comparison":return claim_comparison.compare(claim_comparison.snapshot(),p.get("claim",[]),integer("hops",3,1,4),integer("max_paths",10,1,10),integer("max_expansions",500,1,500))
    return license_inventory.inventory(query=one("query","") or None)
class Server(HTTPServer):
    allow_reuse_address=True
    request_queue_size=8
    def get_request(self):
        conn,address=super().get_request();conn.settimeout(TIMEOUT);return conn,address
class Handler(BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1"
    server_version="LibraryLocalQuery/0.1"
    sys_version=""
    def parse_request(self):
        # Validate raw header framing before the standard email-style parser can
        # silently stop at a malformed line and hide later security headers.
        self.requestline=self.raw_requestline.decode("ascii","replace").rstrip("\r\n")
        self.request_version="HTTP/1.1";self.command=None
        def reject(status,reason):
            self.reply(status,{"error":reason});return False
        if not re.fullmatch(rb"[A-Z]{1,16} [!-~]{1,4096} HTTP/1\.1\r\n",self.raw_requestline):
            return reject(400,"invalid_raw_request_line")
        raw_headers=[];size=0;count=0
        while True:
            line=self.rfile.readline(MAX_HEADER_LINE+1);size+=len(line)
            if len(line)>MAX_HEADER_LINE or size>MAX_HEADERS_BYTES:return reject(431,"raw_header_limit")
            if line==b"\r\n":
                raw_headers.append(line);break
            count+=1
            if count>MAX_HEADERS:return reject(431,"raw_header_limit")
            if not re.fullmatch(rb"[!#$%&'*+.^_`|~0-9A-Za-z-]+:[ -~]*\r\n",line):
                return reject(400,"malformed_raw_header")
            raw_headers.append(line)
        original=self.rfile
        try:
            self.rfile=io.BytesIO(b"".join(raw_headers))
            ok=super().parse_request()
        finally:self.rfile=original
        if ok and self.headers.defects:return reject(400,"malformed_parsed_header")
        return ok
    def log_message(self,*args):pass
    def reply(self,status,doc=None,raw=None):
        self.close_connection=True
        raw=encode(doc) if raw is None else raw
        self.send_response(status);self.send_header("Content-Type","application/json; charset=utf-8");self.send_header("Content-Length",str(len(raw)))
        self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Connection","close")
        self.send_header("X-Content-SHA256",digest(raw));self.end_headers()
        if self.command!="HEAD":self.wfile.write(raw)
    def send_error(self,code,message=None,explain=None):
        self.reply(code,{"error":"http_request_rejected"})
    def guard(self):
        if self.request_version!="HTTP/1.1" or self.requestline.split()!=[self.command,self.path,self.request_version]:
            raise QueryError(400,"invalid_http_request_line")
        expected="127.0.0.1:"+str(self.server.server_address[1])
        if self.headers.get_all("Host")!=[expected]:raise QueryError(403,"invalid_host")
        origins=self.headers.get_all("Origin",[])
        if origins not in ([],["http://"+expected]):raise QueryError(403,"invalid_origin")
        if self.headers.get_all("Transfer-Encoding") or self.headers.get_all("Content-Length",[]) not in ([],["0"]):raise QueryError(400,"request_body_not_permitted")
        if self.headers.get_all("Expect"):raise QueryError(400,"expect_not_permitted")
    def handle_expect_100(self):
        self.reply(417,{"error":"expect_not_permitted"});return False
    def do_GET(self):
        try:
            self.guard();raw=encode(dispatch(self.path))
            if len(raw)>MAX_BODY:raise QueryError(413,"response_too_large")
            self.reply(200,raw=raw)
        except QueryError as e:self.reply(e.status,{"error":e.reason})
        except (ValueError,KeyError,TypeError):self.reply(400,{"error":"query_or_snapshot_rejected"})
        except (OSError,RuntimeError,ImportError):self.reply(503,{"error":"local_source_unavailable"})
    def denied(self):self.reply(405,{"error":"method_not_permitted"})
    do_POST=do_PUT=do_PATCH=do_DELETE=do_OPTIONS=do_HEAD=do_CONNECT=do_TRACE=denied
    def __getattr__(self,name):
        if name.startswith("do_"):return self.denied
        raise AttributeError(name)
def server(port):
    require(type(port) is int and 0<=port<=65535,"invalid port")
    return Server(("127.0.0.1",port),Handler)
def verify_client(port,target):
    require(type(port) is int and 1<=port<=65535,"invalid loopback port")
    expected=encode(dispatch(target));require(len(expected)<=MAX_BODY,"local response exceeds limit")
    # Single fixed HTTP/1.1 contract: parse raw framing ourselves before
    # semantic fields, preventing malformed lines from hiding duplicates.
    with socket.create_connection(("127.0.0.1",port),timeout=TIMEOUT) as conn:
        conn.settimeout(TIMEOUT)
        conn.sendall(f"GET {target} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nConnection: close\r\n\r\n".encode("ascii"))
        with conn.makefile("rb") as stream:
            status=stream.readline(MAX_HEADER_LINE+1)
            require(re.fullmatch(rb"HTTP/1\.1 200 [ -~]+\r\n",status) is not None,"response status/framing rejected")
            headers={};size=0;count=0
            while True:
                line=stream.readline(MAX_HEADER_LINE+1);size+=len(line)
                require(len(line)<=MAX_HEADER_LINE and size<=MAX_HEADERS_BYTES,"response raw header bound")
                if line==b"\r\n":break
                count+=1
                require(count<=MAX_HEADERS,"response header count bound")
                require(re.fullmatch(rb"[!#$%&'*+.^_`|~0-9A-Za-z-]+:[ -~]*\r\n",line) is not None,"malformed raw response header")
                name,value=line[:-2].decode("ascii").split(":",1)
                headers.setdefault(name.lower(),[]).append(value.strip(" "))
            require(headers.get("content-type")==["application/json; charset=utf-8"],"response media type rejected")
            lengths=headers.get("content-length",[])
            require(len(lengths)==1 and re.fullmatch(r"[0-9]{1,8}",lengths[0]) and int(lengths[0])<=MAX_BODY and "transfer-encoding" not in headers,"invalid response length/framing")
            require("content-encoding" not in headers and headers.get("connection")==["close"],"unexpected response encoding/connection framing")
            raw=stream.read(int(lengths[0]))
            require(len(raw)==int(lengths[0]) and stream.read(1)==b"","response length/framing differs")
            require(raw==expected and headers.get("x-content-sha256")==[digest(raw)],"response differs from trusted local query")
            return raw

def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="action",required=True)
    s=sub.add_parser("serve");s.add_argument("--port",type=int,default=8767)
    v=sub.add_parser("verify");v.add_argument("--port",type=int,default=8767);v.add_argument("target")
    args=parser.parse_args()
    try:
        if args.action=="serve":
            with server(args.port) as httpd:
                print("Local only: http://127.0.0.1:"+str(httpd.server_address[1])+PREFIX,flush=True)
                httpd.serve_forever()
        else:sys.stdout.buffer.write(verify_client(args.port,args.target))
    except (ValueError,OSError,TimeoutError,http.client.HTTPException) as exc:parser.exit(2,"Local query API rejected: "+str(exc)+"\n")
    except KeyboardInterrupt:return
if __name__=="__main__":main()
