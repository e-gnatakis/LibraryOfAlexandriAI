#!/usr/bin/env python3
"""One loopback-only Explorer + query service with fixed byte-pinned assets."""
import argparse,re,sys
from urllib.parse import parse_qsl
from inspect_evidence import ROOT,checked,read_json,require
import local_query_api as api
import research_candidate_catalog as catalog
from candidate_intake import encode
from jsonschema import ValidationError
MANIFEST="6bf172f46b0c50b37c3dfd7ec21374636685a86abafcda8e3c46aaa6fec13da2"
MANIFEST_PATH="examples/safe-launcher/asset-manifest.json"
MIME={".html":"text/html; charset=utf-8",".js":"application/javascript; charset=utf-8",".css":"text/css; charset=utf-8",".svg":"image/svg+xml",".json":"application/json; charset=utf-8",".csv":"text/csv; charset=utf-8",".md":"text/plain; charset=utf-8",".txt":"text/plain; charset=utf-8"}
CSP="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
QUERY_KEYS={"web/index.html":{"record"},"web/graph.html":{"entity"},"web/evidence-review.html":{"claim"},"web/source-impact.html":{"kind","value"},"web/claim-comparison.html":{"claim"},"web/workflows.html":{"variant"},"web/source-bound.html":{"variant"}}
def manifest():
    doc=read_json(checked(ROOT,MANIFEST_PATH,MANIFEST))
    require(doc["format"]=="LIBRARY-SAFE-EXPLORER-ASSETS/0.1" and len(doc["files"])==135,"unexpected allowlist manifest")
    rows={}
    from pathlib import PurePosixPath
    for row in doc["files"]:
        path=row["path"];parts=PurePosixPath(path).parts
        require(re.fullmatch(r"[A-Za-z0-9._/-]+",path) and not path.startswith("/") and not any(p.startswith(".") for p in parts)
            and path=="/".join(parts) and path not in rows and row["content_type"]==MIME.get(PurePosixPath(path).suffix)
            and type(row["size_bytes"]) is int and 0<row["size_bytes"]<=api.MAX_BODY,"unsafe reviewed asset manifest")
        rows[path]=row
    return rows
def asset_bytes(path,rows):
    row=rows[path];raw=checked(ROOT,path,row["sha256"])
    require(len(raw)==row["size_bytes"],"reviewed asset size differs")
    if path=="web/research-candidates.json":
        require(raw==encode(catalog.catalog(root=ROOT)),"research candidate snapshot is stale")
    return raw,row["content_type"]
def preflight():
    rows=manifest()
    for path in rows:asset_bytes(path,rows)
    return rows
def asset_target(target,rows):
    if len(target)>api.MAX_TARGET:raise api.QueryError(414,"request_target_too_long")
    if not target.isascii() or not target.startswith("/") or "#" in target or any(ord(c)<33 or ord(c)>126 for c in target):raise api.QueryError(400,"invalid_asset_target")
    path,_,query=target.partition("?")
    if path=="/web/":path="/web/index.html"
    name=path[1:]
    if name not in rows:raise api.QueryError(404,"asset_not_allowlisted")
    if query:
        if re.search(r"%(?![0-9A-Fa-f]{2})",query):raise api.QueryError(400,"invalid_asset_query")
        try:pairs=parse_qsl(query,keep_blank_values=True,strict_parsing=True,max_num_fields=4,encoding="utf-8",errors="strict")
        except (ValueError,UnicodeError):raise api.QueryError(400,"invalid_asset_query")
        keys=[k for k,v in pairs]
        if len(set(keys))!=len(keys) or not set(keys)<=QUERY_KEYS.get(name,set()) or any(not re.fullmatch(r"[ -~]{1,2048}",v) for k,v in pairs):
            raise api.QueryError(400,"invalid_asset_query")
    return name
class ExplorerHandler(api.Handler):
    def do_GET(self):
        if self.path.startswith(api.PREFIX):return super().do_GET()
        try:
            self.guard()
            name=asset_target(self.path,self.server.reviewed_assets)
            raw,mime=asset_bytes(name,self.server.reviewed_assets)
            self.close_connection=True;self.send_response(200)
            self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(raw)))
            self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("X-Content-SHA256",api.digest(raw));self.send_header("Connection","close")
            self.send_header("Content-Security-Policy",CSP);self.send_header("Referrer-Policy","no-referrer")
            self.end_headers();self.wfile.write(raw)
        except api.QueryError as e:self.reply(e.status,{"error":e.reason})
        except (ValueError,OSError,KeyError,TypeError,ValidationError):self.reply(503,{"error":"reviewed_asset_unavailable"})
def server(port):
    require(type(port) is int and 0<=port<=65535,"invalid port")
    rows=preflight();httpd=api.Server(("127.0.0.1",port),ExplorerHandler);httpd.reviewed_assets=rows
    return httpd
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--port",type=int,default=8767);parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    try:
        if args.check:print(f"Verified {len(preflight())} exact allowlisted assets; no server started.");return
        with server(args.port) as httpd:
            print("Local Explorer: http://127.0.0.1:"+str(httpd.server_address[1])+"/web/",flush=True)
            print("Local query API at same port under /query/v0.1/; no repo root exposure.",flush=True)
            httpd.serve_forever()
    except (OSError,ValueError,TypeError,KeyError,ValidationError) as exc:parser.exit(2,"Safe Explorer rejected: "+str(exc)+"\n")
    except KeyboardInterrupt:return
if __name__=="__main__":main()
