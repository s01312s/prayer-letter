# -*- coding: utf-8 -*-
# 모든 호를 다시 만들고 홈(목록)을 만든다:  python3 tools/build_all.py
import os, re, subprocess, sys, html, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs') if len(sys.argv) < 2 else os.path.abspath(sys.argv[1])
SITE = 'https://s01312s.github.io/prayer-letter/'
ids = sorted(d for d in os.listdir(os.path.join(ROOT, 'issues')) if os.path.exists(os.path.join(ROOT, 'issues', d, 'letter.md')))
def meta(i):
    s = open(os.path.join(ROOT, 'issues', i, 'letter.md'), encoding='utf-8').read()
    m = re.match(r'---\n(.*?)\n---\n', s, re.S); d = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(':'); d[k.strip()] = v.strip()
    return d
M = {i: meta(i) for i in ids}
os.makedirs(OUT, exist_ok=True)
for n, i in enumerate(ids):
    env = dict(os.environ, SITE_URL=f'{SITE}{i}/',
               PREV=f"{ids[n-1]}|{M[ids[n-1]]['date']}" if n > 0 else '',
               NEXT=f"{ids[n+1]}|{M[ids[n+1]]['date']}" if n < len(ids) - 1 else '')
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'build.py'), os.path.join(ROOT, 'issues', i), OUT], env=env, check=True)
esc = lambda s: html.escape(s, quote=True)
new = ids[::-1]
def card(i, big=False):
    m = M[i]; cov = m['cover'].split('|')[0].strip()
    img = f'{i}/img/{cov}.jpg' if big else f'{i}/thumb.jpg'
    return (f'<a class="card{" big" if big else ""}" href="{i}/"><img src="{img}" alt="" loading="lazy">'
            f'<span class="no">{esc(m.get("issue", ""))}</span><span class="t">{esc(m["title"])}</span>'
            f'<span class="d">{esc(m["date"])}</span><span class="ds">{esc(m.get("desc", ""))}</span>'
            + ('<span class="btn">편지 읽기 →</span>' if big else '') + '</a>')
SHARE = open(os.path.join(ROOT, 'tools', 'share.html'), encoding='utf-8').read()
page = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>정현민 간사 가정의 기도 편지</title>
<meta name="description" content="예수전도단 대구 · YMK 정현민 간사 가정의 기도 편지 모음">
<meta property="og:site_name" content="PRAYER LETTER"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:type" content="website"><meta property="og:title" content="정현민 간사 가정의 기도 편지"><meta property="og:description" content="예수전도단 대구 · YMK 정현민 간사 가정의 기도 편지 모음"><meta property="og:image" content="{SITE}{new[0]}/thumb.jpg"><meta property="og:url" content="{SITE}"><meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Nanum+Pen+Script&family=Noto+Sans+KR:wght@400;700&family=Noto+Serif+KR:wght@700&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#16181b);--ink:light-dark(#191919,#e8e8e8);--strong:light-dark(#000,#fff);--sub:light-dark(#4d4d4d,#b4b4b4);--navy:light-dark(#004e82,#8cc4ec);--deep:light-dark(#003960,#b9dbf4);--red:light-dark(#ba0000,#ff8a80);--line:light-dark(#e8e8e8,#2c2f33)}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.8 "Pretendard Variable",Pretendard,"Noto Sans KR",system-ui,sans-serif;letter-spacing:-.008em;word-break:keep-all}}
main{{max-width:984px;margin:0 auto;padding:44px 22px 90px}}
.mast{{text-align:center;padding-bottom:26px;border-bottom:1px solid var(--strong)}}
.kicker{{color:var(--sub);font-size:13px;margin:0 0 14px}}
.logo{{font-family:Anton,sans-serif;font-size:clamp(50px,13vw,96px);line-height:.95;color:var(--deep);margin:0 0 14px}}
.tag{{font-weight:800;letter-spacing:-.02em;font-size:21px;color:var(--strong);margin:0;line-height:1.4}}
h2{{font-family:Anton,sans-serif;font-weight:400;font-size:26px;letter-spacing:.02em;color:var(--deep);margin:64px 0 18px;padding-bottom:8px;border-bottom:2px solid var(--deep)}}
.card{{display:block;text-decoration:none;color:inherit}}
.card img{{width:100%;height:auto;display:block;border-radius:4px;background:var(--line)}}
.no{{display:block;font-family:Anton,sans-serif;color:var(--red);font-size:15px;letter-spacing:.05em;margin:16px 0 4px}}
.t{{display:block;font-weight:800;letter-spacing:-.02em;font-size:21px;line-height:1.4;color:var(--strong)}}
.d{{display:block;color:var(--sub);font-size:14px;margin:4px 0 8px}}
.ds{{display:block;font-size:15px;line-height:1.7;color:var(--ink)}}
.big{{margin-top:34px}}
.big .t{{font-size:clamp(23px,5.6vw,30px)}}
.btn{{display:inline-flex;align-items:center;min-height:44px;margin-top:16px;padding:0 22px;border:1px solid var(--navy);border-radius:999px;font-weight:700;font-size:15px;color:var(--navy)}}
.past{{display:grid;gap:40px}}
.foot{{margin-top:72px;padding-top:22px;border-top:1px solid var(--line);text-align:center;color:var(--sub);font-size:14px}}
.foot a{{color:var(--navy);font-weight:700;text-decoration:none;margin:0 8px}}
@media(min-width:760px){{.past{{grid-template-columns:1fr 1fr;gap:36px}}.big{{display:grid;grid-template-columns:1.25fr 1fr;gap:36px;align-items:center}}.big img{{grid-row:1 / span 6}}.big .no{{margin-top:0;align-self:end}}.big .btn{{justify-self:start}}}}
a:focus-visible{{outline:2px solid var(--navy);outline-offset:3px}}
@supports not (color:light-dark(#000,#fff)){{:root{{--bg:#fff;--ink:#191919;--strong:#000;--sub:#4d4d4d;--navy:#004e82;--deep:#003960;--red:#ba0000;--line:#e8e8e8;--soft:#f5f6f7}}}}
</style>
</head>
<body>
<main>
<header class="mast">
<p class="kicker">예수전도단 대구 · YMK · 정현민 간사 가정</p>
<p class="logo">PRAYER LETTER</p>
<p class="tag">정현민 간사 가정의 기도 편지</p>
</header>
{card(new[0], True)}
<h2>지난 편지</h2>
<div class="past">{''.join(card(i) for i in new[1:])}</div>
{SHARE}
<p class="foot"><a href="https://go.missionfund.org/s01312s">정기 후원 안내 ↗</a><a href="https://www.instagram.com/disciple84_/">Instagram @disciple84_ ↗</a></p>
</main>
</body>
</html>
'''
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)
open(os.path.join(OUT, '.nojekyll'), 'w').close()
shutil.copy(os.path.join(OUT, new[0], 'thumb.jpg'), os.path.join(OUT, 'thumb.jpg'))
print('home ok', new)
