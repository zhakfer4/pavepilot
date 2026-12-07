import json
import threading
import unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from server import Handler

class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.base = "http://127.0.0.1:" + str(cls.server.server_port)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_dashboard(self):
        with urlopen(self.base + "/", timeout=3) as r:
            self.assertIn(b"PavePilot", r.read())

    def test_health(self):
        with urlopen(self.base + "/health", timeout=3) as r:
            self.assertEqual(json.load(r), {"status":"ok"})

    def test_inspections(self):
        with urlopen(self.base + "/api/inspections", timeout=3) as r:
            self.assertEqual(len(json.load(r)["records"]), 8)

    def test_valid_post(self):
        req = Request(self.base + "/api/ask", data=b'{"question":"Show P-103"}', headers={"Content-Type":"application/json"})
        with urlopen(req, timeout=3) as r:
            self.assertEqual(json.load(r)["tool"], "asset_lookup")

    def test_invalid_post(self):
        req = Request(self.base + "/api/ask", data=b'{"question":""}', headers={"Content-Type":"application/json"})
        with self.assertRaises(HTTPError) as ctx:
            urlopen(req, timeout=3)
        self.assertEqual(ctx.exception.code, 400)

    def test_not_found(self):
        with self.assertRaises(HTTPError) as ctx:
            urlopen(self.base + "/missing", timeout=3)
        self.assertEqual(ctx.exception.code, 404)
