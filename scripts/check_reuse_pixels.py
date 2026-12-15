#!/usr/bin/env python3
"""复用页逐像素核对：成品里的复用页，和它出处（历史期原页）比，允许修改区以外不应有变化。

用法：
  python3 check_reuse_pixels.py 配置.json

配置.json：
{
  "new_dir": "tmp/exp_final",              # 成品 Keynote 导出的页图目录（export as slide images，PNG）
  "tol": 24,                                # 单通道差值阈值（0-255），抗锯齿/压缩差异在此以内不算变化
  "cell": 40,                               # 变化区块统计网格（像素）
  "min_cells": 1,                           # 允许修改区外，变化网格数 ≥ 此值才报
  "pages": [
    {"page": 6, "src": "tmp/exp475/475.005.png",
     "allow": [[0, 60, 1920, 170], [150, 300, 1880, 820]],
     "note": "标题 + 图表区（换数据）"}
  ]
}
- page：成品页号（导出图按文件名排序后的第 N 张，含隐藏页需导出时 skipped slides:true）。
- src：出处页的导出 PNG（把来源期 .key 用同样方式导出，尺寸必须一致，通常 1920×1080）。
- allow：允许改动的矩形 [x0, y0, x1, y1]（像素，左上原点）。大纲点名要改的地方：标题、气泡、图表数据区、表格数值区、截图区。
  页码区不用写，脚本自动放行右下角页码（x≥1780, y≥1000）。

输出：每页「✅ 一致」或「⚠️ 允许区外有变化」+ 变化区块的外接矩形，退出码 1 表示有页需要处理。
装了 Pillow 时，额外把差异标红图存到 new_dir/../reuse_diff/。没装 Pillow 也能跑（内置 PNG 解码，较慢）。
"""
import json, os, struct, sys, zlib, glob

PAGE_NO_BOX = (1780, 1000, 1920, 1080)


def _read_png(path):
    """最小 PNG 解码：8 位、非隔行、灰度/RGB/RGBA/灰度+A。返回 (w, h, 每像素通道数, bytes 行列表)。"""
    with open(path, 'rb') as f:
        data = f.read()
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError(f'不是 PNG：{path}')
    pos, idat, w = 8, [], None
    while pos < len(data):
        ln, typ = struct.unpack('>I4s', data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + ln]
        if typ == b'IHDR':
            w, h, depth, ctype, _, _, interlace = struct.unpack('>IIBBBBB', chunk)
            if depth != 8 or interlace:
                raise ValueError(f'只支持 8 位非隔行 PNG：{path}（请装 Pillow）')
            ch = {0: 1, 2: 3, 4: 2, 6: 4}.get(ctype)
            if ch is None:
                raise ValueError(f'不支持的颜色类型 {ctype}：{path}（请装 Pillow）')
        elif typ == b'IDAT':
            idat.append(chunk)
        elif typ == b'IEND':
            break
        pos += 12 + ln
    raw = zlib.decompress(b''.join(idat))
    stride = w * ch
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(h):
        ft = raw[i]; line = bytearray(raw[i + 1:i + 1 + stride]); i += 1 + stride
        if ft == 1:
            for x in range(ch, stride):
                line[x] = (line[x] + line[x - ch]) & 255
        elif ft == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif ft == 3:
            for x in range(stride):
                a = line[x - ch] if x >= ch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif ft == 4:
            for x in range(stride):
                a = line[x - ch] if x >= ch else 0
                b = prev[x]; c = prev[x - ch] if x >= ch else 0
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        rows.append(bytes(line)); prev = line
    return w, h, ch, rows


def load(path):
    """返回 (w, h, get(x,y)->(r,g,b))；优先用 Pillow。"""
    try:
        from PIL import Image
        im = Image.open(path).convert('RGB')
        px = im.load()
        return im.width, im.height, (lambda x, y: px[x, y]), im
    except ImportError:
        w, h, ch, rows = _read_png(path)
        def get(x, y):
            o = x * ch; r = rows[y]
            if ch >= 3:
                return r[o], r[o + 1], r[o + 2]
            return r[o], r[o], r[o]
        return w, h, get, None


def inside(x, y, boxes):
    for x0, y0, x1, y1 in boxes:
        if x0 <= x < x1 and y0 <= y < y1:
            return True
    return False


def check_page(new_path, src_path, allow, tol, cell, step=2):
    wn, hn, gn, imn = load(new_path)
    ws, hs, gs, _ = load(src_path)
    if (wn, hn) != (ws, hs):
        return None, f'尺寸不一致：成品 {wn}×{hn}，出处 {ws}×{hs}（两边都用 Keynote 导出 PNG）', []
    boxes = [tuple(b) for b in allow] + [PAGE_NO_BOX]
    hit = set()
    for y in range(0, hn, step):
        for x in range(0, wn, step):
            if inside(x, y, boxes):
                continue
            a, b = gn(x, y), gs(x, y)
            if abs(a[0] - b[0]) > tol or abs(a[1] - b[1]) > tol or abs(a[2] - b[2]) > tol:
                hit.add((x // cell, y // cell))
    # 相邻网格合并成区块
    regions, seen = [], set()
    for c in sorted(hit):
        if c in seen:
            continue
        stack, xs, ys = [c], [], []
        seen.add(c)
        while stack:
            cx, cy = stack.pop(); xs.append(cx); ys.append(cy)
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                n = (cx + d[0], cy + d[1])
                if n in hit and n not in seen:
                    seen.add(n); stack.append(n)
        regions.append((min(xs) * cell, min(ys) * cell, (max(xs) + 1) * cell, (max(ys) + 1) * cell, len(xs)))
    return len(hit), '', regions


def save_diff(new_path, regions, out_path):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return False
    im = Image.open(new_path).convert('RGB')
    d = ImageDraw.Draw(im)
    for x0, y0, x1, y1, _ in regions:
        d.rectangle([x0, y0, x1, y1], outline='red', width=6)
    im.save(out_path)
    return True


def main():
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    cfg_path = sys.argv[1]
    cfg = json.load(open(cfg_path, encoding='utf-8'))
    base = os.path.dirname(os.path.abspath(cfg_path))
    rel = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    new_dir = rel(cfg['new_dir'])
    pngs = sorted(glob.glob(os.path.join(new_dir, '**', '*.png'), recursive=True))
    if not pngs:
        print(f'找不到成品页图：{new_dir}'); sys.exit(2)
    tol, cell, min_cells = cfg.get('tol', 24), cfg.get('cell', 40), cfg.get('min_cells', 1)
    diff_dir = os.path.join(os.path.dirname(new_dir.rstrip('/')), 'reuse_diff')
    bad = 0
    for idx, p in enumerate(cfg['pages'], 1):
        n = p['page']
        if n > len(pngs):
            print(f'P{n}: ⚠️ 成品只有 {len(pngs)} 张页图'); bad += 1; continue
        cnt, err, regions = check_page(pngs[n - 1], rel(p['src']), p.get('allow', []), tol, cell)
        label = f"P{n}（出处 {os.path.basename(p['src'])}{'，' + p['note'] if p.get('note') else ''}）"
        if err:
            print(f'{label}: ⚠️ {err}'); bad += 1; continue
        if cnt < min_cells:
            print(f'{label}: ✅ 允许区外一致'); continue
        bad += 1
        print(f'{label}: ⚠️ 允许区外有变化，{len(regions)} 处：')
        for x0, y0, x1, y1, k in sorted(regions, key=lambda r: -r[4])[:12]:
            print(f'    [{x0}, {y0}, {x1}, {y1}]  约 {k} 格')
        os.makedirs(diff_dir, exist_ok=True)
        out = os.path.join(diff_dir, f'P{n:02d}_{idx}_diff.png')
        if save_diff(pngs[n - 1], regions, out):
            print(f'    差异标红图：{out}')
    print(f'\n共 {len(cfg["pages"])} 页，需处理 {bad} 页。')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
