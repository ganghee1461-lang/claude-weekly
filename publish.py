# -*- coding: utf-8 -*-
"""클로드 주간 활용법을 웹 사이트 저장소에 올리고 연혁(index.html)을 다시 만든다.
쓰는 법: python3 publish.py <내용파일.py> <PC.html> <폰.html> <YYYY-MM-DD>   (마지막에 git 커밋·푸시까지)
         python3 publish.py --rebuild                                        (index 만 다시 만들고 푸시)
폴더: weeks/YYYY-MM-DD/pc.html, phone.html / weeks.json(연혁) / index.html(앱 첫 화면: 이번 주 + 지난 호, 읽음 표시) / manifest.webmanifest, sw.js, icon-*.png(홈 화면 설치, 오프라인) / latest/ (최신 주로 이동)"""
import sys, os, json, shutil, subprocess, importlib.util, re, datetime
HERE=os.path.dirname(os.path.abspath(__file__))
ARGS=[os.path.abspath(x) if i<3 else x for i,x in enumerate(sys.argv[1:5])] if len(sys.argv)>4 else sys.argv[1:5]; os.chdir(HERE)
WJ='weeks.json'
def load(): return json.load(open(WJ,encoding='utf-8')) if os.path.exists(WJ) else []
def clean_title(t):
    """제목에서 <br> 과 '이번 주는 ' 접두, 바깥 따옴표를 뺀다(사용자: '이번 주는' 붙이지 말 것)"""
    t=re.sub(r'<br\s*/?>',' ',t).strip(); t=re.sub(r'^이번 주는\s*','',t); t=re.sub(r"^['‘’\"](.*)['‘’\"]$",r'\1',t); return t
def icons():
    """앱 아이콘: 검은 둥근 네모에 흰 '주간'. Pretendard Bold 가 없으면 기본 글꼴"""
    from PIL import Image, ImageDraw, ImageFont
    import glob
    fp=(glob.glob(os.path.expanduser('~')+'/**/pretendard/dist/public/static/alternative/Pretendard-Bold.ttf',recursive=True) or [None])[0]
    for name,size,pad in (('icon-512.png',512,0),('icon-192.png',192,0),('apple-touch-icon.png',180,0),('icon-maskable-512.png',512,80)):
        im=Image.new('RGBA',(size,size),(0,0,0,0)); dr=ImageDraw.Draw(im)
        r=int(size*0.22) if pad==0 else 0
        dr.rounded_rectangle((0,0,size-1,size-1),radius=r,fill=(29,29,31,255))
        fs=int((size-pad*2)*0.34)
        try: f=ImageFont.truetype(fp,fs)
        except Exception: f=ImageFont.load_default()
        t='주간'; bb=dr.textbbox((0,0),t,font=f); w,h=bb[2]-bb[0],bb[3]-bb[1]
        dr.text(((size-w)/2-bb[0],(size-h)/2-bb[1]-size*0.02),t,font=f,fill=(255,255,255,255))
        im.save(name)

SW_TPL=r"""/* 클로드 주간 활용법: 한 번 연 페이지는 오프라인에서도 열리게. 같은 사이트 파일은 네트워크 우선, 글꼴은 캐시 우선 */
const V='cw-__VER__';const PRE=['./','./index.html','./weeks.json','./manifest.webmanifest'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(PRE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET')return;
  if(u.origin===location.origin){e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(V).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match('./'))))}
  else if(/jsdelivr/.test(u.host)){e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request).then(r=>{const cp=r.clone();caches.open(V).then(c=>c.put(e.request,cp));return r})))}});
"""

HOME_TPL=r"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="color-scheme" content="light only"><meta name="theme-color" content="#ffffff">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="default"><meta name="apple-mobile-web-app-title" content="클로드 주간">
<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="apple-touch-icon.png"><link rel="icon" href="icon-192.png">
<title>클로드 주간 활용법</title>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin><link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
:root{color-scheme:light only}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Pretendard Variable",Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;color:#1d1d1f;background:#fff;-webkit-font-smoothing:antialiased;word-break:keep-all;font-size:17px;line-height:1.55;letter-spacing:-.2px}
main{max-width:640px;margin:0 auto;padding:calc(20px + env(safe-area-inset-top)) 20px calc(60px + env(safe-area-inset-bottom))}
.top{display:flex;justify-content:space-between;align-items:baseline}
.k{font-size:14px;color:#6e6e73;font-weight:600}h1{font-size:28px;line-height:1.25;letter-spacing:-.7px;margin-top:4px}
.cnt{font-size:14px;color:#86868b}
a{color:inherit;text-decoration:none}
.hero{display:block;margin-top:20px;background:#1d1d1f;color:#f5f5f7;border-radius:20px;padding:20px 22px 20px;transition:transform .15s}
.hero .d{display:flex;justify-content:space-between;align-items:center;font-size:14px;color:#a1a1a6;font-weight:600}
.hero .new{font-style:normal;background:#fff;color:#1d1d1f;border-radius:999px;padding:2px 9px;font-size:12px;font-weight:700}
.hero.read .new{display:none}
.hero h2{font-size:24px;line-height:1.25;letter-spacing:-.6px;margin-top:10px}
.hero ol{margin:14px 0 0 20px;color:#d2d2d7;font-size:15px;line-height:1.5}.hero li{margin:4px 0}
.hero .go{margin-top:16px;display:inline-flex;align-items:center;gap:8px;background:#fff;color:#1d1d1f;border-radius:999px;padding:10px 18px;font-weight:700;font-size:15px}
.hero .go i{width:7px;height:7px;border-right:2px solid #1d1d1f;border-top:2px solid #1d1d1f;transform:rotate(45deg)}
.hero:active{transform:scale(.985)}
.pcl{display:none;margin-top:10px;text-align:center;color:#0066cc;font-size:15px;font-weight:600}
@media(min-width:601px){.pcl{display:block}}
h3{font-size:14px;color:#6e6e73;font-weight:600;margin-top:34px;padding-bottom:10px;border-bottom:1px solid #d2d2d7}
.cnt{font-size:14px;color:#86868b}
.mon{font-size:13px;color:#86868b;font-weight:600;margin-top:22px;padding-bottom:6px}
.mon:first-child{margin-top:14px}
.wk{display:flex;align-items:center;gap:12px;padding:13px 0;border-bottom:1px solid #e8e8ed;font-size:16px;line-height:1.4}
.wk .dd{color:#86868b;font-size:14px;font-variant-numeric:tabular-nums;flex:none;width:44px}
.wk .tt{flex:1;min-width:0;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.dot{width:7px;height:7px;border-radius:50%;background:#0066cc;flex:none}
.wk.read .dot{visibility:hidden}.wk.read .tt{color:#6e6e73;font-weight:500}
.wk:active{opacity:.6}
.empty{padding:18px 0;color:#86868b;font-size:15px}
.foot{margin-top:30px;font-size:13px;color:#86868b;line-height:1.5}
.foot b{color:#1d1d1f;font-weight:600}
</style></head><body><main>
<div class="top"><div><div class="k">매주 목요일 업데이트</div><h1>클로드 주간 활용법</h1></div><div class="cnt">__CNT__호</div></div>
__HERO__
<h3>지난 호</h3>
__ROWS__
<div class="foot" id="foot">읽은 호는 파란 점이 사라집니다(이 기기에만 저장). <b>홈 화면에 추가</b>하면 앱처럼 쓸 수 있습니다.</div>
</main>
<script>
(function(){try{document.querySelectorAll('[data-date]').forEach(function(a){if(localStorage.getItem('read:'+a.dataset.date))a.classList.add('read')})}catch(e){}
if('serviceWorker' in navigator&&location.protocol.startsWith('http'))navigator.serviceWorker.register('sw.js').catch(function(){});
var ios=/iPhone|iPad/.test(navigator.userAgent),standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone,f=document.getElementById('foot');
if(standalone)f.innerHTML='읽은 호는 파란 점이 사라집니다(이 기기에만 저장). 새 호는 목요일 아침에 올라옵니다.';
else if(ios)f.innerHTML='읽은 호는 파란 점이 사라집니다(이 기기에만 저장). 사파리 <b>공유 버튼 → 홈 화면에 추가</b>를 누르면 앱처럼 쓸 수 있습니다.';})();
</script></body></html>
"""

def build(weeks):
    weeks=sorted(weeks,key=lambda w:w['date'],reverse=True)
    for w in weeks: w['title']=clean_title(w['title'])
    json.dump(weeks,open(WJ,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    icons()
    open('manifest.webmanifest','w',encoding='utf-8').write(json.dumps({
        "name":"클로드 주간 활용법","short_name":"클로드 주간","start_url":"./","scope":"./","display":"standalone",
        "background_color":"#ffffff","theme_color":"#ffffff","lang":"ko",
        "icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"},
                 {"src":"icon-maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},ensure_ascii=False,indent=1))
    open('sw.js','w',encoding='utf-8').write(SW_TPL.replace('__VER__',weeks[0]['date'] if weeks else '0'))
    def li(w): return ''.join('<li>%s</li>'%t for t in w['topics'])
    hero=''
    if weeks:
        L=weeks[0]
        hero=('<a class="hero" href="weeks/%s/phone.html" data-date="%s">\n <div class="d"><span>%s  |  %s</span><em class="new">NEW</em></div>\n <h2>%s</h2>\n <div class="go">읽기 <i></i></div>\n</a>\n<a class="pcl" href="weeks/%s/pc.html">컴퓨터로 보기(장표)</a>'
              %(L['date'],L['date'],L['date'].replace('-','.'),L['week'],L['title'],L['date']))
    rows=''; mon=None
    for w in weeks[1:]:
        m=w['date'][:7]
        if m!=mon: rows+='<div class="mon">%s년 %d월</div>'%(m[:4],int(m[5:])); mon=m
        rows+=('<a class="wk" href="weeks/%s/phone.html" data-date="%s"><span class="dd">%s</span><span class="tt">%s</span><i class="dot" aria-label="안 읽음"></i></a>\n'
               %(w['date'],w['date'],w['date'][5:].replace('-','.'),w['title']))
    html=HOME_TPL.replace('__CNT__',str(len(weeks))).replace('__HERO__',hero).replace('__ROWS__',rows or '<div class="empty">다음 주부터 여기에 쌓입니다.</div>')
    open('index.html','w',encoding='utf-8').write(html)
    if weeks:
        d=weeks[0]['date']; os.makedirs('latest',exist_ok=True)
        open('latest/index.html','w',encoding='utf-8').write('<!doctype html><meta charset="utf-8"><script>location.replace((matchMedia("(max-width:600px)").matches?"../weeks/%s/phone.html":"../weeks/%s/pc.html"))</script><a href="../weeks/%s/phone.html">폰</a> <a href="../weeks/%s/pc.html">컴퓨터</a>'%(d,d,d,d))
    open('.nojekyll','w').close()

def push(msg):
    subprocess.run(['git','add','-A'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode==0: print('바뀐 것 없음'); return
    subprocess.run(['git','commit','-q','-m',msg],check=True); subprocess.run(['git','push','-q'],check=True); print('푸시함:',msg)
if sys.argv[1:2]==['--rebuild']:
    build(load()); push('연혁 다시 만듦'); sys.exit()
cpath,pc,ph,date=ARGS
datetime.date.fromisoformat(date)
sys.path.insert(0,os.path.dirname(os.path.abspath(cpath))); spec=importlib.util.spec_from_file_location('C',cpath); C=importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
d=f'weeks/{date}'; os.makedirs(d,exist_ok=True); shutil.copy(pc,f'{d}/pc.html'); shutil.copy(ph,f'{d}/phone.html')
w=dict(date=date,week=C.META['week'],title=clean_title(C.META['title']),topics=[T['h2'] for T in C.TOPICS])
weeks=[x for x in load() if x['date']!=date]+[w]; build(weeks)
push(f'{date} {w["week"]} 올림')
print('주소: https://ganghee1461-lang.github.io/claude-weekly/weeks/'+date+'/')
