"""列出每页图表各系列的线宽（DocumentStylesheet type 5028 字段 48）和颜色，核对「同一指数全册同色同粗细」（494 期 P6–P9 线宽 4、其他页 6 被用户指出）。
用法：python3 check_series_styles.py 成品.key [Slide-a.iwa,Slide-b.iwa]；不一致用 set_line_width.py / recolor_series_style.py 改。"""
import sys,os,re
S=os.path.expanduser('~/.claude/skills/live-ppt-builder/scripts')
sys.path.insert(0,S); sys.path.insert(0,S+'/keynote_iwa')
import keynote_tool as k, find_strokes as fs
from pb import ev
import swap_pie_wedge_style as sp
src=sys.argv[1]; e=k.read_entries(src)
ds=k.load_iwa_bytes(e['Index/DocumentStylesheet.iwa'])
st={}
for ident,t,path,w,c,off in fs.scan(ds):
    if t==5028 and path[0]==10000 and path[1] in (48,86): st.setdefault(ident,{})[path[1]]=(round(w,2),tuple(round(x,3) for x in c))
order=sys.argv[2].split(',') if len(sys.argv)>2 else None
names=[n for n in e if re.match(r'Index/Slide.*\.iwa',n)]
for name in (['Index/'+o for o in order] if order else sorted(names)):
    b=k.load_iwa_bytes(e[name])
    charts=[o for o in sp.ids_of_type(b,0) if o[1] and o[1][0]==5021]
    for ci,ch in enumerate(charts):
        refs=[]
        for sid in st:
            pat=b'\x08'+ev(sid); i=ch[2]
            while True:
                i=b.find(pat,i,ch[3])
                if i<0: break
                refs.append((i,sid)); i+=1
        refs.sort()
        groups=[];cur=[]
        for r in refs:
            if cur and r[0]-cur[-1][0] not in (len(b'\x08'+ev(r[1]))+6,11,12,10): groups.append(cur);cur=[]
            cur.append(r)
        if cur: groups.append(cur)
        if not groups: continue
        lst=max(groups,key=len)
        print(name,'chart',ci,[(sid,st[sid]) for _,sid in lst[:4]])
