"""比较两次 Keynote 整册导出的页图。命令行参数为旧目录、新目录、验收配置 JSON。
配置 {"pages": 3, "changed": [2], "samples": [[2,"主柱","#F17640",[[350,500]]]]}
只用于页序相同的修订。坐标按实际导出的像素填写，取色点应在纯色内部。
"""
import io
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageCms, ImageColor, ImageChops, ImageStat

def files(folder):
    pages = {}
    for path in Path(folder).rglob('*.png'):
        match = re.search(r'\.(\d+)\.png$', path.name)
        if match:
            n = int(match.group(1))
            if n in pages:
                raise ValueError(f'P{n} 存在多份导出，请指定单次导出目录')
            pages[n] = path
    return pages

def srgb(path):
    with Image.open(path) as im:
        profile = im.info.get('icc_profile')
        rgb = im.convert('RGB')
        if profile:
            return ImageCms.profileToProfile(rgb, ImageCms.ImageCmsProfile(io.BytesIO(profile)), ImageCms.createProfile('sRGB'))
        return rgb

def main(before, after, specification):
    spec = json.loads(Path(specification).read_text(encoding='utf-8'))
    old, new = files(before), files(after)
    if not old or set(old) != set(new) or set(new) != set(range(1, spec['pages']+1)):
        raise ValueError('两次导出均须完整且页码连续')
    changed = set()
    errors = []
    for n in sorted(new):
        a, b = srgb(old[n]), srgb(new[n])
        if a.size != b.size or ImageChops.difference(a,b).getbbox():
            changed.add(n)
    print('实际改动页', sorted(changed))
    if changed != set(spec['changed']):
        errors.append('与计划不符，逐页复查遗漏和误改')
    for n, label, color, points in spec.get('samples', []):
        im = srgb(new[n])
        target = ImageColor.getrgb(color)
        if not points:
            raise ValueError('不得留空取色点')
        for x,y in points:
            if not (2 <= x < im.width-2 and 2 <= y < im.height-2):
                raise ValueError('取色点超界')
            value = ImageStat.Stat(im.crop((x-2,y-2,x+3,y+3))).median
            ok = max(abs(i-j) for i,j in zip(value,target)) <= spec.get('tolerance',6)
            print(f'P{n} {label} ({x},{y}) 应为 {color} 实测 {value}', '通过' if ok else '不符')
            if not ok:
                errors.append(f'P{n} {label} ({x},{y})')
    if errors:
        sys.exit('检查未通过：' + '、'.join(errors))
    print('页面范围及指定取色点通过。仍需检查表格、类目、图例和文字。')

if __name__ == '__main__':
    main(*sys.argv[1:])
