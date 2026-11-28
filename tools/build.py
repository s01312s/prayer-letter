# -*- coding: utf-8 -*-
# letter.md → index.html  (서식은 여기서 고정, 원고는 letter.md만 고치면 됨)
import re, html, os, json, sys, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ISSUE = os.path.abspath(sys.argv[1]); OUT = os.path.abspath(sys.argv[2]); IID = os.path.basename(ISSUE)
src = open(os.path.join(ISSUE, 'letter.md'), encoding='utf-8').read()
src = re.sub(r'<!--.*?-->', '', src, flags=re.S)
meta, body = {}, src
m = re.match(r'---\n(.*?)\n---\n', src, re.S)
if m:
    for line in m.group(1).splitlines():
        k, _, v = line.partition(':'); meta[k.strip()] = v.strip()
    body = src[m.end():]

def esc(s): return html.escape(s, quote=True)
def inline(s):
    s = esc(s)
    return re.sub(r'\[(.+?)\]\((https?://[^)]+)\)', r'<a href="\2">\1</a>', s)
def size(name):
    try: return Image.open(os.path.join(ISSUE, 'img', name + '.jpg')).size
    except Exception: return (4, 3)

# 편집 키: 꼭지 id + 순번 (원고 순서가 같으면 키도 같음)
cur_sec = ['top']; cnt = {}
def key(kind='t'):
    s = cur_sec[0]; c = (s, kind); cnt[c] = cnt.get(c, 0) + 1
    return f'{s}.{kind}{cnt[c]}'
def K(kind='t'): return f' data-k="{key(kind)}"'

PLAY = '<span class="play" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22"><path d="M8 5v14l11-7z" fill="#fff"/></svg></span>'
out = []
seasons = []
buf = {'photo': [], 'video': [], 'insta': [], 'three': [], 'hello': []}

def fig(name, cap):
    w, h = size(name)
    return (f'<figure><button class="ph" type="button" aria-label="사진 크게 보기"><img src="img/{name}.jpg" alt="{esc(cap)}" width="{w}" height="{h}" loading="lazy" data-pk="{key("p")}"></button>'
            f'<figcaption{K("c")}>{esc(cap)}</figcaption></figure>')

def flush(skip=None):
    for k in list(buf):
        if k == skip or not buf[k]: continue
        items = buf[k]
        if k == 'photo':
            figs = [fig(n, c) for n, c in items]
            if len(figs) == 1: out.append('<div class="photo">' + figs[0] + '</div>')
            else:
                out.append('<div class="strip"><div class="rail">' + ''.join(figs) + '</div>'
                           '<div class="nav"><button type="button" class="prev" aria-label="이전 사진">‹</button>'
                           f'<span class="cnt">1 / {len(figs)}</span><button type="button" class="next" aria-label="다음 사진">›</button></div></div>')
        elif k == 'video':
            cards = ''.join(f'<a class="vid" href="https://youtu.be/{v}"><span class="thumb"><img src="img/yt_{v}.jpg" alt="" width="960" height="540" loading="lazy">{PLAY}</span>'
                            f'<span class="vt">{esc(t)}</span><span class="vc">YouTube{(" · " + esc(c)) if c else ""}</span></a>' for v, t, c in items)
            out.append(f'<div class="vids n{min(len(items), 2)}">{cards}</div>')
        elif k == 'insta':
            cards = ''.join(f'<a class="ig" href="{esc(u)}"><img src="img/{th}.jpg" alt="" width="56" height="56" loading="lazy"><span><span class="il">Instagram</span>{esc(t)}</span><span class="arr" aria-hidden="true">↗</span></a>' for u, t, th in items)
            out.append(f'<div class="igs">{cards}</div>')
        elif k == 'three':
            lis = ''.join(f'<li><a href="{esc(h)}">{esc(t)}</a></li>' for t, h in items)
            out.append(f'<nav class="three" aria-label="올해 가장 나누고 싶은 이야기"><p class="three-h">올해 가장 나누고 싶은 이야기</p><ol>{lis}</ol></nav>')
        elif k == 'hello':
            out.append(''.join(f'<p class="hello"{K()}>{esc(x)}</p>' for x in items))
        buf[k] = []

def para(cls, text):
    res = []
    for part in [x.strip() for x in re.split(r'\n\s*\n', text) if x.strip()]:
        ls = [l.strip() for l in part.split('\n')]
        verse = len(ls) >= 3 and max(len(l) for l in ls) <= 26
        c = ' '.join(x for x in [cls, 'verse' if verse else ''] if x)
        res.append(f'<p{(" class=" + chr(34) + c + chr(34)) if c else ""}{K()}>{inline(chr(10).join(ls))}</p>')
    return ''.join(res)
lines = body.strip('\n').split('\n')
i, section_open = 0, False
def close_sec():
    global section_open
    if section_open: out.append('</section>'); section_open = False
while i < len(lines):
    ln = lines[i].rstrip().replace('\\n', '\n'); i += 1
    if not ln.strip(): continue
    if ln.startswith('@'):
        cmd, _, rest = ln.partition(' ')
        parts = [p.strip() for p in rest.split('|')]
        c = cmd[1:]
        if c in buf:
            flush(c)
            if c == 'photo': buf[c].append((parts[0], parts[1] if len(parts) > 1 else ''))
            elif c == 'video': buf[c].append((parts[0], parts[1], parts[2] if len(parts) > 2 else ''))
            elif c == 'insta': buf[c].append((parts[0], parts[1], parts[2]))
            elif c == 'three': buf[c].append((parts[0], parts[1]))
            elif c == 'hello': buf[c].append(rest)
            continue
        flush()
        if c == 'big': out.append(f'<p class="big"{K()}>{esc(rest)}</p>')
        elif c == 'season':
            close_sec()
            if out and out[-1] == '<hr>': out.pop()
            seasons.append(parts[0]); out.append(f'<div class="season" data-s="{parts[0].lower().replace(" ", "-")}" id="s-{parts[0].lower().replace(" ", "-")}"><span class="s-en">{esc(parts[0])}</span><span class="s-ko">{esc(parts[1]) if len(parts) > 1 else ""}</span></div>')
        elif c == 'link': out.append(f'<p class="lk"><a class="btn" href="{esc(parts[1])}">{esc(parts[0])} <span aria-hidden="true">↗</span></a></p>')
        elif c == 'support': out.append(f'<div class="support"><p{K()}>{esc(parts[0])}</p><a class="btn fill" href="{esc(parts[1])}">정기 후원하기 <span aria-hidden="true">↗</span></a></div>')
        elif c == 'sign': out.append(f'<p class="sign"{K()}>{esc(rest)}</p>')
        elif c == 'end': out.append(f'<p class="end"{K()}>{esc(rest)}</p>')
        continue
    flush()
    if ln.strip() == '---':
        close_sec(); out.append('<hr>'); continue
    if ln.startswith('## '):
        t = ln[3:]; sid = ''
        mm = re.search(r'\s*\{#([\w-]+)\}\s*$', t)
        if mm: sid = mm.group(1); t = t[:mm.start()]
        title, _, when = t.partition('|')
        close_sec(); cur_sec[0] = sid or f's{len(out)}'
        out.append(f'<section id="{sid}"' + (f' data-s="{seasons[-1].lower().replace(" ", "-")}"' if seasons else '') + '><div class="sh">'+f'<h2{K("h")}>{esc(title.strip())}</h2>' + (f'<p class="when"{K()}>{esc(when.strip())}</p>' if when.strip() else '') + '</div>')
        section_open = True; continue
    if ln.startswith('> '):
        out.append(f'<blockquote{K()}>{inline(ln[2:])}</blockquote>'); continue
    if re.match(r'\d+\. ', ln):
        items = [ln]
        while i < len(lines) and re.match(r'\d+\. ', lines[i]): items.append(lines[i]); i += 1
        out.append('<ol class="pray">' + ''.join(f'<li{K()}>{inline(re.sub(r"^[0-9]+[.] ", "", x))}</li>' for x in items) + '</ol>'); continue
    if ln.startswith('- '):
        items = [ln]
        while i < len(lines) and lines[i].startswith('- '): items.append(lines[i]); i += 1
        def li(x):
            x = x[2:]; a, sep, b = x.partition(' : ')
            return f'<li><b>{inline(a)}</b><span{K()}>{inline(b)}</span></li>' if sep else f'<li{K()}>{inline(x)}</li>'
        out.append('<ul class="feat">' + ''.join(li(x) for x in items) + '</ul>'); continue
    if ln.startswith('**') and ln.endswith('**'):
        out.append(para('heart', ln[2:-2])); continue
    if ln.startswith('*') and ln.endswith('*') and not ln.startswith('**'):
        out.append(para('sub', ln[1:-1])); continue
    if ln.lower().startswith(('ps.', 'feat.')):
        out.append(para('ps', ln)); continue
    out.append(para('', ln))
flush(); close_sec()
jump = '' if not seasons else '<nav class="jump" aria-label="바로 가기">' + ''.join(f'<a href="#s-{s.lower().replace(" ", "-")}">{esc(s)}</a>' for s in seasons) + '<a class="jk" href="#prayer">기도 제목</a></nav>'
out = [o + jump if o.startswith('<p class="big"') else o for o in out]

cover, _, cover_cap = meta.get('cover', '').partition('|')
cover = cover.strip(); cw, ch = size(cover)
title = meta.get('title', '기도 편지')

CSS = open(os.path.join(HERE, 'style.css'), encoding='utf-8').read()
THEME = os.environ.get('THEME', 'v2')  # 예전 모양으로 돌리려면 THEME=v1
if THEME == 'v1': THEME = ''
if THEME: CSS += open(os.path.join(HERE, f'style-{THEME}.css'), encoding='utf-8').read()
EDIT = os.environ.get('EDIT') == '1'
JS = open(os.path.join(HERE, 'page.js'), encoding='utf-8').read()
if not EDIT: JS = JS[:JS.index('/* ---------- 편집')] + '}\n'

EDIT_HTML = '<div class="editbar" hidden>\n  <p class="eb-msg">편집 중 · 글자를 눌러 고치고, 사진은 ‘사진 바꾸기’로 바꿔요</p>\n  <div class="eb-btns"><button type="button" class="eb-cancel">취소</button><button type="button" class="eb-save">저장</button></div>\n</div>\n<button class="editbtn" type="button" hidden>편집</button>\n<p class="toast" role="status" aria-live="polite"></p>\n<input class="filepick" type="file" accept="image/*" hidden>\n' if EDIT else '<p class="toast" role="status" aria-live="polite"></p>\n'
SITE = os.environ.get('SITE_URL', '')
DESC = meta.get('desc', '정현민 간사 가정의 기도 편지')
PREV = os.environ.get('PREV', ''); NEXT = os.environ.get('NEXT', '')
def navlink(v, cls, arrow):
    if not v: return f'<span class="{cls}"></span>'
    i, _, lab = v.partition('|')
    return f'<a class="{cls}" href="../{i}/"><small>{arrow}</small>{esc(lab)}</a>'
SHARE = open(os.path.join(HERE, 'share.html'), encoding='utf-8').read()
ISSUENAV = '<nav class="inav" aria-label="다른 호">' + navlink(PREV, 'pv', '← 이전 호') + '<a class="all" href="../">모든 편지</a>' + navlink(NEXT, 'nx', '다음 호 →') + '</nav>'
PRET = '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">' if THEME else ''
OG = (f'<meta property="og:site_name" content="PRAYER LETTER"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:type" content="article"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(DESC)}"><meta property="og:image" content="{SITE}thumb.jpg"><meta property="og:url" content="{SITE}"><meta name="twitter:card" content="summary_large_image">' if SITE else '')
page = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<link rel="artifact-thumbnail" href="thumb.jpg">
{OG}
<meta name="description" content="{esc(DESC)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Nanum+Pen+Script&family=Noto+Sans+KR:wght@400;500;700;800&family=Noto+Serif+KR:wght@600;700&display=swap" rel="stylesheet">
{PRET}
<style>{CSS}</style>
</head>
<body>
<main>
<header class="mast">
<p class="topbar"><a href="../">PRAYER LETTER</a><span>{esc(meta.get('issue', ''))}</span></p>
<p class="kicker">예수전도단 대구 · YMK<span aria-hidden="true"> · </span>정현민 간사 가정</p>
<p class="logo" aria-hidden="true">PRAYER LETTER <span>{esc(meta.get('year', ''))}</span></p>
<h1 data-k="top.title">{esc(title)}</h1>
<p class="date" data-k="top.date">{esc(meta.get('date', ''))}</p>
</header>
<figure class="cover"><button class="ph" type="button" aria-label="사진 크게 보기"><img src="img/{cover}.jpg" alt="{esc(cover_cap.strip())}" width="{cw}" height="{ch}" data-pk="top.cover"></button><figcaption data-k="top.covercap">{esc(cover_cap.strip())}</figcaption></figure>
{chr(10).join(out)}
{SHARE}
{ISSUENAV}
</main>
<div class="prog" aria-hidden="true"><i></i></div>
<button class="top" type="button" aria-label="맨 위로">↑</button>
{EDIT_HTML}<div class="lb" role="dialog" aria-label="사진 크게 보기"><img alt=""><p></p><div><button class="l" type="button" aria-label="이전 사진">←</button><button class="x" type="button">닫기</button><button class="r" type="button" aria-label="다음 사진">→</button></div></div>
<script>{JS}</script>
</body>
</html>
'''
os.makedirs(os.path.join(OUT, IID, 'img'), exist_ok=True)
open(os.path.join(OUT, IID, 'index.html'), 'w', encoding='utf-8').write(page)
shutil.copy(os.path.join(ISSUE, 'letter.md'), os.path.join(OUT, IID, 'letter.md'))
used = sorted(set(re.findall(r'img/([\w-]+)\.jpg', page)))
missing = []
for u in used:
    p = os.path.join(ISSUE, 'img', u + '.jpg')
    if os.path.exists(p): shutil.copy(p, os.path.join(OUT, IID, 'img', u + '.jpg'))
    else: missing.append(u)
im = Image.open(os.path.join(ISSUE, 'img', cover + '.jpg')).convert('RGB'); w, h = im.size
tw, th = (w, int(w * 630 / 1200)) if h >= w * 630 / 1200 else (int(h * 1200 / 630), h)
x0, y0 = (w - tw) // 2, int((h - th) * 0.45)
card = im.crop((x0, y0, x0 + tw, y0 + th)).resize((1200, 630), Image.LANCZOS)
try:
    if meta.get('card') == 'plain': raise Exception('plain 지정')  # 카톡 등 링크 미리보기 카드: 아래쪽에 어두운 그라데이션 + 제호 (가운데 630px 안에 들어가게)
    from PIL import ImageDraw, ImageFont
    fp = os.path.join(HERE, 'fonts', 'Anton-Regular.ttf')
    grad = Image.new('L', (1, 630), 0)
    for y in range(630):
        t = max(0, (y - 300) / 330); grad.putpixel((0, y), int(215 * t ** 1.5))
    card = Image.composite(Image.new('RGB', (1200, 630), (0, 30, 54)), card, grad.resize((1200, 630)))
    d = ImageDraw.Draw(card)
    logo = 'PRAYER LETTER ' + meta.get('year', ''); f = ImageFont.truetype(fp, 92)
    while d.textlength(logo.strip(), font=f) > 590: f = ImageFont.truetype(fp, f.size - 2)
    d.text((600, 590), logo.strip(), font=f, fill=(255, 255, 255), anchor='ms')
    sub = meta.get('issue', '').upper(); fs = ImageFont.truetype(fp, 26)
    if sub and all(ord(c) < 128 or c == '·' for c in sub):
        d.text((600, 590 - f.size - 14), '  '.join(sub.split()), font=fs, fill=(255, 255, 255), anchor='ms')
except Exception as e: print('thumb plain', e)
card.save(os.path.join(OUT, IID, 'thumb.jpg'), quality=86)
print(IID, 'ok', len(page), 'images', len(used), 'missing', missing)
