#!/usr/bin/env python3
"""Local Meta Ads Insights API mock; uses only the Python standard library."""

from __future__ import annotations

import hmac
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
RESPONSE_FILE = ROOT / "meta_ads_response.json"
GRAPH_API_VERSION = os.environ.get("META_GRAPH_API_VERSION", "v27.0")
ACCESS_TOKEN = os.environ.get("META_ADS_ACCESS_TOKEN", "dev-meta-token")
HOST = os.environ.get("META_MOCK_HOST", "127.0.0.1")
PORT = int(os.environ.get("META_MOCK_PORT", "8001"))
INSIGHTS_PATH = re.compile(r"^/(?:v\d+\.\d+/)?act_\d+/insights/?$")


class MetaAdsMockHandler(BaseHTTPRequestHandler):
    server_version = "MetaAdsInsightsMock/1.0"

    def _send_json(self, status: int, payload: object) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Meta-API-Version", GRAPH_API_VERSION)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urlsplit(self.path)

        if parsed.path == "/health":
            self._send_json(200, {"ok": True, "service": "meta-ads-insights-mock"})
            return

        if not INSIGHTS_PATH.fullmatch(parsed.path):
            self._send_json(404, {"error": {"message": "Unknown Meta Ads mock endpoint"}})
            return

        authorization = self.headers.get("Authorization", "")
        scheme, separator, supplied_token = authorization.partition(" ")
        if (
            not separator
            or scheme.lower() != "bearer"
            or not hmac.compare_digest(supplied_token.strip(), ACCESS_TOKEN)
        ):
            self._send_json(
                401,
                {"error": {"message": "Invalid or missing bearer access token", "type": "OAuthException", "code": 190}},
            )
            return

        try:
            with RESPONSE_FILE.open("r", encoding="utf-8") as response_file:
                payload = json.load(response_file)
            if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
                raise ValueError('meta_ads_response.json must be an object with a "data" array')
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            self._send_json(500, {"error": {"message": f"Could not load meta_ads_response.json: {exc}"}})
            return

        self._send_json(200, payload)

    def log_message(self, fmt: str, *args: object) -> None:
        # Access tokens are read from the Authorization header, not logged.
        print(f"{self.address_string()} - {fmt % args}")


if __name__ == "__main__":
    print(f"Meta Ads Insights mock listening at http://{HOST}:{PORT}")
    print(f"Request path: /{GRAPH_API_VERSION}/act_123456789/insights")
    print("Use the development token 'dev-meta-token' unless META_ADS_ACCESS_TOKEN is set.")
    ThreadingHTTPServer((HOST, PORT), MetaAdsMockHandler).serve_forever()