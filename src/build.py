"""건축법령 월간 브리핑 사이트 생성기.

issues.json(발행 기록)과 src/<YYYY-MM>.frag.html(호별 A4 본문)을 읽어
  site/         : 사내 공개 사이트 (status '발행' 호만, Netlify 게시 폴더)
  dist/preview/ : 확인용 미리보기 (준비본 포함, 저장소에 올리지 않음)
를 만든다. 사용: python3 src/build.py
"""
import json, os, shutil, html
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(ROOT, 'issues.json'), encoding='utf-8'))
E = html.escape

FONTFACE = '''@font-face{{font-family:'CJ ONLYONE';src:url('{F}/cj-onlyone-400.woff') format('woff');font-weight:400}}
@font-face{{font-family:'CJ ONLYONE';src:url('{F}/cj-onlyone-700.woff') format('woff');font-weight:700}}
@font-face{{font-family:'CJ ONLYONE';src:url('{F}/cj-onlyone-800.woff') format('woff');font-weight:800}}'''


def kdate(s):
    y, m, d = s.split('-')
    return f'{int(y)}. {int(m)}. {int(d)}.'


def month_label(m):
    y, mm = m.split('-')
    return f'{y}년 {int(mm)}월호'


def status_js():
    # 오늘 날짜 기준 '시행 예정 D-n / 시행 중' 표시 (보는 날 기준으로 자동 계산)
    return '''<script>
(function(){const t=new Date();t.setHours(0,0,0,0);
document.querySelectorAll('[data-eff]').forEach(el=>{const d=new Date(el.dataset.eff+'T00:00:00');const n=Math.round((d-t)/864e5);
if(n>0){el.textContent='시행 예정 D-'+n;el.className='st soon'}else{el.textContent='시행 중';el.className='st on'}});})();
</script>'''


# ---------------------------------------------------------------- 보기 도구 (src/viewer.js)
VIEWER_CONTROLS = ('<span class="vz" role="group" aria-label="보기 배율">'
                   '<button data-vz="out" title="축소 (-)">−</button><span id="vz-pct">100%</span>'
                   '<button data-vz="in" title="확대 (+)">+</button><button data-vz="100" title="100% (0)">원래 크기</button>'
                   '<button data-vz="width">폭 맞춤</button><button data-vz="page">쪽 맞춤</button></span>')
VIEWER_CSS = ('.vz{display:inline-flex;align-items:center;gap:4px}'
              '.vz button{min-width:34px}'
              '.vz button.on{background:#16181d;color:#fff;border-color:#16181d}'
              '#vz-pct{min-width:46px;text-align:center;font-variant-numeric:tabular-nums}'
              '@media (max-width:560px){.bar{gap:4px;padding:6px}.bar a,.bar button{padding:4px 8px;font-size:12px}'
              '.vz button{min-width:28px}.bar .t,.bar .sp,.bar .prt,.bar>span:not(.vz),.vz button[data-vz="100"]{display:none}}')

# ---------------------------------------------------------------- 호별 페이지
ISSUE_HEAD = '''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
{fontface}
html,body{{margin:0;background:#e4e6ea}}
.bar{{position:sticky;top:0;z-index:5;font-family:'CJ ONLYONE','Malgun Gothic',sans-serif;display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:center;padding:8px 10px;font-size:13px;background:rgba(228,230,234,.94);backdrop-filter:blur(4px);border-bottom:1px solid #d3d7dd}}
{viewer_css}
.bar a,.bar button{{font:inherit;color:#16181d;text-decoration:none;background:#fff;border:1px solid #c9ced6;border-radius:6px;padding:6px 11px;cursor:pointer}}
.bar a.dis{{opacity:.35;pointer-events:none}}
.bar .sp{{width:14px}}
.bar .pre{{background:#fff3df;border-color:#f0c98a;color:#8a5200;font-weight:700;border-radius:6px;padding:6px 11px}}
.wrap{{padding:14px 12px 28px}}
.sheet{{width:max-content;margin:0 auto;box-shadow:0 2px 14px rgba(0,0,0,.18)}}
@page{{size:A4 portrait;margin:0}}
@media print{{html,body{{background:#fff}}.bar{{display:none}}.wrap{{padding:0}}.sheet{{box-shadow:none;margin:0;zoom:1!important}}}}
</style>
</head>
<body>
'''
ISSUE_TAIL = '''</div></div>
<script>window.VIEWER={key:'issue',w:794,h:1123,pages:'#sheet'};</script>
<script src="../viewer.js"></script>
</body>
</html>
'''


def issue_page(it, prev, nxt, preview):
    frag = open(os.path.join(ROOT, 'src', it['month'] + '.frag.html'), encoding='utf-8').read()
    frag = frag.replace('{IMG}', '../img')
    title = f"건축법령 월간 브리핑 {it['vol']} · {month_label(it['month'])}"
    link = lambda x, label: (f'<a href="{x["month"]}.html">{label}</a>' if x else f'<a class="dis">{label}</a>')
    bar = ('<div class="bar"><a href="../index.html">← <span class="t">발행 </span>목록</a>' + link(prev, '‹<span class="t"> 이전 호</span>') + link(nxt, '<span class="t">다음 호 </span>›') +
           '<span class="sp"></span>' + VIEWER_CONTROLS + '<span class="sp"></span>' +
           '<button class="prt" onclick="print()">인쇄 · PDF 저장</button></div>\n')
    return (ISSUE_HEAD.format(title=E(title), fontface=FONTFACE.format(F='../fonts'), viewer_css=VIEWER_CSS) + bar +
            '<div class="wrap"><div class="sheet" id="sheet">\n<!-- ISSUE:BEGIN -->\n' + frag.strip() +
            '\n<!-- ISSUE:END -->\n' + ISSUE_TAIL)


# ---------------------------------------------------------------- 갑지 (발행 목록)
COVER_CSS = '''
:root{--ink:#16181d;--sub:#5b616b;--line:#dfe3e8;--blue:#0b62d6;--red:#d93a2f}
*{box-sizing:border-box}
html,body{margin:0;background:#f3f4f6;color:var(--ink);font-family:'CJ ONLYONE','Malgun Gothic',sans-serif;word-break:keep-all}
.page{max-width:1040px;margin:0 auto;padding:28px 20px 40px}
header{display:flex;align-items:flex-end;gap:16px;border-bottom:3px solid var(--ink);padding-bottom:12px}
header .t1{font-size:28px;font-weight:800;color:var(--blue);letter-spacing:-.02em}
header .t2{font-size:14px;color:var(--sub);margin-top:4px}
header img{height:34px;margin-left:auto}
.ptitle{display:none}
.latest{margin-top:20px;background:#fff;border:1px solid var(--line);border-radius:10px;padding:18px 20px;display:flex;gap:20px;align-items:center}
.latest .k{font-size:13px;color:var(--sub)}
.latest .h{font-size:21px;font-weight:800;margin:4px 0 6px;line-height:1.3}
.latest .s{font-size:14px;color:#3a3f47;line-height:1.55}
.latest a.go{flex:none;background:var(--ink);color:#fff;text-decoration:none;border-radius:8px;padding:11px 18px;font-size:15px;font-weight:700}
.tools{display:flex;gap:10px;align-items:center;margin:22px 0 10px;flex-wrap:wrap}
.tools h2{font-size:18px;font-weight:800;margin:0 auto 0 0}
.tools input{font:inherit;font-size:14px;border:1px solid #c9ced6;border-radius:8px;padding:8px 12px;width:260px;max-width:100%}
.tools button{font:inherit;font-size:14px;background:#fff;border:1px solid #c9ced6;border-radius:8px;padding:8px 12px;cursor:pointer}
table{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border:1px solid #c9ced6;border-radius:10px;overflow:hidden;font-size:14px;line-height:1.5}
th{background:#eef0f3;text-align:left;font-weight:700;padding:9px 12px;white-space:nowrap}
td{padding:10px 12px;border-top:1px solid var(--line);vertical-align:top}
td.vol{font-weight:800;white-space:nowrap}
td.vol span{display:block;font-weight:400;color:var(--sub);font-size:13px}
td.topic a{color:var(--ink);font-weight:700;text-decoration:none;font-size:15px}
td.topic a:hover{text-decoration:underline}
td.topic div{color:#3a3f47;font-size:13px;margin-top:3px}
td.law{color:#3a3f47;font-size:13px}
td.eff{white-space:nowrap}
.st{display:inline-block;margin-top:4px;font-size:12px;font-weight:700;border-radius:4px;padding:1px 7px}
.st.soon{background:#fdecea;color:#b3261e}
.st.on{background:#eef0f3;color:#3a3f47}
.pre{display:inline-block;font-size:12px;font-weight:700;color:#8a5200;background:#fff3df;border-radius:4px;padding:1px 7px;margin-left:6px;vertical-align:2px}
td.go a{display:inline-block;white-space:nowrap;color:var(--blue);text-decoration:none;font-weight:700;border:1px solid #b9d0f2;border-radius:6px;padding:4px 10px;font-size:13px}
tr.hide{display:none}
.tools a.btn{font-size:14px;color:var(--ink);text-decoration:none;background:#fff;border:1px solid #c9ced6;border-radius:8px;padding:8px 12px}
.month{background:#fff;border:1px solid #c9ced6;border-radius:10px;overflow:hidden}
.month .fit{width:794px;margin:0 auto}
.empty{background:#fff;border:1px dashed #c9ced6;border-radius:10px;padding:28px;text-align:center;color:var(--sub)}
footer{margin-top:18px;font-size:13px;color:var(--sub);line-height:1.6}
@media (max-width:700px){
 header .t1{font-size:22px} header img{height:26px}
 .latest{flex-direction:column;align-items:stretch} .latest a.go{text-align:center}
 table,thead,tbody,tr,td{display:block} thead,th{display:none}
 table{border:none;background:none}
 tr{background:#fff;border:1px solid var(--line);border-radius:10px;margin-bottom:10px;padding:4px 0}
 td{border:none;padding:4px 14px}
 td.vol span{display:inline;margin-left:6px}
}
@page{size:A4 portrait;margin:14mm 14mm 12mm}
@media print{
 html,body{background:#fff}
 .page{max-width:none;padding:0}
 .latest,.tools,.month,td.go,th.go,.noprint{display:none!important}
 .ptitle{display:block;font-size:22px;font-weight:800;margin:16px 0 4px}
 .tools{margin:4px 0 8px}
 table{font-size:12px;border-radius:0}
 td.topic a{font-size:13px}
 td,th{padding:6px 8px}
 tr{break-inside:avoid}
}
'''


def month_section(it):
    """발행 목록과 연간 종합 사이: 그달에 게시한 호(가장 최근 호)의 본문을 그대로 보여 준다.
    호 본문의 표 · 글자 모양이 갑지 서식과 섞이지 않도록 별도 영역(shadow DOM)에 넣고, 좁은 화면에서는 폭에 맞춰 줄인다."""
    frag = open(os.path.join(ROOT, 'src', it['month'] + '.frag.html'), encoding='utf-8').read().replace('{IMG}', 'img')
    posted = f' · {kdate(it["posted"])} 게시' if it.get('posted') else ''
    href = f'issues/{it["month"]}.html'
    return (f'<div class="tools"><h2>{E(month_label(it["month"]))} <span style="font-size:14px;font-weight:400;color:#5b616b">{E(it["vol"])}{posted}</span></h2>'
            f'<a class="btn" href="{href}">크게 보기 · 인쇄</a></div>'
            f'<div class="month" id="month"><div class="fit"><template shadowrootmode="open">\n{frag.strip()}\n</template></div></div>'
            """<script>
(function(){const m=document.getElementById('month'),f=m.querySelector('.fit'),t=f.querySelector('template');
if(t){f.attachShadow({mode:'open'}).appendChild(t.content);t.remove()}
const fit=()=>{f.style.zoom=Math.min(1,m.clientWidth/794)};fit();addEventListener('resize',fit)})();
</script>""")


def cover(issues, preview, last_checked, annuals):
    rows = []
    for it in reversed(issues):  # 최신 호가 맨 위
        pre = ''
        search = ' '.join([it['vol'], month_label(it['month']), it['short'], it['summary'], it['law_short'], it.get('law', ''), *it.get('tags', [])])
        rows.append(
            f'<tr data-q="{E(search)}">'
            f'<td class="vol">{E(it["vol"])}<span>{E(month_label(it["month"]))}</span></td>'
            f'<td class="topic"><a href="issues/{it["month"]}.html">{E(it["short"])}</a>{pre}<div>{E(it["summary"])}</div></td>'
            f'<td class="law">{E(it["law_short"])}</td>'
            f'<td class="eff">{kdate(it["effective"])}<br><span class="st" data-eff="{it["effective"]}"></span></td>'
            f'<td class="go"><a href="issues/{it["month"]}.html">보기</a></td></tr>')
    latest = issues[-1] if issues else None
    latest_html = ''
    if latest:
        latest_html = (f'<div class="latest"><div style="flex:1"><div class="k">최신호 · {E(latest["vol"])} · {E(month_label(latest["month"]))}'
                       '</div>'
                       f'<div class="h">{E(latest["title"])}</div><div class="s">{E(latest["summary"])}</div></div>'
                       f'<a class="go" href="issues/{latest["month"]}.html">최신호 보기</a></div>')
    month_html = month_section(latest) if latest else ''
    if not latest and annuals:
        an = annuals[-1]
        latest_html = (f'<div class="latest"><div style="flex:1"><div class="k">연간 종합 · {an["year"]}년 · A4 가로 {an["pages"]}쪽</div>'
                       f'<div class="h">{E(an["title"])}</div><div class="s">{E(an["summary"])}</div></div>'
                       f'<a class="go" href="{an["file"]}">종합본 보기</a></div>')
    arows = ''.join(
        f'<tr data-q="{E(an["title"] + " " + an["summary"])}">'
        f'<td class="vol">{an["year"]}년<span>연간 종합</span></td>'
        f'<td class="topic"><a href="{an["file"]}">{E(an["title"])}</a><div>{E(an["summary"])}</div></td>'
        f'<td class="law">{E(an["scope"])}</td>'
        f'<td class="eff">{kdate(an["basis_date"])}</td>'
        f'<td class="go"><a href="{an["file"]}">보기</a></td></tr>' for an in reversed(annuals))
    annual_html = ('<div class="tools"><h2>연간 종합</h2></div><table><thead><tr><th>연도</th><th>제목 · 요약</th><th>범위</th><th>기준일</th><th class="go"></th></tr></thead><tbody>'
                   + arows + '</tbody></table>') if annuals else ''
    table = ('<table><thead><tr><th>호</th><th>주제 · 요약</th><th>근거</th><th>시행일</th><th class="go"></th></tr></thead><tbody>'
             + ''.join(rows) + '</tbody></table>') if rows else '<div class="empty">월간 호는 2027년 1월 초부터 매월 게시됩니다.</div>'
    title = '건축법령 월간 브리핑' + (' (미리보기)' if preview else '')
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
{FONTFACE.format(F='fonts')}
{COVER_CSS}
</style>
</head>
<body>
<div class="page">
  <header>
    <div><div class="t1">건축법령 월간 브리핑</div>
    <div class="t2">CJ대한통운 건설부문 기술팀 · 매월 초 게시 · 건축법 · 장애인등편의법 · 주차장법 · 녹색건축법 개정사항</div></div>
    <img src="img/logo.png" alt="CJ대한통운 건설부문">
  </header>
  {latest_html}
  <div class="ptitle">발행 목록 (갑지) · 총 {len(issues)}호</div>
  <div class="tools">
    <h2>발행 목록 <span style="font-size:14px;font-weight:400;color:#5b616b">총 {len(issues)}호</span></h2>
    <input id="q" type="search" placeholder="주제 · 조문 · 키워드 검색" aria-label="검색">
    <button onclick="print()">갑지 인쇄</button>
  </div>
  {table}
  {month_html}
  {annual_html}
  <footer>
    출처 : 국가법령정보센터(law.go.kr) 원문 · 제 · 개정문 대조. 마지막 법령 점검 : {kdate(last_checked)}<br>
    본 자료는 요약 참고자료이며, 적용 전 국가법령정보센터 원문을 확인하십시오. 문의 : 기술팀
  </footer>
</div>
{status_js()}
<script>
(function(){{const q=document.getElementById('q');if(!q)return;q.addEventListener('input',()=>{{const v=q.value.trim().toLowerCase();
document.querySelectorAll('tr[data-q]').forEach(tr=>{{tr.classList.toggle('hide',v&&!tr.dataset.q.toLowerCase().includes(v))}})}})}})();
</script>
</body>
</html>
'''


def build(kind):
    preview = kind == 'preview'
    out = os.path.join(ROOT, 'site') if kind == 'public' else os.path.join(ROOT, 'dist', 'preview')
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, 'issues'))
    shutil.copytree(os.path.join(ROOT, 'fonts'), os.path.join(out, 'fonts'))
    shutil.copytree(os.path.join(ROOT, 'img'), os.path.join(out, 'img'))
    shutil.copy(os.path.join(ROOT, 'src', 'viewer.js'), os.path.join(out, 'viewer.js'))
    # hidden: 준비본을 미리보기에서도 숨김 (발행되면 무시)
    issues = sorted([i for i in DATA['issues'] if (i['status'] == '발행') or (preview and not i.get('hidden'))], key=lambda i: i['month'])
    for n, it in enumerate(issues):
        prev = issues[n - 1] if n > 0 else None
        nxt = issues[n + 1] if n + 1 < len(issues) else None
        open(os.path.join(out, 'issues', it['month'] + '.html'), 'w', encoding='utf-8').write(issue_page(it, prev, nxt, preview))
    annuals = sorted(DATA.get('annual', []), key=lambda a: a['year'])
    os.makedirs(os.path.join(out, 'annual'), exist_ok=True)
    for an in annuals:
        h = open(os.path.join(ROOT, 'src', an['src']), encoding='utf-8').read()
        h = h.replace('<!--VIEWER_CONTROLS-->', VIEWER_CONTROLS).replace('/*VIEWER_CSS*/', VIEWER_CSS)
        open(os.path.join(out, an['file']), 'w', encoding='utf-8').write(h)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(cover(issues, preview, DATA['last_checked'], annuals))
    open(os.path.join(out, 'robots.txt'), 'w').write('User-agent: *\nDisallow: /\n')
    return out, len(issues)


if __name__ == '__main__':
    for k in ('public', 'preview'):
        print(k, *build(k))
