"""A small Chrome DevTools Protocol client (standard library only) for the render check and screenshots.

One headless browser is started per command and kept for every page it opens; each page gets its own
browser context (fresh storage, like a new profile) and an exact viewport (Emulation.setDeviceMetricsOverride),
so nothing depends on window chrome or on a virtual-time budget: a caller waits for a marker the page sets
itself. The connection is a plain WebSocket to 127.0.0.1 (the port the browser picks and writes to
DevToolsActivePort in its profile folder); no other network access.
"""
from __future__ import annotations

import base64
import json
import os
import shutil
import socket
import struct
import subprocess
import tempfile
import time
from pathlib import Path


class CDPError(RuntimeError):
    """The browser could not be started or driven; callers fall back to the --dump-dom path."""


class _WebSocket:
    def __init__(self, host: str, port: int, path: str, timeout: float = 30.0):
        self.sock = socket.create_connection((host, port), timeout=timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
               f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.sock.sendall(req.encode())
        head = b""
        while b"\r\n\r\n" not in head:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise CDPError("the browser closed the DevTools connection")
            head += chunk
        if b" 101 " not in head.split(b"\r\n", 1)[0]:
            raise CDPError("the browser refused the DevTools connection")
        self.buf = head.split(b"\r\n\r\n", 1)[1]

    def _read(self, n: int) -> bytes:
        while len(self.buf) < n:
            chunk = self.sock.recv(max(65536, n - len(self.buf)))
            if not chunk:
                raise CDPError("the DevTools connection closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def send(self, text: str) -> None:
        data = text.encode("utf-8")
        head = bytes([0x81])
        n = len(data)
        if n < 126:
            head += bytes([0x80 | n])
        elif n < 65536:
            head += bytes([0x80 | 126]) + struct.pack(">H", n)
        else:
            head += bytes([0x80 | 127]) + struct.pack(">Q", n)
        mask = os.urandom(4)
        self.sock.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def recv(self) -> str:
        parts = []
        while True:
            b0, b1 = self._read(2)
            op, n = b0 & 0x0F, b1 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._read(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._read(8))[0]
            if b1 & 0x80:
                mask = self._read(4)
                payload = bytes(b ^ mask[i % 4] for i, b in enumerate(self._read(n)))
            else:
                payload = self._read(n)
            if op == 0x8:
                raise CDPError("the browser closed the DevTools connection")
            if op == 0x9:  # ping
                continue
            parts.append(payload)
            if b0 & 0x80:
                return b"".join(parts).decode("utf-8", errors="replace")

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass


class Browser:
    """One headless browser for the life of a command. Use as a context manager."""

    def __init__(self, path: str, start_timeout: float = 45.0):
        self.prof = tempfile.mkdtemp(prefix="als-cdp-")
        cmd = [path, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
               "--disable-extensions", "--hide-scrollbars", "--mute-audio", f"--user-data-dir={self.prof}",
               "--remote-debugging-port=0", "about:blank"]
        try:
            self.proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError as exc:
            shutil.rmtree(self.prof, ignore_errors=True)
            raise CDPError(f"the browser did not start ({exc})") from exc
        port_file = Path(self.prof) / "DevToolsActivePort"
        t0 = time.time()
        while True:
            try:
                lines = port_file.read_text(encoding="utf-8").split()
                if len(lines) >= 2:
                    port, path_ = int(lines[0]), lines[1]
                    break
            except (OSError, ValueError):
                pass
            if self.proc.poll() is not None or time.time() - t0 > start_timeout:
                self.close()
                raise CDPError("the browser did not open its DevTools port")
            time.sleep(0.05)
        try:
            self.ws = _WebSocket("127.0.0.1", port, path_)
        except (OSError, CDPError) as exc:
            self.close()
            raise CDPError(f"no DevTools connection ({exc})") from exc
        self.next_id = 0

    def __enter__(self) -> "Browser":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def call(self, method: str, params: dict | None = None, session: str | None = None, timeout: float = 60.0) -> dict:
        self.next_id += 1
        mid = self.next_id
        msg = {"id": mid, "method": method, "params": params or {}}
        if session:
            msg["sessionId"] = session
        self.ws.send(json.dumps(msg))
        self.ws.sock.settimeout(timeout)
        while True:
            try:
                data = json.loads(self.ws.recv())
            except socket.timeout as exc:
                raise CDPError(f"{method}: no answer in {timeout:.0f} s") from exc
            if data.get("id") == mid:
                if "error" in data:
                    raise CDPError(f"{method}: {data['error'].get('message')}")
                return data.get("result") or {}

    def page(self, width: int, height: int) -> "Page":
        ctx = self.call("Target.createBrowserContext")["browserContextId"]
        tid = self.call("Target.createTarget", {"url": "about:blank", "browserContextId": ctx})["targetId"]
        sid = self.call("Target.attachToTarget", {"targetId": tid, "flatten": True})["sessionId"]
        p = Page(self, ctx, tid, sid)
        p.size(width, height)
        return p

    def close(self) -> None:
        ws = getattr(self, "ws", None)
        if ws:
            try:
                self.call("Browser.close", timeout=5)
            except (CDPError, OSError):
                pass
            ws.close()
        proc = getattr(self, "proc", None)
        if proc and proc.poll() is None:
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
        # the profile can stay locked for a moment after the browser exits
        for _ in range(20):
            shutil.rmtree(self.prof, ignore_errors=True)
            if not os.path.exists(self.prof):
                break
            time.sleep(0.1)


class Page:
    def __init__(self, browser: Browser, ctx: str, tid: str, sid: str):
        self.b, self.ctx, self.tid, self.sid = browser, ctx, tid, sid

    def call(self, method: str, params: dict | None = None, timeout: float = 60.0) -> dict:
        return self.b.call(method, params, self.sid, timeout)

    def size(self, width: int, height: int) -> None:
        self.call("Emulation.setDeviceMetricsOverride",
                  {"width": int(width), "height": int(height), "deviceScaleFactor": 1, "mobile": False})

    def goto(self, url: str) -> None:
        self.call("Page.navigate", {"url": url})

    def eval(self, expr: str, timeout: float = 30.0):
        res = self.call("Runtime.evaluate", {"expression": expr, "returnByValue": True}, timeout)
        if "exceptionDetails" in res:
            return None
        return (res.get("result") or {}).get("value")

    def wait_for(self, expr: str, timeout: float = 120.0, every: float = 0.1):
        """Poll a JavaScript expression until it returns a truthy value; None on timeout."""
        t0 = time.time()
        while time.time() - t0 < timeout:
            v = self.eval(expr)
            if v:
                return v
            time.sleep(every)
        return None

    def screenshot(self, png: Path) -> None:
        data = self.call("Page.captureScreenshot", {"format": "png", "fromSurface": True}, timeout=90)["data"]
        Path(png).write_bytes(base64.b64decode(data))

    def close(self) -> None:
        for m, p in (("Target.closeTarget", {"targetId": self.tid}),
                     ("Target.disposeBrowserContext", {"browserContextId": self.ctx})):
            try:
                self.b.call(m, p, timeout=10)
            except CDPError:
                pass
