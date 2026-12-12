# -*- coding: utf-8 -*-
"""클로드 주간 활용법을 웹 사이트 저장소에 올리고 연혁(index.html)을 다시 만든다.
쓰는 법: python3 publish.py <내용파일.py> <PC.html> <폰.html> <YYYY-MM-DD>   (마지막에 git 커밋·푸시까지)
         python3 publish.py --rebuild                                        (index 만 다시 만들고 푸시)
폴더: weeks/YYYY-MM-DD/pc.html, phone.html / weeks.json(연혁) / index.html(목록) / latest/ (최신 주로 이동)"""
import sys, os, json, shutil, subprocess, importlib.util, re, datetime
HERE=os.path.dirname(os.path.abspath(__file__))
ARGS=[os.path.abspath(x) if i<3 else x for i,x in enumerate(sys.argv[1:5])] if len(sys.argv)>4 else sys.argv[1:5]; os.chdir(HERE)
WJ='weeks.json'
def load(): return json.load(open(WJ,encoding='utf-8')) if os.path.exists(WJ) else []
def build(weeks):
    weeks=sorted(weeks,key=lambda w:w['date'],reverse=True)
    json.dump(weeks,open(WJ,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    rows=''
    for i,w in enumerate(weeks):
        tops=''.join(f'<li>{t}</li>' for t in w['topics'])
        rows+=f'''<section class="wk{' new' if i==0 else ''}">
 <div class="d">{w['date']}  |  {w['week']}{' <em>최신</em>' if i==0 else ''}</div>
 <h2>{w['title']}</h2>
 <ol>{tops}</ol>
 <div class="links"><a href="weeks/{w['date']}/phone.html">폰으로 보기</a><a href="weeks/{w['date']}/pc.html" class="pc">컴퓨터로 보기</a></div>
</section>'''
    html=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light only"><title>클로드 주간 활용법</title>
<style>
:root{{color-scheme:light only}}*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:-apple-system,"Apple SD Gothic Neo",Pretendard,"Noto Sans KR",sans-serif;color:#1d1d1f;background:#fff;-webkit-font-smoothing:antialiased;word-break:keep-all;font-size:17px;line-height:1.6}}
main{{max-width:640px;margin:0 auto;padding:40px 20px 80px}}
.k{{font-size:15px;color:#6e6e73;font-weight:600}}h1{{font-size:32px;line-height:1.25;letter-spacing:-.8px;margin-top:8px}}
.intro{{color:#424245;margin-top:12px}}
.wk{{border-top:1px solid #d2d2d7;padding:28px 0}}.wk:last-child{{border-bottom:1px solid #d2d2d7}}
.wk .d{{font-size:14px;color:#86868b;font-weight:600}}.wk .d em{{font-style:normal;background:#1d1d1f;color:#fff;border-radius:4px;padding:1px 6px;font-size:12px;margin-left:6px;vertical-align:1px}}
.wk h2{{font-size:24px;line-height:1.3;letter-spacing:-.5px;margin-top:6px}}
.wk ol{{margin:12px 0 0 20px;color:#424245;font-size:16px}}.wk li{{margin:3px 0}}
.links{{display:flex;gap:10px;margin-top:16px}}
.links a{{flex:1;text-align:center;padding:12px;border-radius:12px;background:#1d1d1f;color:#fff;text-decoration:none;font-weight:600;font-size:15px}}
.links a.pc{{background:#f5f5f7;color:#1d1d1f}}
@media(max-width:600px){{.links a.pc{{display:none}}}}
.foot{{margin-top:32px;font-size:14px;color:#86868b}}
</style></head><body><main>
<div class="k">클로드 주간 활용법</div><h1>매주 목요일, 클로드 쓰는 법</h1>
<p class="intro">그 주에 나온 클로드 활용 정보를 주제별로 묶었어요. 폰은 한 페이지로 길게, 컴퓨터는 화살표로 넘겨 보는 장표예요.</p>
{rows}
<div class="foot">주소를 저장해 두면 매주 이 목록에 새 주가 올라와요.</div>
</main></body></html>'''
    open('index.html','w',encoding='utf-8').write(html)
    if weeks:
        d=weeks[0]['date']; os.makedirs('latest',exist_ok=True)
        open('latest/index.html','w',encoding='utf-8').write(f'<!doctype html><meta charset="utf-8"><script>location.replace((matchMedia("(max-width:600px)").matches?"../weeks/{d}/phone.html":"../weeks/{d}/pc.html"))</script><a href="../weeks/{d}/phone.html">폰</a> <a href="../weeks/{d}/pc.html">컴퓨터</a>')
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
w=dict(date=date,week=C.META['week'],title=re.sub(r'<br\s*/?>',' ',C.META['title']),topics=[T['h2'] for T in C.TOPICS])
weeks=[x for x in load() if x['date']!=date]+[w]; build(weeks)
push(f'{date} {w["week"]} 올림')
print('주소: https://ganghee1461-lang.github.io/claude-weekly/weeks/'+date+'/')
