import http.client,json,socket,sys,threading,unittest,subprocess
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import local_query_api as a
FIXTURE=ROOT/"examples/local-query-api/frozen-targets.json"
PIN="5afbe2e37e597a57cc9f5fe293a7bf093def95ba137f56d4ee571b82e2745b83"
class LiveAPI(unittest.TestCase):
    def setUp(self):
        raw=FIXTURE.read_bytes();self.assertEqual(a.digest(raw),PIN);self.fixture=json.loads(raw)
        self.server=a.server(0);self.port=self.server.server_address[1]
        self.assertEqual(self.server.server_address[0],"127.0.0.1")
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
    def tearDown(self):
        self.server.shutdown();self.thread.join(5);self.server.server_close()
    def request(self,target,method="GET",headers=None):
        c=http.client.HTTPConnection("127.0.0.1",self.port,timeout=5)
        try:
            c.request(method,target,headers=headers or {});r=c.getresponse();return r.status,r.read(),r.headers
        finally:c.close()
    def test_live_exact_frozen_cli_parity(self):
        for case in self.fixture["cases"]:
            with self.subTest(case=case["name"]):
                status,body,headers=self.request(case["target"])
                self.assertEqual(status,200);self.assertEqual(a.digest(body),case["expected_body_sha256"])
                cli=subprocess.check_output([sys.executable,"-B",str(ROOT/"scripts"/case["cli"][0]),*case["cli"][1:]])
                self.assertEqual(body,cli);self.assertEqual(body,a.verify_client(self.port,case["target"]))
                self.assertEqual(headers["X-Content-SHA256"],a.digest(body));self.assertIsNone(headers.get("Access-Control-Allow-Origin"))
        d=json.loads(self.request("/query/v0.1/capabilities")[1]);self.assertTrue(d["loopback_only"]);self.assertFalse(d["authenticated"])
    def test_live_invalid_routes_queries_methods_headers(self):
        for target in self.fixture["negative_targets"]:
            with self.subTest(target=target):self.assertIn(self.request(target)[0],(400,404))
        for method in ("POST","PUT","DELETE","OPTIONS","HEAD","PATCH","CUSTOM"):
            self.assertEqual(self.request("/query/v0.1/claim?id=exp019-qmaps",method)[0],405)
        for headers in ({"Host":"evil.example"},{"Origin":"https://evil.example"},{"Content-Length":"1"},{"Transfer-Encoding":"chunked"}):
            self.assertIn(self.request("/query/v0.1/capabilities",headers=headers)[0],(400,403))
        for target in ("/query/v0.1/impact?kind=entity&value="+"a"*4100,"/query/v0.1/impact?kind=entity&value=%0Anew","/query/v0.1/claim?id=exp019-qmaps&"+("&".join("x=1" for _ in range(17)))):
            self.assertIn(self.request(target)[0],(400,414))
        with socket.create_connection(("127.0.0.1",self.port),timeout=5) as s:
            s.sendall(f"GET /query/v0.1/capabilities HTTP/1.1\r\nHost: 127.0.0.1:{self.port}\r\nHost: evil.example\r\nConnection: close\r\n\r\n".encode())
            self.assertIn(b"403",s.recv(1024).split(b"\r\n")[0])
    def test_raw_malformed_headers_never_dispatch(self):
        host=f"Host: 127.0.0.1:{self.port}\r\n".encode()
        cases=[
            b"invalid header\r\nOrigin: https://evil.example\r\n",
            b"invalid header\r\nHost: evil.example\r\n",
            b"invalid header\r\nContent-Length: 1\r\n",
            b"Origin : https://evil.example\r\n",b"Transfer-Encoding : chunked\r\n",
            b"X-Test: ok\r\n Origin: https://evil.example\r\n",
            b"X-Test: hi\tthere\r\n",b"X-Test: hi\x00there\r\n",
            b"X-Test: "+b"a"*8192+b"\r\n",
            b"".join(b"X-Test: a\r\n" for _ in range(33)),
            b"".join(b"X-Test: "+b"a"*6000+b"\r\n" for _ in range(3)),
        ]
        def raw(requestline,headers):
            with socket.create_connection(("127.0.0.1",self.port),timeout=5) as conn:
                conn.sendall(requestline+host+headers+b"\r\n")
                return conn.recv(1024).split(b"\r\n")[0]
        with patch.object(a,"dispatch",wraps=a.dispatch) as invoked:
            for headers in cases:
                self.assertRegex(raw(b"GET /query/v0.1/capabilities HTTP/1.1\r\n",headers),rb"HTTP/1.1 (400|431)")
            for line in (b"GET  /query/v0.1/capabilities HTTP/1.1\r\n",b"GET /query/v0.1/capabilities  HTTP/1.1\r\n",b"GET /query/v0.1/capabilities HTTP/1.1\n"):
                self.assertRegex(raw(line,b""),rb"HTTP/1.1 400")
            invoked.assert_not_called()
        self.assertEqual(self.request("/query/v0.1/capabilities")[0],200)
    def test_live_incomplete_request_socket_inactivity_timeout(self):
        with patch.object(a,"TIMEOUT",0.15):
            with socket.create_connection(("127.0.0.1",self.port),timeout=2) as conn:
                conn.sendall(b"GET /query/v0.1/capabilities HTTP/1.1\r\nHost:")
                self.assertEqual(conn.recv(1024),b"")
        self.assertEqual(self.request("/query/v0.1/capabilities")[0],200)
    def test_exact_body_with_malformed_raw_response_framing_rejected(self):
        target=self.fixture["cases"][0]["target"];body=a.encode(a.dispatch(target))
        base=(b"HTTP/1.1 200 OK\r\nContent-Type: application/json; charset=utf-8\r\n"+
              f"Content-Length: {len(body)}\r\nX-Content-SHA256: {a.digest(body)}\r\nConnection: close\r\n".encode())
        invalid=[
            b"invalid header\r\nTransfer-Encoding: chunked\r\n",
            b"invalid header\r\n"+f"Content-Length: {len(body)}\r\n".encode(),
            b"Transfer-Encoding : chunked\r\n",
            b"X-Test: ok\r\n Transfer-Encoding: chunked\r\n",
            b"X-Test: tab\there\r\n",
            b"X-Test: nul\x00here\r\n",
            f"Content-Length: {len(body)}\r\n".encode(),
            b"Transfer-Encoding: chunked\r\n",
            b"Content-Encoding: identity\r\n",
            b"Content-Type: application/json; charset=utf-8\r\n",
            f"X-Content-SHA256: {a.digest(body)}\r\n".encode(),
            b"X-Test: "+b"a"*8192+b"\r\n",
            b"".join(b"X-Test: a\r\n" for _ in range(33)),
            b"".join(b"X-Test: "+b"a"*6000+b"\r\n" for _ in range(3)),
        ]
        for extra in invalid:
            def fake(handler):
                handler.wfile.write(base+extra+b"\r\n"+body);handler.close_connection=True
            with patch.object(a.Handler,"do_GET",fake):
                with self.assertRaises(ValueError):a.verify_client(self.port,target)
        def extra_body(handler):
            handler.wfile.write(base+b"\r\n"+body+b"x");handler.close_connection=True
        with patch.object(a.Handler,"do_GET",extra_body):
            with self.assertRaisesRegex(ValueError,"framing"):a.verify_client(self.port,target)
        self.assertEqual(a.verify_client(self.port,target),body)
    def test_client_rejects_altered_repinned_response(self):
        original=a.Handler.do_GET
        def tampered(handler):handler.reply(200,{"fabricated":"repinned body"})
        with patch.object(a.Handler,"do_GET",tampered):
            with self.assertRaisesRegex(ValueError,"differs"):a.verify_client(self.port,self.fixture["cases"][0]["target"])
        def redirect(handler):handler.reply(302,{"redirect":"no"})
        with patch.object(a.Handler,"do_GET",redirect):
            with self.assertRaises(ValueError):a.verify_client(self.port,self.fixture["cases"][0]["target"])
        def oversized(handler):
            handler.send_response(200);handler.send_header("Content-Type","application/json; charset=utf-8");handler.send_header("Content-Length",str(a.MAX_BODY+1));handler.send_header("Connection","close");handler.end_headers();handler.close_connection=True
        with patch.object(a.Handler,"do_GET",oversized):
            with self.assertRaisesRegex(ValueError,"length"):a.verify_client(self.port,self.fixture["cases"][0]["target"])
        self.assertEqual(a.Handler.do_GET,original)
if __name__=="__main__":unittest.main()
