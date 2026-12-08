// 界面批量把文本框改成两端对齐（格式 ▸ 文本 ▸ 两端对齐），AppleScript 改不了对齐时用。493 期 P15/P17/P18。
// 用法：osascript -l JavaScript gui_justify.js 文档名.key 画布左L 画布上T 缩放S 页:x:y [页:x:y ...]
//   L/T/S = 画布在屏幕上的位置和比例（截图量出，如 361.5 364.7 0.2897）；x,y = 文本框内一点的幻灯片坐标。需辅助功能权限，先确认用户空闲。
ObjC.import('CoreGraphics');
function click(x,y){const p=$.CGPointMake(x,y);
$.CGEventPost($.kCGHIDEventTap,$.CGEventCreateMouseEvent(null,$.kCGEventMouseMoved,p,0));delay(0.15);
$.CGEventPost($.kCGHIDEventTap,$.CGEventCreateMouseEvent(null,$.kCGEventLeftMouseDown,p,0));delay(0.05);
$.CGEventPost($.kCGHIDEventTap,$.CGEventCreateMouseEvent(null,$.kCGEventLeftMouseUp,p,0));delay(0.4);}
function run(argv){
 const [doc,L,T,S]=[argv[0],+argv[1],+argv[2],+argv[3]];
 const kn=Application('Keynote'); const d=kn.documents.byName(doc);
 const pr=Application('System Events').processes.byName('Keynote');
 const fmt=pr.menuBars[0].menus.byName('格式').menuItems.byName('文本').menus[0].menuItems.byName('两端对齐');
 const log=[];
 for(const t of argv.slice(4)){
  const [sl,x,y]=t.split(':').map(Number);
  d.currentSlide=d.slides[sl-1]; delay(0.8); kn.activate(); delay(0.4);
  click(L+1500*S,T+1060*S); click(L+x*S,T+y*S);
  const en=fmt.enabled(); if(en) fmt.click(); delay(0.4);
  log.push([sl,x,y,en]);
 }
 click(L+1500*S,T+1060*S);
 return JSON.stringify(log);
}
