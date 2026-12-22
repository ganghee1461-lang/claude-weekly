# -*- coding: utf-8 -*-
"""클로드 주간 활용법을 웹 사이트 저장소에 올리고 연혁(index.html)을 다시 만든다.
쓰는 법: python3 publish.py <내용파일.py> <PC.html> <폰.html> <YYYY-MM-DD>   (마지막에 git 커밋·푸시까지)
         python3 publish.py --rebuild                                        (index 만 다시 만들고 푸시)
         어느 쪽이든 --no-push 를 붙이면 파일만 만들고 git 커밋·푸시는 하지 않는다(나중에 --rebuild 로 올리면 됨)
폴더: weeks/YYYY-MM-DD/pc.html, phone.html / weeks.json(연혁) / index.html(앱 첫 화면: 이번 주 + 지난 호, 읽음 표시) / manifest.webmanifest, sw.js, icon-*.png(홈 화면 설치, 오프라인) / latest/ (최신 주로 이동)"""
import sys, os, json, shutil, subprocess, importlib.util, re, datetime
HERE=os.path.dirname(os.path.abspath(__file__))
NOPUSH='--no-push' in sys.argv; sys.argv=[a for a in sys.argv if a!='--no-push']
ARGS=[os.path.abspath(x) if i<3 else x for i,x in enumerate(sys.argv[1:5])] if len(sys.argv)>4 else sys.argv[1:5]; os.chdir(HERE)
WJ='weeks.json'
def load(): return json.load(open(WJ,encoding='utf-8')) if os.path.exists(WJ) else []
def clean_title(t):
    """제목에서 <br> 과 '이번 주는 ' 접두, 바깥 따옴표를 뺀다(사용자: '이번 주는' 붙이지 말 것)"""
    t=re.sub(r'<br\s*/?>',' ',t).strip(); t=re.sub(r'^이번 주는\s*','',t); t=re.sub(r"^['‘’\"](.*)['‘’\"]$",r'\1',t); return t
def icons():
    """앱 아이콘. 디자인한 아이콘(짙은 초록 바탕 선 달력, 목요일 칸 노랑, 2026-12-13)이 저장소에 있으면 건드리지 않는다. 없을 때만 임시 아이콘을 만든다"""
    if all(os.path.exists(n) for n in ('icon-512.png','icon-192.png','apple-touch-icon.png','icon-maskable-512.png')): return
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
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="default"><meta name="apple-mobile-web-app-title" content="목요일의 클로드">
<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="apple-touch-icon.png"><link rel="icon" href="icon-192.png">
<title>목요일의 클로드</title>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin><link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
:root{color-scheme:light only}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Pretendard Variable",Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;color:#1d1d1f;background:#fff;-webkit-font-smoothing:antialiased;word-break:keep-all;font-size:17px;line-height:1.55;letter-spacing:-.2px}
main{max-width:640px;margin:0 auto;padding:calc(20px + env(safe-area-inset-top)) 20px calc(60px + env(safe-area-inset-bottom))}
.top{display:flex;justify-content:space-between;align-items:baseline}
.k{font-size:14px;color:#6e6e73;font-weight:600}h1{font-size:28px;line-height:1.25;letter-spacing:-.7px;margin-top:4px}
.cnt{font-size:14px;color:#86868b}
a{color:inherit;text-decoration:none}
.bk{position:relative;display:flex;flex-direction:column;background:#f5f5f7;border-radius:16px;padding:16px 16px 14px;aspect-ratio:1/1;transition:transform .15s}
.bk:active{transform:scale(.97)}
.bk .no{font-size:14px;line-height:1.4;color:#86868b;font-weight:600;letter-spacing:.2px}
.bk .tt{margin-top:8px;font-size:18px;line-height:1.3;font-weight:700;letter-spacing:-.4px;word-break:keep-all}
.bk .dt{margin-top:auto;padding-top:6px;display:flex;flex-wrap:wrap;gap:0 8px;font-size:14px;line-height:1.4;color:#86868b;font-weight:500}
.bk .new,.bk .done{position:absolute;right:16px;top:16px;font-style:normal;font-size:14px;line-height:1.4;font-weight:600}
.bk .new{color:#0066cc}.bk .done{display:none;color:#86868b}
.bk.read .new{display:none}.bk.read .done{display:inline}.bk.read .tt{color:#6e6e73}
.pcl{display:none;margin-top:8px;color:#0066cc;font-size:14px;font-weight:600}
@media(min-width:601px){.pcl{display:block}}
h3{font-size:14px;color:#6e6e73;font-weight:600;margin-top:34px;padding-bottom:10px;border-bottom:1px solid #d2d2d7}
.cnt{font-size:14px;color:#86868b}
.shelf{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin-top:22px}
@media(min-width:601px){.shelf{grid-template-columns:repeat(3,1fr)}}
.empty{padding:18px 0;color:#86868b;font-size:15px}
.foot{margin-top:30px;font-size:14px;color:#86868b;line-height:1.5}
.foot b{color:#1d1d1f;font-weight:600}
</style></head><body><main>
<div class="top"><div><div class="k">매주 목요일, 바로 써먹는 클로드 활용법</div><h1>목요일의 클로드</h1></div><div class="cnt">__CNT__호</div></div>
__HERO__
<div class="shelf">__ROWS__</div>
<div class="foot" id="foot">읽은 호는 '읽음'으로 표시됩니다(이 기기에만 저장). <b>홈 화면에 추가</b>하면 앱처럼 쓸 수 있습니다.</div>
</main>
<script>
(function(){try{document.querySelectorAll('[data-date]').forEach(function(a){if(localStorage.getItem('read:'+a.dataset.date))a.classList.add('read')})}catch(e){}
if('serviceWorker' in navigator&&location.protocol.startsWith('http'))navigator.serviceWorker.register('sw.js').catch(function(){});
var ios=/iPhone|iPad/.test(navigator.userAgent),standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone,f=document.getElementById('foot');
if(standalone)f.innerHTML="읽은 호는 '읽음'으로 표시됩니다(이 기기에만 저장). 새 호는 목요일 아침에 올라옵니다.";
else if(ios)f.innerHTML="읽은 호는 '읽음'으로 표시됩니다(이 기기에만 저장). 사파리 <b>공유 버튼 → 홈 화면에 추가</b>를 누르면 앱처럼 쓸 수 있습니다.";})();
</script></body></html>
"""

def build(weeks):
    weeks=sorted(weeks,key=lambda w:w['date'],reverse=True)
    for w in weeks: w['title']=clean_title(w['title'])
    json.dump(weeks,open(WJ,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    icons()
    open('manifest.webmanifest','w',encoding='utf-8').write(json.dumps({
        "name":"목요일의 클로드 · 한 주의 클로드 활용법","short_name":"목요일의 클로드","start_url":"./","scope":"./","display":"standalone",
        "background_color":"#ffffff","theme_color":"#ffffff","lang":"ko",
        "icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"},
                 {"src":"icon-maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},ensure_ascii=False,indent=1))
    open('sw.js','w',encoding='utf-8').write(SW_TPL.replace('__VER__',weeks[0]['date'] if weeks else '0'))
    n=len(weeks)
    def cover(w,i,big=False):
        no=n-i
        return ('<a class="bk%s" href="weeks/%s/phone.html" data-date="%s"><span class="no">No.%d</span><span class="tt">%s</span><span class="dt"><span>%s</span><span>%s</span></span><em class="new">NEW</em><em class="done">읽음</em></a>\n'
                %(' big' if big else '',w['date'],w['date'],no,w['title'],w['date'].replace('-','.'),w['week']))
    hero='<a class="pcl" href="weeks/%s/pc.html">이번 주 호를 컴퓨터용 장표로 보기</a>'%weeks[0]['date'] if weeks else ''
    rows=''.join(cover(w,i) for i,w in enumerate(weeks))
    html=HOME_TPL.replace('__CNT__',str(len(weeks))).replace('__HERO__',hero).replace('__ROWS__',rows or '<div class="empty">다음 주부터 여기에 쌓입니다.</div>')
    open('index.html','w',encoding='utf-8').write(html)
    if weeks:
        d=weeks[0]['date']; os.makedirs('latest',exist_ok=True)
        # viewport 가 없으면 폰이 화면 폭을 980px 로 알려 줘서 컴퓨터용으로 가 버린다. 폭 600 이하이거나 폰(가로로 눕힌 폰 포함)이면 폰용으로
        open('latest/index.html','w',encoding='utf-8').write('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>목요일의 클로드</title>'
            '<script>(function(){var m=matchMedia("(max-width:600px)").matches||Math.min(screen.width,screen.height)<=600||/iPhone|iPod|Android.+Mobile/.test(navigator.userAgent);location.replace("../weeks/%s/"+(m?"phone.html":"pc.html"))})()</script></head>'
            '<body style="font:17px/1.6 -apple-system,sans-serif;padding:24px"><a href="../weeks/%s/phone.html">폰으로 보기</a><br><a href="../weeks/%s/pc.html">컴퓨터로 보기</a></body></html>'%(d,d,d))
    open('.nojekyll','w').close()

def stop(msg): print('올리기 실패:',msg); sys.exit(1)
def git(*a):
    """git 을 돌려 (종료 코드, 출력)을 돌려준다. 비밀번호를 묻느라 멈추지 않게 한다"""
    r=subprocess.run(['git',*a],capture_output=True,text=True,env={**os.environ,'GIT_TERMINAL_PROMPT':'0'}); return r.returncode,(r.stdout+r.stderr).strip()
def must(*a):
    rc,t=git(*a)
    if rc: stop(f'git {a[0]}: {t[-300:]}')
    return t
def names(text,where):
    """공개하면 안 되는 이름이 있으면 멈춘다. 이름 목록은 공개 저장소 밖의 이름검사.py 에 있다"""
    p=os.path.join(os.path.dirname(HERE),'주간활용법_개편_1212','이름검사.py')
    if not os.path.exists(p): stop('이름검사.py 가 없어 이름 검사를 못 함')
    sp=importlib.util.spec_from_file_location('namecheck',p); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    hit=m.find(text)
    if hit: stop(f'이름이 들어 있음({where}, {len(hit)}곳): '+' / '.join(hit[:5]))
def commit(msg):
    """바뀐 것을 이름 검사한 뒤 커밋한다"""
    must('add','-A')
    if git('diff','--cached','--quiet')[0]==0: return False
    for f in must('-c','core.quotepath=off','ls-files').splitlines():
        if f.endswith(('.html','.json','.js','.md','.py','.webmanifest')) and os.path.exists(f): names(open(f,encoding='utf-8').read(),f)
    must('commit','-q','-m',msg); return True
def sync():
    """원격에만 있는 커밋을 먼저 받아 맥 것을 그 뒤에 잇는다. 같은 줄을 고쳐 겹치면 원래대로 돌리고 실패로 끝낸다"""
    if must('rev-parse','--abbrev-ref','HEAD')!='main': stop('main 브랜치가 아님(합치다 만 상태일 수 있음)')
    must('fetch','-q','origin','main')
    if must('rev-list','--count','HEAD..origin/main')=='0': return
    commit('원격과 합치기 전 맥에 있던 변경')
    rc,t=git('rebase','-q','origin/main')
    if rc: git('rebase','--abort'); stop('원격과 맥이 같은 곳을 고쳐 자동으로 못 합침. 맥 커밋은 그대로 있음: '+t[-200:])
    print('원격의 새 커밋을 받아 합침')
def push(msg):
    """커밋하고 올린 뒤, 원격의 커밋이 맥과 같은지까지 본다. 다르면 종료 코드 1"""
    if NOPUSH: print('--no-push: 파일만 만들고 git 은 건드리지 않음'); return
    if not commit(msg): print('새로 바뀐 것 없음')
    sync()
    rc,t=git('push','-q','origin','HEAD:main')
    if rc: sync(); must('push','-q','origin','HEAD:main')   # 그 사이 원격이 또 바뀐 경우 한 번만 더
    here=must('rev-parse','HEAD'); there=(must('ls-remote','origin','refs/heads/main').split() or [''])[0]
    if here!=there: stop(f'원격 커밋({there[:7]})이 맥({here[:7]})과 다름')
    print('원격 확인:',here[:7],msg)
if sys.argv[1:2]==['--rebuild']:
    if not NOPUSH: sync()
    build(load()); push('연혁 다시 만듦'); sys.exit()
cpath,pc,ph,date=ARGS
datetime.date.fromisoformat(date)
sys.path.insert(0,os.path.dirname(os.path.abspath(cpath))); spec=importlib.util.spec_from_file_location('C',cpath); C=importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
# 이름 검사와 원격 받기는 사이트 폴더에 파일을 넣기 전에 한다
for f in (pc,ph): names(open(f,encoding='utf-8').read(),os.path.basename(f))
w=dict(date=date,week=C.META['week'],title=clean_title(C.META['title']),topics=[T['h2'] for T in C.TOPICS])
# 12-20: 내용 파일에 FIT 가 있으면 weeks.json 에 'fit' 으로 넣는다(Claudify 대시보드가 읽음). 없으면 안 넣음(지난 호 그대로)
# 12-20 저녁: FIT 원소는 dict(id, 판단, 기능, 설명, 한줄, 프롬프트). id 는 Claudify '적용' 단추와 잇는 고유 번호. 옛 튜플 (판단, 기능, 한 줄)도 받음
FIT_OK=('적용 가능','필요 없음','이미 씀','확인 필요')
def _fit(i,x):
    if isinstance(x,dict):
        v=x.get('판단',''); o={'id':x.get('id') or f'c{i+1}','기능':x['기능'],'판단':(v if v in FIT_OK else '확인 필요'),
           '한 줄':x.get('한줄') or x.get('한 줄') or '','설명':re.sub(r'<[^>]+>','',x.get('설명',''))}
        if x.get('프롬프트'): o['프롬프트']=x['프롬프트']
        return o
    v,f,n=x
    return {'id':f'c{i+1}','기능':f,'판단':(v if v in FIT_OK else '확인 필요'),'한 줄':n}
if getattr(C,'FIT',None):
    w['fit']=[_fit(i,x) for i,x in enumerate(C.FIT)]
    ids=[x['id'] for x in w['fit']]; assert len(ids)==len(set(ids)), 'FIT id 가 겹침'
    # 12-20 밤: Claudify [적용] 단추 약속(음성코딩/작업화면_20261220/주간_적용_약속.md). id 는 영문 숫자 _ - 1~24자, 한 번 낸 id 는 바꾸지 않음
    for k in ids: assert re.fullmatch(r'[A-Za-z0-9_-]{1,24}',k), f'FIT id 형식: {k}'
    w['changes']=[{'id':x['id'],'title':f"{x['기능']}: {x['한 줄']}" if x['한 줄'] else x['기능'],'state':x['판단']} for x in w['fit']]
    # 폰 화면의 data-apply 는 changes 에 있고 '이미 씀'이 아닌 id 여야 함
    okid={c['id'] for c in w['changes'] if c['state']!='이미 씀'}
    bad=[k for k in re.findall(r'data-apply="([^"]*)"',open(ph,encoding='utf-8').read()) if k not in okid]
    assert not bad, f'phone.html data-apply 가 changes 와 안 맞음: {bad}'
names(json.dumps(w,ensure_ascii=False),'weeks.json 에 넣을 글')
if not NOPUSH: sync()
d=f'weeks/{date}'; os.makedirs(d,exist_ok=True); shutil.copy(pc,f'{d}/pc.html'); shutil.copy(ph,f'{d}/phone.html')
weeks=[x for x in load() if x['date']!=date]+[w]; build(weeks)
push(f'{date} {w["week"]} 올림')
print('주소: https://ganghee1461-lang.github.io/claude-weekly/weeks/'+date+'/')
