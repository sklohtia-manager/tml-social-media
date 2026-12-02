"""Minimal headless-Chrome driver over --remote-debugging-pipe (standard library only).

Replaces Playwright so no new packages or browser downloads are needed: it uses the installed Google Chrome with a
throw-away profile (never the founder's own profile) and blocks every host except 127.0.0.1.
"""
import json
import os
import shutil
import subprocess
import tempfile
import time

CHROME = os.environ.get("CHROME") or next((p for p in (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium", "/usr/bin/chromium-browser", "/snap/bin/chromium") if os.path.exists(p)), "google-chrome")


class Page:
    def __init__(self, url, init_scripts, ready="window.__ready === true", timeout=90, size=(1400, 1000)):
        self.profile = tempfile.mkdtemp(prefix="tml-chrome-")
        to_r, to_w = os.pipe()
        from_r, from_w = os.pipe()

        def wire():  # Chrome reads commands on fd 3 and writes replies on fd 4
            a, b = os.dup(to_r), os.dup(from_w)
            os.dup2(a, 3)
            os.dup2(b, 4)

        self.proc = subprocess.Popen(
            [CHROME, "--headless=new", "--remote-debugging-pipe", f"--user-data-dir={self.profile}",
             "--no-first-run", "--no-default-browser-check", "--disable-background-networking",
             "--disable-component-update", "--disable-sync", "--force-color-profile=srgb",
             "--disable-background-timer-throttling", "--disable-renderer-backgrounding",
             "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1", "about:blank"],
            preexec_fn=wire, close_fds=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.close(to_r)
        os.close(from_w)
        self.w, self.r = to_w, from_r
        self.buf, self.n, self.session, self.errors = b"", 0, None, []
        target = self._send("Target.createTarget", {"url": "about:blank"})["targetId"]
        self.session = self._send("Target.attachToTarget", {"targetId": target, "flatten": True})["sessionId"]
        self._send("Runtime.enable")
        self._send("Page.enable")
        self._send("Emulation.setDeviceMetricsOverride",
                   {"width": size[0], "height": size[1], "deviceScaleFactor": 1, "mobile": False})
        for src in init_scripts:
            self._send("Page.addScriptToEvaluateOnNewDocument", {"source": src})
        self._send("Page.navigate", {"url": url})
        end = time.time() + timeout
        while True:
            try:
                if self.evaluate(ready):
                    break
            except RuntimeError:
                pass
            if time.time() > end:
                self.close()
                raise RuntimeError("page did not finish loading: " + "\n".join(self.errors[-10:]))
            time.sleep(0.1)

    def _read(self):
        while b"\0" not in self.buf:
            chunk = os.read(self.r, 1 << 20)
            if not chunk:
                raise RuntimeError("Chrome closed the connection")
            self.buf += chunk
        msg, self.buf = self.buf.split(b"\0", 1)
        return json.loads(msg)

    def _send(self, method, params=None):
        self.n += 1
        msg = {"id": self.n, "method": method, "params": params or {}}
        if self.session:
            msg["sessionId"] = self.session
        data = json.dumps(msg).encode() + b"\0"
        while data:
            data = data[os.write(self.w, data):]
        while True:
            m = self._read()
            if m.get("id") == self.n:
                if "error" in m:
                    raise RuntimeError(m["error"]["message"])
                return m["result"]
            if m.get("method") == "Runtime.exceptionThrown":
                d = m["params"]["exceptionDetails"]
                self.errors.append(d.get("exception", {}).get("description") or d["text"])
            elif m.get("method") == "Runtime.consoleAPICalled" and m["params"]["type"] == "error":
                self.errors.append("console: " + " ".join(str(a.get("value", a.get("description"))) for a in m["params"]["args"]))

    def evaluate(self, expr, arg=None):
        if arg is not None:
            expr = f"({expr})({json.dumps(arg)})"
        res = self._send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
        if "exceptionDetails" in res:
            d = res["exceptionDetails"]
            raise RuntimeError(d.get("exception", {}).get("description") or d["text"])
        return res["result"].get("value")

    def close(self):
        self.proc.kill()
        self.proc.wait()
        for fd in (self.w, self.r):
            try:
                os.close(fd)
            except OSError:
                pass
        shutil.rmtree(self.profile, ignore_errors=True)
