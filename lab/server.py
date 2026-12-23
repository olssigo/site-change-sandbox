"""HTTP servers: one port per site, plus the console.

Standard library only. Each server runs in its own thread; they share the clock
and the per-page request counters.
"""

from __future__ import annotations

import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable, Optional

from .clock import Clock
from .config import Config
from .console import Console
from .engine import Lab, Response


class Counters:
    """Request numbers per (site, path), so each request can get its own variant."""

    def __init__(self) -> None:
        self._n: dict = {}
        self._lock = threading.Lock()

    def next(self, key: tuple) -> int:
        with self._lock:
            n = self._n.get(key, 0)
            self._n[key] = n + 1
            return n

    def reset(self) -> None:
        with self._lock:
            self._n.clear()


def _handler(respond: Callable[[str, str, dict, bytes], Response]) -> type:
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        server_version = "lab/1"

        def _answer(self, method: str, send_body: bool = True) -> None:
            url = urllib.parse.urlsplit(self.path)
            query = dict(urllib.parse.parse_qsl(url.query, keep_blank_values=True))
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length) if length else b""
            res = respond(method, url.path or "/", query, body)
            self.send_response(res.status)
            for key, value in res.headers.items():
                self.send_header(key, value)
            self.send_header("Content-Length", str(len(res.body)))
            self.end_headers()
            if send_body:
                self.wfile.write(res.body)

        def do_GET(self) -> None:  # noqa: N802 (http.server naming)
            self._answer("GET")

        def do_HEAD(self) -> None:  # noqa: N802
            self._answer("GET", send_body=False)

        def do_POST(self) -> None:  # noqa: N802
            self._answer("POST")

        def log_message(self, format: str, *args: object) -> None:  # noqa: A002
            pass

    return Handler


class LabServer:
    """Runs the eleven sites and the console. Ports of 0 pick free ports (for tests)."""

    def __init__(self, config: Config, lab: Optional[Lab] = None, clock: Optional[Clock] = None) -> None:
        self.config = config
        self.lab = lab or Lab(config)
        self.clock = clock or Clock(config.last_step)
        self.counters = Counters()
        self.console = Console(self.lab, self.clock, self.counters, site_base=self.url)
        self._servers: dict = {}
        self._threads: list = []

    def site_respond(self, site: str) -> Callable:
        def respond(method: str, path: str, query: dict, body: bytes) -> Response:
            if method != "GET":
                return Response(405, {"Content-Type": "text/plain; charset=utf-8", "Allow": "GET, HEAD"}, b"GET only\n")
            return self.lab.get(site, path, query, self.counters.next((site, path)), self.clock.step())

        return respond

    def console_respond(self, method: str, path: str, query: dict, body: bytes) -> Response:
        return self.console.respond(method, path, query, body)

    def start(self) -> None:
        for name, port in self.config.site_ports.items():
            self._serve(name, port, self.site_respond(name))
        self._serve("console", self.config.console_port, self.console_respond)

    def _serve(self, name: str, port: int, respond: Callable) -> None:
        httpd = ThreadingHTTPServer((self.config.host, port), _handler(respond))
        httpd.daemon_threads = True
        self._servers[name] = httpd
        thread = threading.Thread(target=httpd.serve_forever, name=f"lab-{name}", daemon=True)
        thread.start()
        self._threads.append(thread)

    def url(self, name: str) -> str:
        host, port = self._servers[name].server_address[:2]
        return f"http://{host}:{port}"

    @property
    def site_urls(self) -> dict:
        return {name: self.url(name) for name in self.config.site_ports}

    @property
    def console_url(self) -> str:
        return self.url("console")

    def stop(self) -> None:
        for httpd in self._servers.values():
            httpd.shutdown()
            httpd.server_close()
        self._servers.clear()
