# -*- coding: utf-8 -*-
# 네이버 블로그 글(post.json + 사진) → issues/<id>/letter.md
import json, re, os, sys, shutil
from PIL import Image
src, iid, title, date, cover, year, issue, desc = sys.argv[1:9]
d = json.load(open(os.path.join(src, 'post.json'), encoding='utf-8'))
dst = os.path.join('issues', iid); os.makedirs(os.path.join(dst, 'img'), exist_ok=True)
for f in os.listdir(src):
    if f.endswith('.jpg'):
        im = Image.open(os.path.join(src, f)).convert('RGB'); w, h = im.size
        mx = 960 if f.startswith('yt_') else 1400
        if w > mx: im = im.resize((mx, int(h * mx / w)), Image.LANCZOS)
        im.save(os.path.join(dst, 'img', f), quality=82, optimize=True, progressive=True)
BLOG = f"https://blog.naver.com/disciple84_/{d['no']}"
DATE = re.compile(r'\s*/?\s*\(\s*([^()]*\d{1,2}\.\d[^()]*)\)\s*$')
URL = re.compile(r'^https?://\S+$')
L = [f'---\ntitle: {title}\ndate: {date}\ncover: {cover}\nyear: {year}\nissue: {issue}\ndesc: {desc}\n---\n']
def add(x): L.append(x)
def hr():
    k = [x for x in L if x.strip()]
    if k and k[-1].strip() != '---' and not k[-1].startswith('---\ntitle'): add('---')
sec = [0]; started = [False]
def is_head(p, kind):
    t = p['t']
    if not t or URL.match(t) or kind == 'quotation': return False
    if kind == 'wrappingParagraph': return p['fs'] >= 24 and len(t) < 70 and bool(DATE.search(t))
    if p['fs'] in (24, 28, 30) and (t.startswith('*') or DATE.search(t)) and len(t) < 70: return True
    if p['fs'] == 30 and p['al'] == 'center' and len(t) < 30: return True
    return False
def clean(t):
    t = t.strip()
    if t.startswith('- '): t = t[2:]
    t = re.sub(r'^(\d+)\. ', r'\1) ', t)
    if t.startswith(('>', '@', '#')): t = '·' + t
    return t.replace('|', '/')
def flushp(buf, cls=''):
    buf = [clean(x) for x in buf if x.strip() and not URL.match(x.strip())]
    if not buf: return
    groups = ['\\n'.join(buf)]
    for g in groups:
        if g.startswith('*') and g.endswith('*') and len(g) > 1: g = g.strip('*').strip()
        if cls == 'sub': add(f'*{g.strip("*").strip()}*')
        else: add(g)
        add('')
prayer_next = False; tailmode = False; ENDS = []
for n, it in enumerate(d['items']):
    k = it['k']
    if k == 'horizontalLine':
        if it['l'] == 'line6': prayer_next = True
        else: hr()
        continue
    if k in ('image', 'imageStrip', 'imageGroup'):
        for f in it.get('imgs', []): add(f'@photo {f[:-4]} | ')
        add(''); continue
    if k == 'oembed' and it.get('yt'):
        add(f"@video {it['yt']} | {clean(re.split(r' I |#', it.get('title') or '영상 보기')[0].strip())} | "); add(''); continue
    if k == 'video':
        add(f"@link 영상 보기 (블로그 원문){' — ' + clean(it['title']) if it.get('title') else ''} | {BLOG}"); add(''); continue
    if k == 'oglink':
        u = it.get('url', '')
        if 'instagram.com' in u: add(f"@link Instagram에서 보기 | {u.split('?')[0]}"); add('')
        continue
    ps = it.get('p', [])
    pend = []
    if k == 'wrappingParagraph':
        pend = [f'@photo {f[:-4]} | ' for f in it.get('imgs', [])]
        ne = [p for p in ps if p['t']]
        if not (ne and is_head(ne[0], k)):
            for x in pend: add(x)
            add(''); pend = []
    if not started[0] and k in ('sectionTitle', 'text', 'quotation') and not any(is_head(p, k) for p in ps):
        txt = [p['t'] for p in ps if p['t']]
        if k == 'quotation': add('@big ' + ' '.join(txt)); add('')
        elif ps and ps[0]['c'] == '#9c9c9c': 
            for t in txt: add('@hello ' + t)
            add('')
        elif ps and ps[0]['c'] == '#700001': flushp(txt, 'sub')
        else: flushp(txt)
        continue
    if prayer_next:
        prayer_next = False; i = 0; tail = []
        for p in ps:
            t = p['t']
            if not t or URL.match(t): continue
            if p['al'] == 'right': tail.append(t)
            elif '미션 펀드' in t or t.startswith('('): pass
            else: i += 1; add(f'{i}. {clean(t)}')
        add(''); add('@support 미션 펀드를 통해 저희 가정의 정기 후원자가 되어주세요! | https://go.missionfund.org/s01312s'); add('')
        ENDS += tail; tailmode = True
        continue
    if tailmode:
        for p in ps:
            if p['t'] and p['al'] == 'right': ENDS.append(p['t'])
        continue
    if k == 'quotation':
        txt = [p['t'] for p in ps if p['t']]
        if ps and ps[0]['fs'] >= 30: add('@big ' + ' '.join(txt))
        elif it['l'].startswith('quotation_underline') or it['l'] == 'quotation_line': add('> ' + ' '.join(txt))
        else: flushp(txt); continue
        add(''); continue
    buf = []
    for p in ps:
        if is_head(p, k):
            flushp(buf); buf = []
            t = p['t'].lstrip('*').strip(); when = ''
            m = DATE.search(t)
            if m: when = m.group(1).strip(); t = t[:m.start()].strip().rstrip('/').strip()
            sec[0] += 1; started[0] = True
            sid = 'prayer' if 'title of prayer' in t.lower() else f's{sec[0]}'
            hr(); add(''); add(f'## {t} | {when} {{#{sid}}}' if when else f'## {t} {{#{sid}}}'); add('')
            for x in pend: add(x)
            if pend: add(''); pend = []
        elif not p['t']:
            flushp(buf); buf = []
        else: buf.append(p['t'])
    flushp(buf)
add(f'@link 블로그 원문 보기 | {BLOG}'); add('')
for t in ENDS: add('@end ' + t)
open(os.path.join(dst, 'letter.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print(iid, 'sections', sec[0])
