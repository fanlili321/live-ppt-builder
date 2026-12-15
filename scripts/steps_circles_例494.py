import sys,os
sys.path.insert(0,os.path.expanduser('~/.claude/skills/live-ppt-builder/scripts'))
os.environ['KIT_ASSET']=os.path.abspath('tmp/kit')
from kit import *
sl=SlideScript(13,'融资余额')
# 删除旧的（1）（2）（3）文字框（按文字匹配，倒序）
sl.raw('''repeat with i from (count of text items of s) to 1 by -1
 set tx to object text of text item i of s
 if tx starts with "（1）" or tx starts with "（2）" or tx starts with "（3）" then delete text item i of s
end repeat''')
L=Layer('p13_circles')
cols=[(155,[ '识别二维码，进入','「今天几星」小程序']),
      (655,['点击页面上的「牛熊信号板」']),
      (1262,['在「目录」一行向左滑动，','点击「杠杆」，即可查看','「融资余额」'])]
Y0=356; LH=54
for cx,lines in cols: L.circle(cx,Y0,56,"#D57E41")
sl.image(L)
for n,(cx,lines) in enumerate(cols,1):
    sl.text(str(n),cx,Y0,size=36,color=WHITE)
    for k,t in enumerate(lines):
        sl.text(t,cx+40,Y0+k*LH,size=36,align='left')
build_script(os.path.abspath('494期_美元再次加息_v1_claude输出.key'),[sl],'tmp/p13.applescript',count=19)
