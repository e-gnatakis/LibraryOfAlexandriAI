import functools
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT=Path(__file__).resolve().parents[1]
BUILD=ROOT/"scripts/build_workflow_export.py"
FETCH=ROOT/"scripts/fetch_workflow_export.py"
PIN="a2eb18a9315fda90209c45d4436a3630599545d33ef8ff4f6c388f04daae13f4"

class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*_):pass
    def do_GET(self):
        if self.path=="/redirect/workflow/v0.1/index.json":
            self.send_response(302);self.send_header("Location","/workflow/v0.1/index.json");self.end_headers()
        else:super().do_GET()

class WorkflowHttpTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/"export"
        subprocess.run([sys.executable,"-B",str(BUILD),str(self.root)],check=True,capture_output=True)
        self.folder=self.root/"workflow/v0.1";self.index=self.folder/"index.json"
        self.original=self.index.read_bytes()
        self.assertEqual(sha256(self.original).hexdigest(),PIN)
        self.server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(self.root)))
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.addCleanup(self.stop)
        self.base=f"http://127.0.0.1:{self.server.server_port}"
        self.url=self.base+"/workflow/v0.1/index.json"
    def stop(self):
        self.server.shutdown();self.thread.join(timeout=5);self.server.server_close()
    def fetch(self,variant=None,pin=PIN,url=None):
        args=[sys.executable,"-B",str(FETCH),url or self.url,"--index-sha256",pin]
        if variant:args+=["--variant",variant]
        return subprocess.run(args,capture_output=True,timeout=10)
    def rejected(self,result):
        self.assertEqual(result.returncode,2,result.stderr)
        self.assertEqual(result.stdout,b"")
    def test_exact_index_and_both_original_packets(self):
        result=self.fetch()
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(result.stdout,self.original)
        doc=json.loads(result.stdout)
        self.assertFalse(doc["actual_workflow_replayed_by_api"])
        self.assertFalse(doc["canonical_promotion_authorized"])
        for row in doc["variants"]:
            variant=row["variant"]
            result=self.fetch(variant)
            self.assertEqual(result.returncode,0,result.stderr)
            expected=(ROOT/"experiments/mixed-workflow"/variant/"packet.json").read_bytes()
            self.assertEqual(result.stdout,expected)
            self.assertEqual(row["sha256"],sha256(expected).hexdigest())
            self.assertEqual(row["size_bytes"],len(expected))
        new=Path(self.temp.name)/"second"
        subprocess.run([sys.executable,"-B",str(BUILD),str(new)],check=True,capture_output=True)
        for f in self.root.rglob("*.json"):self.assertEqual(f.read_bytes(),(new/f.relative_to(self.root)).read_bytes())
    def test_repinned_index_scope_path_status_and_count_rejected(self):
        changes=[
            lambda d:d.update(canonical_promotion_authorized=True),
            lambda d:d["variants"][0].update(path="../external.json"),
            lambda d:d["variants"][1].update(archived_plan_status="ALL_EXPECTATIONS_MET"),
            lambda d:d["variants"][1].update(archived_counts={"executed":6,"not_run":0}),
            lambda d:d["variants"].append(d["variants"][0]),
            lambda d:d["variants"][0].update(size_bytes=1)
        ]
        for change in changes:
            doc=json.loads(self.original);change(doc);raw=json.dumps(doc).encode()
            self.index.write_bytes(raw)
            self.rejected(self.fetch("blocked",sha256(raw).hexdigest()))
    def test_modified_missing_malformed_oversized_and_redirect(self):
        path=self.folder/"packets/blocked.json";raw=path.read_bytes()
        path.write_bytes(raw+b"\n")
        self.rejected(self.fetch("blocked"))
        path.unlink();self.rejected(self.fetch("blocked"))
        self.rejected(self.fetch(pin="0"*64))
        self.rejected(self.fetch(url=self.base+"/redirect/workflow/v0.1/index.json"))
        for raw in (b'{"duplicate":1,"duplicate":2}',b"x"*(64*1024+1)):
            self.index.write_bytes(raw)
            self.rejected(self.fetch(pin=sha256(raw).hexdigest()))

if __name__=="__main__":unittest.main()
