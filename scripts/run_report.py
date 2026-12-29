# -*- coding: utf-8 -*-
"""无头跑课件内嵌 #test 自测并落报告 + SHA meta。
用法: python run_report.py --html=<课件.html> [超时秒=150] [--out=<目录>]
环境: BROWSER 可覆盖浏览器路径(默认自动找 Edge/Chrome)。
输出: <out>/_last_report.json, _last_report_meta.json, shots/附_自测.png
配方要点: 独立临时 profile + 硬超时 + 轮询 __testReport; 偶发超时重跑, 只信返回那次。
"""
import base64, json, os, socket, struct, subprocess, sys, tempfile, time, urllib.request, hashlib

def find_browser():
    env = os.environ.get("BROWSER")
    if env and os.path.exists(env): return env
    cands = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "/usr/bin/microsoft-edge", "/usr/bin/google-chrome", "/usr/bin/chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for c in cands:
        if os.path.exists(c): return c
    raise SystemExit("找不到浏览器, 设 BROWSER 环境变量")

class WS:
    def __init__(self, url):
        rest = url[5:]; hostport, path = rest.split("/", 1); host, port = hostport.split(":")
        self.s = socket.create_connection((host, int(port)), timeout=60)
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall(("GET /%s HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n" % (path, hostport, key)).encode())
        buf = b""
        while b"\r\n\r\n" not in buf: buf += self.s.recv(4096)
        self.buf = buf.split(b"\r\n\r\n", 1)[1]
    def send(self, txt):
        data = txt.encode("utf-8"); hdr = bytearray([0x81]); n = len(data)
        if n < 126: hdr.append(0x80 | n)
        elif n < 65536: hdr.append(0x80 | 126); hdr += struct.pack(">H", n)
        else: hdr.append(0x80 | 127); hdr += struct.pack(">Q", n)
        mask = os.urandom(4); hdr += mask
        self.s.sendall(bytes(hdr) + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))
    def _read(self, n):
        while len(self.buf) < n:
            chunk = self.s.recv(65536)
            if not chunk: raise EOFError
            self.buf += chunk
        d, self.buf = self.buf[:n], self.buf[n:]; return d
    def recv(self):
        b0, b1 = self._read(2); ln = b1 & 0x7f
        if ln == 126: ln = struct.unpack(">H", self._read(2))[0]
        elif ln == 127: ln = struct.unpack(">Q", self._read(8))[0]
        return self._read(ln).decode("utf-8", "ignore")

def main():
    html = os.environ.get("TEST_HTML"); out = os.getcwd(); total = 150
    for a in sys.argv[1:]:
        if a.startswith("--html="): html = a.split("=", 1)[1]
        elif a.startswith("--out="): out = a.split("=", 1)[1]
        elif not a.startswith("--"): total = int(a)
    if not html or not os.path.exists(html): raise SystemExit("需 --html=<存在的课件文件>")
    html = os.path.abspath(html); out = os.path.abspath(out); os.makedirs(out, exist_ok=True)
    _s = socket.socket(); _s.bind(('127.0.0.1', 0)); port = _s.getsockname()[1]; _s.close()
    ud = tempfile.mkdtemp(prefix="deck_test_")
    p = subprocess.Popen([find_browser(), "--headless=new", "--disable-gpu",
                          "--remote-debugging-port=%d" % port, "--user-data-dir=" + ud,
                          "--window-size=1920,1080", "file:///" + html.replace("\\", "/") + "#test"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2.5); ws_url = None
    for _ in range(30):
        try:
            j = json.loads(urllib.request.urlopen("http://127.0.0.1:%d/json" % port, timeout=3).read().decode())
            for t in j:
                if t.get("type") == "page": ws_url = t["webSocketDebuggerUrl"]; break
            if ws_url: break
        except Exception: time.sleep(0.5)
    if not ws_url:
        subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True)
        raise SystemExit("CDP 未就绪")
    ws = WS(ws_url); mid = [0]
    def ev(expr):
        mid[0] += 1; i = mid[0]
        ws.send(json.dumps({"id": i, "method": "Runtime.evaluate", "params": {"expression": expr, "returnByValue": True}}))
        while True:
            m = json.loads(ws.recv())
            if m.get("id") == i:
                r = m.get("result", {})
                if "exceptionDetails" in r: return "EXC:" + json.dumps(r["exceptionDetails"])[:500]
                return r.get("result", {}).get("value")
    t0 = time.time(); rep = None; lastp = ''
    while time.time() - t0 < total:
        time.sleep(2)
        rep = ev("window.__testReport ? JSON.stringify({p:window.__testReport.pass,f:window.__testReport.fail, items:window.__testReport.items.map(x=>[x.ok?1:0,x.n,x.extra])}) : ''")
        if isinstance(rep, str) and rep.startswith("EXC"): print(rep); break
        if rep: break
        pn = ev("(function(){var p=document.getElementById('testpanel'); return (p&&p.classList.contains('on')?p.innerText.slice(0,700):'')+' || uiErr='+(window.__uiErr||'')+' hash='+location.hash;})()")
        if pn and pn != lastp: print("[probe %ds] %s" % (time.time() - t0, pn)); lastp = pn
    if not rep:
        try: print("TIMEOUT probe:", ev("JSON.stringify({err:window.__uiErr, hash:location.hash})"))
        except Exception as e: print("TIMEOUT (page gone)", e)
        subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True)
        raise SystemExit("超时: 重跑一次; 仍超时查无限 rAF/预算")
    d = json.loads(rep)
    print("SELF-TEST: %d / %d (fail %d)  %.1fs" % (d["p"], d["p"] + d["f"], d["f"], time.time() - t0))
    for ok, n, ex in d["items"]:
        if not ok: print("  FAIL:", n, "|", str(ex)[:300])
    raw = open(html, "rb").read()
    meta = {"html": os.path.basename(html), "sha256_16": hashlib.sha256(raw).hexdigest()[:16].upper(),
            "bytes": len(raw), "pass": d["p"], "fail": d["f"], "when": time.strftime("%Y-%m-%d %H:%M:%S")}
    d["meta"] = meta
    open(os.path.join(out, "_last_report.json"), "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False))
    open(os.path.join(out, "_last_report_meta.json"), "w", encoding="utf-8").write(json.dumps(meta, ensure_ascii=False, indent=1))
    print("META", meta)
    try:
        mid[0] += 1; i = mid[0]
        ws.send(json.dumps({"id": i, "method": "Page.captureScreenshot", "params": {"format": "png"}}))
        while True:
            m = json.loads(ws.recv())
            if m.get("id") == i: data = m["result"]["data"]; break
        sd = os.path.join(out, "shots"); os.makedirs(sd, exist_ok=True)
        fp = os.path.join(sd, "附_自测.png"); open(fp, "wb").write(base64.b64decode(data))
        print("shot", fp, os.path.getsize(fp))
    except Exception as e: print("shot fail:", e)
    subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True)

if __name__ == "__main__": main()