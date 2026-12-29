# -*- coding: utf-8 -*-
"""全态确定性静帧截图。
用法: python shot_still.py --html=<课件.html> --out=<目录> [索引...] [--count=N] [--budget=6000]
索引为 0 基(#s=N); 不给索引且给 --count 则截 0..N-1; 都不给则从 #meta 读屏数。
每态独立进程+独立临时 profile; --force-prefers-reduced-motion + still=1 保终帧确定。
封面中途帧验证: 索引后加 ct 参数不支持, 直接用 --hash='#s=0&ct=1800&still=1' --name=cover_ct1800。
"""
import json, os, re, subprocess, sys, tempfile, pathlib

def find_browser():
    env = os.environ.get("BROWSER")
    if env and os.path.exists(env): return env
    for c in [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              "/usr/bin/microsoft-edge", "/usr/bin/google-chrome",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]:
        if os.path.exists(c): return c
    raise SystemExit("找不到浏览器, 设 BROWSER")

def shot(browser, url, out, budget, w=1920, h=1080):
    ud = tempfile.mkdtemp(prefix="deck_shot_")
    cmd = [browser, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
           '--force-prefers-reduced-motion', f'--window-size={w},{h}', f'--user-data-dir={ud}',
           f'--virtual-time-budget={budget}', f'--screenshot={out}', url]
    r = subprocess.run(cmd, capture_output=True, timeout=90)
    return r.returncode

def main():
    html = None; out = None; budget = 6000; idx = []; count = None; hashq = None; name = None
    for a in sys.argv[1:]:
        if a.startswith('--html='): html = a.split('=', 1)[1]
        elif a.startswith('--out='): out = a.split('=', 1)[1]
        elif a.startswith('--budget='): budget = int(a.split('=', 1)[1])
        elif a.startswith('--count='): count = int(a.split('=', 1)[1])
        elif a.startswith('--hash='): hashq = a.split('=', 1)[1]
        elif a.startswith('--name='): name = a.split('=', 1)[1]
        else: idx.append(int(a))
    if not html or not os.path.exists(html): raise SystemExit("需 --html=<存在的课件文件>")
    html = pathlib.Path(html).resolve(); out = pathlib.Path(out or (html.parent / 'shots_still')).resolve(); out.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    if hashq:
        fp = out / ((name or 'custom') + '.png')
        shot(browser, html.as_uri() + hashq, str(fp), budget)
        print(name or 'custom', fp.stat().st_size if fp.exists() else 'MISSING'); return
    if not idx:
        if count is None:
            s = html.read_text(encoding='utf-8')
            m = re.search(r'<script[^>]*id="meta"[^>]*>(.*?)</script>', s, re.S)
            count = len(json.loads(m.group(1))) if m else 1
        idx = list(range(count))
    for i in idx:
        fp = out / f's{i:02d}.png'
        shot(browser, html.as_uri() + f'#s={i}&still=1', str(fp), budget)
        print(i, fp.stat().st_size if fp.exists() else 'MISSING', flush=True)

if __name__ == '__main__': main()