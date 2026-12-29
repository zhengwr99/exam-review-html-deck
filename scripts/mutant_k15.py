# -*- coding: utf-8 -*-
"""断言灵敏度变异示例: 注入 CSS 变异 -> 跑 #test -> 期望恰好指定断言失败。
用法: python mutant_k15.py --html=<课件.html> --css=".figbox::before{bottom:-20px}" --expect=K15 [--out=<目录>]
原理: 写死常数的断言对变异不报(假保险); 读真实值的断言应恰好抓住变异。
判定: 失败集合 == {expect} 为 PASS; 失败集合不含 expect 为 FAIL(断言无效); 其它失败一并列出供排查。
"""
import json, os, subprocess, sys, tempfile, pathlib

def main():
    html = None; css = None; expect = None; out = None
    for a in sys.argv[1:]:
        if a.startswith('--html='): html = a.split('=', 1)[1]
        elif a.startswith('--css='): css = a.split('=', 1)[1]
        elif a.startswith('--expect='): expect = a.split('=', 1)[1]
        elif a.startswith('--out='): out = a.split('=', 1)[1]
    if not (html and css and expect): raise SystemExit(__doc__)
    html = pathlib.Path(html).resolve(); out = pathlib.Path(out or tempfile.mkdtemp(prefix='mutant_')); out.mkdir(parents=True, exist_ok=True)
    s = html.read_text(encoding='utf-8')
    mut = s.replace('</head>', '<style id="mutant">' + css + '</style></head>', 1)
    mp = out / ('mutant_' + html.name); mp.write_text(mut, encoding='utf-8')
    here = pathlib.Path(__file__).parent
    r = subprocess.run([sys.executable, str(here / 'run_report.py'), '--html=' + str(mp), '--out=' + str(out), '150'],
                       capture_output=True, text=True, timeout=240)
    print(r.stdout[-2500:])
    rp = out / '_last_report.json'
    if not rp.exists(): raise SystemExit('变异版自测未产出报告(超时重跑)')
    d = json.loads(rp.read_text(encoding='utf-8'))
    fails = [n for ok, n, ex in d['items'] if not ok]
    hit = [n for n in fails if expect in n]
    print('fails:', fails)
    if hit and len(fails) == len(hit):
        print('MUTANT PASS: 恰好', expect, '失败, 断言有效')
    elif hit:
        print('MUTANT PARTIAL: 抓住', expect, '但另有失败', [n for n in fails if n not in hit])
    else:
        print('MUTANT FAIL: 变异未被', expect, '抓住 -> 断言是假保险, 改读真实值')
        sys.exit(1)

if __name__ == '__main__': main()