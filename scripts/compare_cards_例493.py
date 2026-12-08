# 左右对比卡片页（493 期 P14「其他品种，适合参考星级吗？」）：kit 图层（卡片底、表头色条、标签圆角框、分隔线）+ 原生文字。
# 用法：python3 compare_cards_例493.py 工作.key 页号 总页数 输出目录
#   改 cards 里的标题、代表品种标签、结论、参考行即可；生成 输出目录/run.applescript，osascript 执行。
#   页面不要只有文字（问题库/SKILL Step5）：概念、对比类新页用这种卡片做可视化。
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
KEY,SLIDE,COUNT,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
os.makedirs(OUT,exist_ok=True)
os.environ['KIT_ASSET']=os.path.abspath(OUT)
from kit import *
sl=SlideScript(SLIDE,'其他品种，适合参考星级吗')  # 第二个参数=该页标题里的一段字（核对用），换页时改
L=Layer('p15_cards')
cards=[(133,ORANGE,ORANGE_L,ORANGE_S,'螺丝钉星级：看市场整体',['中证全指','沪深300','中证800','A500'],'跟市场整体同涨同跌\n回到5星级，是投资好机会',None),
       (1007,BLUE,BLUE_L,BLUE_S,'其他指数：看自己的估值',['红利','行业','港股','海外'],'有自己的估值\n跟大盘不一定同涨同跌','参考：螺丝钉指数估值表')]
top,hh,bot=440,96,955
for x,hc,bc,sc,head,chips,desc,ref in cards:
    w=780
    L.rrect(x,top,w,bot-top,24,fill=bc,stroke=sc,sw=4)
    L.rrect(x,top,w,hh,24,fill=hc,corners=(True,True,False,False))
    sl.text(head,x+w/2,top+hh/2,size=45,weight='Bold',color=WHITE)
    sl.text('代表品种',x+w/2,top+hh+62,size=38,weight='Bold',color=BLACK)
    cw,g=165,22; sx=x+(w-(4*cw+3*g))/2
    for i,c in enumerate(chips):
        cx=sx+i*(cw+g)
        L.rrect(cx,top+hh+105,cw,64,32,fill=WHITE,stroke=hc,sw=3)
        sl.text(c,cx+cw/2,top+hh+137,size=34,weight='Medium',color=BLACK)
    L.line(x+60,top+hh+205,x+w-60,top+hh+205,sc,2)
    yd=top+hh+275 if ref else top+hh+300
    sl.text(desc,x+w/2,yd,size=38,weight='Normal',color=BLACK)
    if ref: sl.text(ref,x+w/2,top+hh+370,size=38,weight='Bold',color=ORANGE)
sl.raw('')
sl.lines.insert(0,'')
sl.image(L)
# 图层先插入，文字后插入（文字在上）
img=sl.lines.pop(); sl.lines.insert(0,img)
build_script(os.path.abspath(KEY),[sl],os.path.join(OUT,'run.applescript'),count=COUNT)
