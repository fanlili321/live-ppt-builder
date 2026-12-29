# 按486期星级图原图样式，用工具箱 star global 数据重画（保留原图标题/图例/注释/坐标轴文字，只重画曲线区、星星、当前星级和截止日期）
import json,datetime as dt,sys
from PIL import Image,ImageDraw,ImageFont
# 用法：python3 global_star_png.py 星级.json 截止日(YYYY-MM-DD) 输出.png
# 星级.json 用 dbms_api.py star global 起始日 截止日 --out 取
from pathlib import Path
SRC,END_DISPLAY,OUT=sys.argv[1:4]
BASE=Path(__file__).resolve().parent.parent/'assets'/'全球指数星级_底图_486期.png'
S=1.52
im=Image.open(BASE).convert('RGB'); W,H=im.size
d=ImageDraw.Draw(im)
pf='/System/Library/AssetsV2/com_apple_MobileAsset_Font8/86ba2c91f017a3749571a82f2c6d890ac7ffb2fb.asset/AssetData/PingFang.ttc'
def font(sz,bold=False):
  for i in range(30):
    try:
      f=ImageFont.truetype(pf,sz,index=i); n=f.getname()
      if n[0]=='PingFang SC' and n[1]==('Semibold' if bold else 'Regular'): return f
    except Exception: break
  raise SystemExit('no font')
rows=sorted(json.load(open(SRC))['data'],key=lambda x:x['tradeDate'])
rows=[r for r in rows if (r.get('displayDate') or r['tradeDate'])<=END_DISPLAY]
pts=[(dt.date.fromisoformat(r.get('displayDate') or r['tradeDate']),r['starRating'],r['indexPrice']) for r in rows]
last=pts[-1]; print('末点',last, '首点',pts[0][0])
# 1) 清曲线区（保留左右坐标轴文字）
x0,x1=int(205*S),int(1785*S); y0,y1=int(395*S),int(1168*S)
d.rectangle([x0,y0,x1,y1],fill='white')
X0,X1=210*S,1775*S; Y1,Y5=1150*S,440*S
for lv in [1,2,3,4,5]:
  y=Y1+(lv-1)*(Y5-Y1)/4; x=X0
  while x<X1: d.line([(x,y),(min(x+14*S,X1),y)],fill='#DCDCDC',width=int(2*S)); x+=22*S
t0,t1=pts[0][0],pts[-1][0]; span=(t1-t0).days
fx=lambda t:X0+(t-t0).days/span*(X1-X0)
fs=lambda v:Y1+(v-1)*(Y5-Y1)/4
fi=lambda p:Y1+p/6000*(Y5-Y1)
lw=int(4.2*S)
d.line([(fx(t),fi(p)) for t,_,p in pts],fill='#8B8B8B',width=lw,joint='curve')
col=lambda v:'#EA5B25' if v<2 else '#F39B52' if v<3 else '#F3CE2A' if v<4 else '#7CD36C' if v<5 else '#1DA57D'
for a,b in zip(pts,pts[1:]):
  v=(a[1]+b[1])/2
  d.line([(fx(a[0]),fs(min(a[1],5.0))),(fx(b[0]),fs(min(b[1],5.0)))],fill=col(v),width=lw)
# 2) 截止日期
d.rectangle([int(1500*S),int(1188*S),int(1790*S),int(1236*S)],fill='white')
f=font(int(41*S)); txt=last[0].strftime('%Y.%m.%d'); w=d.textlength(txt,font=f)
d.text((1773*S-w,1210*S),txt,font=f,fill='#666666',anchor='lm')
# 3) 星星：按星级整数+半星
v=last[1]; full=int(v); half=(v-full)>=0.5
star=im.crop((int(1050*S),int(178*S),int(1106*S),int(234*S)))
pill='#DE5126'
d.rectangle([int(1046*S),int(176*S),int(1312*S),int(236*S)],fill=pill)
for k in range(full): im.paste(star,(int((1050+69*k)*S),int(178*S)))
if half:
  hs=star.crop((0,0,star.width//2,star.height)); im.paste(hs,(int((1050+69*full)*S),int(178*S)))
# 4) 当前星级
d.rectangle([int(1560*S),int(160*S),int(1910*S),int(250*S)],fill='white')
num=f'{v:.2f}'; fb=font(int(40*S),True); nw=d.textlength(num,font=fb)
bw=nw+44*S; bx1=1898*S; bx0=bx1-bw
d.rounded_rectangle([bx0,169*S,bx1,239*S],radius=int(14*S),fill='#FFD479')
d.text(((bx0+bx1)/2,204*S),num,font=fb,fill='#111827',anchor='mm')
fl=font(int(40*S)); d.text((bx0-24*S,204*S),'当前星级',font=fl,fill='#888888',anchor='rm')
im.save(OUT); print(OUT, v)
