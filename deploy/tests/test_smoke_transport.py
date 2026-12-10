"""Exercise the smoke client's HTTP boundary; no models or patient data required.

This verifies transport behavior, not the gateway middleware or model inference.
Run: python -m unittest discover -s deploy/tests -v
"""
import json
import secrets
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from deploy.smoke_test import _Client, wait_for_health


class SmokeTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.token = secrets.token_hex(32)
        cls.requests = []

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def respond(self, upload=False):
                length = int(self.headers.get("Content-Length", "0"))
                payload = self.rfile.read(length) if length else b""
                cls.requests.append((self.path, dict(self.headers), payload))
                public = self.path == "/v1/health"
                authorized = (self.headers.get("x-aura-token") == cls.token
                              and self.headers.get("x-aura-user") == "smoke-test")
                status = 200 if public or authorized else 401
                body = json.dumps({"case_id": "transport-test"} if upload else
                                  {"status": "ok"} if status == 200 else
                                  {"error": "unauthenticated"}).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                self.respond()

            def do_POST(self):
                self.respond(upload=True)

        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def setUp(self):
        self.client = _Client(self.base, token=self.token)

    def test_authenticated_get_sends_token_and_principal(self):
        code, body, _ = self.client.get("/v1/engines")
        self.assertEqual(code, 200)
        self.assertEqual(body, {"status": "ok"})

    def test_unauthenticated_get_omits_credentials(self):
        code, _, _ = self.client.get("/v1/cases", authenticated=False)
        self.assertEqual(code, 401)
        headers = {k.lower(): v for k, v in self.requests[-1][1].items()}
        self.assertNotIn("x-aura-token", headers)
        self.assertNotIn("x-aura-user", headers)

    def test_incorrect_token_is_reported_as_http_error(self):
        client = _Client(self.base, token="incorrect-test-token")
        code, body, _ = client.get("/v1/model-card")
        self.assertEqual(code, 401)
        self.assertEqual(body["error"], "unauthenticated")

    def test_authenticated_upload_preserves_file_bytes(self):
        with tempfile.TemporaryDirectory() as td:
            sample = Path(td) / "sample.jpg"
            sample.write_bytes(b"transport-fixture-not-a-radiograph")
            code, body, _ = self.client.post_file("/v1/studies/upload", sample)
        self.assertEqual(code, 200)
        self.assertEqual(body["case_id"], "transport-test")
        payload = self.requests[-1][2]
        self.assertIn(b'transport-fixture-not-a-radiograph', payload)
        self.assertIn(b'filename="sample.jpg"', payload)

    def test_unauthenticated_upload_omits_credentials(self):
        with tempfile.TemporaryDirectory() as td:
            sample = Path(td) / "sample.jpg"
            sample.write_bytes(b"transport-fixture")
            code, _, _ = self.client.post_file("/v1/studies/upload", sample,
                                               authenticated=False)
        self.assertEqual(code, 401)
        headers = {k.lower(): v for k, v in self.requests[-1][1].items()}
        self.assertNotIn("x-aura-token", headers)

    def test_health_poll_needs_no_credentials(self):
        self.assertTrue(wait_for_health(self.base, timeout=2))


if __name__ == "__main__":
    unittest.main()
