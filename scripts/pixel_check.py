# -*- coding: utf-8 -*-
"""PIL 像素测量: 独立复核装帧硬口径(不依赖页面自述)。
用法: python pixel_check.py <png> [--points x,y ...] [--gold-row] [--ink-box x0,y0,x1,y1]
默认检查(1920x1080 课件静帧):
  - 顶栏底色 (960,20) 应为纸色 #fbf7ef 系
  - 进度线: 扫 x=960 列 y in [40,60] 找纸面金 #96620a 行, 输出 y 与该行金色跨度(宽应=1920*cur/(N-1))
  - 徽章: (72..112, 4..44) 区域深青 #0e5a54 像素数>0
  - 页码: 右下 (1700..1848, 1020..1070) 墨/金 ink 像素 bbox
--points 采样任意点; --ink-box 输出区域内非纸色 ink 的 bbox(量文字墨底与线间距)。
"""
import sys
from PIL import Image

PAPER = (251, 247, 239); GOLD = (150, 98, 10); TEAL = (14, 90, 84)
def near(c, t, tol=28): return all(abs(c[i] - t[i]) <= tol for i in range(3))

def main():
    args = sys.argv[1:]
    if not args: raise SystemExit(__doc__)
    im = Image.open(args[0]).convert('RGB'); W, H = im.size; px = im.load()
    print('size', W, H)
    pts = []; gold_row = '--gold-row' in args; inkbox = None
    for i, a in enumerate(args):
        if a == '--points': pts += [tuple(map(int, v.split(','))) for v in args[i + 1:] if ',' in v and not v.startswith('--')]
        if a == '--ink-box': inkbox = tuple(map(int, args[i + 1].split(',')))
    if not pts: pts = [(960, 20), (40, 24), (1800, 1040)]
    for x, y in pts: print('point', (x, y), px[x, y])
    if gold_row or True:
        hits = [y for y in range(36, 64) if near(px[960, y], GOLD, 40)]
        if hits:
            y = hits[0]; xs = [x for x in range(W) if near(px[x, y], GOLD, 40)]
            print('progress line y=', y, 'x-span=', (min(xs), max(xs)), 'width=', max(xs) - min(xs) + 1)
        else: print('progress line: 未找到金色行(封面 cur=0 宽 0 属正常)')
    teal = sum(1 for y in range(4, 44) for x in range(72, 112) if near(px[x, y], TEAL, 30))
    print('badge teal px=', teal, '(>0 即徽章在位)')
    if inkbox is None: inkbox = (1650, 1010, 1848, 1074)
    x0, y0, x1, y1 = inkbox
    xs = []; ys = []
    for y in range(y0, y1):
        for x in range(x0, x1):
            if not near(px[x, y], PAPER, 24): xs.append(x); ys.append(y)
    if xs: print('ink bbox', (min(xs), min(ys), max(xs), max(ys)))
    else: print('ink bbox: 空')

if __name__ == '__main__': main()