"""自查多行文字是否两端对齐（494 期用户指出 P6/P7/P8 气泡、P16、P19 没两端对齐）。
原理：两端对齐时，段落中非末行的文字右缘应贴近文本框右缘（差 ≤ 约 10px，行尾是全角标点时标点右半是空白，可放宽到 ~30px）。
用法：python3 check_justify.py 导出页图目录 成品文档名.key
先用 AppleScript 找出所有多行文本框（高度 > 1.9×字号），在页图上量每行右缘，打印「未对齐」的框；用 gui 菜单 格式▸文本▸两端对齐 修。"""
import sys, glob, subprocess
import numpy as np
from PIL import Image
D, doc = sys.argv[1], sys.argv[2]
scr = f'''tell application "Keynote Creator Studio"
set d to document "{doc}"
set out to ""
repeat with n from 2 to count of slides of d
repeat with t in text items of slide n of d
try
set sz to size of object text of t
if (height of t) > sz * 1.9 and (width of t) > 300 and (height of t) < 700 and sz < 60 then
set p to position of t
set out to out & n & "|" & (item 1 of p) & "|" & (item 2 of p) & "|" & (width of t) & "|" & (height of t) & linefeed
end if
end try
end repeat
end repeat
out
end tell'''
rows = subprocess.run(['osascript', '-e', scr], capture_output=True, text=True).stdout.split()
for r in rows:
    n, x, y, w, h = map(int, r.split('|'))
    f = glob.glob(f'{D}/*.{n:03d}.png')
    if not f: continue
    a = np.array(Image.open(f[0]).convert('L')).astype(int)[max(y,0):y + h, max(x,0):x + w]
    ink = a < 110; rr = ink.any(1); lines = []; s = None
    for i, v in enumerate(rr):
        if v and s is None: s = i
        if not v and s is not None:
            if i - s > 8: lines.append((s, i))
            s = None
    if s is not None: lines.append((s, len(rr)))
    rights = [x + int(np.nonzero(ink[a0:b0].any(0))[0].max()) for a0, b0 in lines]
    gaps = [x + w - r for r in rights[:-1]]
    bad = [g for g in gaps if 12 < g < 300]
    print(f'P{n} 框({x},{y},{w}x{h}) 各行右缘{rights} {"⚠ 可能未两端对齐" if bad else "ok"}')
