#!/usr/bin/env python3
from __future__ import annotations

import json
import logging
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict
from urllib.parse import urlparse

from uv27_oop_engine import StoryEngine

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")
logger = logging.getLogger(__name__)

engine = StoryEngine()


class ApiHandler(BaseHTTPRequestHandler):

    def do_OPTIONS(self) -> None:
        self._send_json({})

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/story/state":
            self._send_json(engine.to_state())
            return
        self._send_json({"error": "Not found"}, status=404)

    def do_POST(self) -> None:
        global engine

        path = urlparse(self.path).path
        try:
            body = self._read_body()

            if path == "/api/story/start":
                engine = StoryEngine()
                self._send_json(engine.start())
                return
            if path == "/api/story/choose":
                self._send_json(engine.choose(str(body.get("choiceId", ""))))
                return
            if path == "/api/story/advance":
                self._send_json(engine.advance())
                return
            if path == "/api/story/select-region":
                self._send_json(engine.select_region(str(body.get("regionId", ""))))
                return
            self._send_json({"error": "Not found"}, status=404)

        except ValueError as exc:
            self._send_json({"error": str(exc)}, status=400)

    def log_message(self, format: str, *args: object) -> None:
        pass  # BaseHTTPRequestHandler 기본 출력을 억제한다

    def _read_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"요청 본문이 올바른 JSON이 아닙니다: {exc}") from exc

    def _send_json(self, data: Dict[str, Any], status: int = 200) -> None:
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(payload)


def run() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 8000), ApiHandler)
    logger.info("UV-27 Python OOP API listening on http://127.0.0.1:8000")
    server.serve_forever()


if __name__ == "__main__":
    run()
