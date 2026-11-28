{
/* ---------- 링크로 열면 항상 맨 위에서 시작 ---------- */
try { if ('scrollRestoration' in history) history.scrollRestoration = 'manual'; } catch (e) {}
const toTop = () => { try { if (location.hash) history.replaceState(null, '', location.pathname + location.search); } catch (e) {} window.scrollTo(0, 0); };
toTop(); addEventListener('load', toTop); addEventListener('pageshow', toTop);
const isEditing = () => document.body.classList.contains('editing');

/* ---------- 사진 크게 보기 (나중에 추가한 사진 포함) ---------- */
const lb = document.querySelector('.lb'), li = lb.querySelector('img'), lp = lb.querySelector('p');
let list = [], at = 0;
const show = i => { at = (i + list.length) % list.length; li.src = list[at].src; li.alt = list[at].alt; lp.textContent = (list[at].alt ? list[at].alt + ' · ' : '') + (at + 1) + ' / ' + list.length; lb.classList.add('on'); };
const hide = () => lb.classList.remove('on');
document.addEventListener('click', e => {
  const ph = e.target.closest('.ph'); if (!ph || isEditing()) return;
  list = [...document.querySelectorAll('.ph img')].filter(im => im.offsetParent !== null);
  const i = list.indexOf(ph.querySelector('img')); if (i >= 0) show(i);
});
lb.querySelector('.x').addEventListener('click', hide);
lb.querySelector('.l').addEventListener('click', () => show(at - 1));
lb.querySelector('.r').addEventListener('click', () => show(at + 1));
lb.addEventListener('click', e => { if (e.target === lb) hide(); });
document.addEventListener('keydown', e => {
  if (!lb.classList.contains('on')) return;
  if (e.key === 'Escape') hide(); if (e.key === 'ArrowLeft') show(at - 1); if (e.key === 'ArrowRight') show(at + 1);
});

/* ---------- 옆으로 넘기는 사진 줄 ---------- */
document.querySelectorAll('.strip').forEach(st => {
  const rail = st.querySelector('.rail'), cnt = st.querySelector('.cnt');
  const figs = () => [...rail.children].filter(f => f.offsetParent !== null);
  let cur = 0;
  const go = i => { const fs = figs(); if (!fs.length) return; cur = Math.max(0, Math.min(fs.length - 1, i)); const f = fs[cur]; rail.scrollTo({ left: f.offsetLeft - rail.offsetLeft - (rail.clientWidth - f.clientWidth) / 2, behavior: 'smooth' }); };
  st.querySelector('.prev').addEventListener('click', () => go(cur - 1));
  st.querySelector('.next').addEventListener('click', () => go(cur + 1));
  const count = () => {
    const fs = figs(); const mid = rail.scrollLeft + rail.clientWidth / 2; let best = 0, d = 1e9;
    fs.forEach((f, i) => { const c = f.offsetLeft - rail.offsetLeft + f.clientWidth / 2; if (Math.abs(c - mid) < d) { d = Math.abs(c - mid); best = i; } });
    cur = best; cnt.textContent = (fs.length ? best + 1 : 0) + ' / ' + fs.length;
  };
  rail.addEventListener('scroll', count, { passive: true });
  st._count = count;
});
const recount = () => document.querySelectorAll('.strip').forEach(st => st._count && st._count());

/* ---------- 맨 위로 ---------- */
const topBtn = document.querySelector('.top');
addEventListener('scroll', () => topBtn.classList.toggle('on', scrollY > 900), { passive: true });
topBtn.addEventListener('click', () => scrollTo({ top: 0, behavior: 'smooth' }));
const progI = document.querySelector('.prog i');
const prog = () => { const h = document.documentElement.scrollHeight - innerHeight; progI.style.width = (h > 0 ? Math.min(100, scrollY / h * 100) : 0) + '%'; };
addEventListener('scroll', prog, { passive: true }); addEventListener('resize', prog); prog();


/* ---------- 편집 (페이지 주인만) ---------- */
const texts = [...document.querySelectorAll('[data-k]')];
const pics = [...document.querySelectorAll('img[data-pk]')];
const base = { t: {}, p: {} };
texts.forEach(el => base.t[el.dataset.k] = el.textContent);
pics.forEach(el => base.p[el.dataset.pk] = el.getAttribute('src'));
document.querySelectorAll('main section[id]').forEach(sec => {
  let i = 0;
  [...sec.children].forEach(ch => { if (ch.classList.contains('sh')) return; ch.dataset.b = sec.id + '.b' + (++i); });
});
let saved = { texts: {}, photos: {}, added: {}, layout: {} };
let work = null;           // 편집 중인 사본
let db = null, assets = null, ref = null;

const toast = (msg, ms = 2600) => { const t = document.querySelector('.toast'); t.textContent = msg; t.classList.add('on'); clearTimeout(toast.h); toast.h = setTimeout(() => t.classList.remove('on'), ms); };
const okUrl = u => typeof u === 'string' && (u.startsWith('/_blob/') || u.startsWith('https://'));
const clone = o => JSON.parse(JSON.stringify(o));
const clean = d => ({
  texts: d && typeof d.texts === 'object' && d.texts ? d.texts : {},
  photos: d && typeof d.photos === 'object' && d.photos ? d.photos : {},
  added: d && typeof d.added === 'object' && d.added ? d.added : {},
  layout: d && typeof d.layout === 'object' && d.layout ? d.layout : {}
});

const applyTexts = s => texts.forEach(el => {
  const k = el.dataset.k; const v = typeof s.texts[k] === 'string' ? s.texts[k] : base.t[k];
  if (el.textContent !== v) el.textContent = v;
  el.classList.toggle('gone', v.trim() === '');
  el.classList.toggle('nl', /\n\s*\n/.test(v));
});
const applyPhotos = s => pics.forEach(el => {
  const k = el.dataset.pk, v = s.photos[k];
  const removed = v === '';
  const src = okUrl(v) ? v : base.p[k];
  if (el.getAttribute('src') !== src) el.setAttribute('src', src);
  el.closest('figure').classList.toggle('gone', removed);
});
const renderAdded = s => {
  document.querySelectorAll('figure.added').forEach(n => n.remove());
  Object.keys(s.added).forEach(sec => {
    const host = document.getElementById(sec); const arr = Array.isArray(s.added[sec]) ? s.added[sec] : [];
    if (!host) return;
    arr.forEach((it, i) => {
      if (!it || !okUrl(it.url)) return;
      const f = document.createElement('figure'); f.className = 'photo added'; f.dataset.b = 'a:' + it.url;
      const b = document.createElement('button'); b.type = 'button'; b.className = 'ph'; b.setAttribute('aria-label', '사진 크게 보기');
      const im = document.createElement('img'); im.src = it.url; im.alt = it.cap || ''; im.loading = 'lazy';
      b.appendChild(im); f.appendChild(b);
      const cap = document.createElement('figcaption'); cap.textContent = it.cap || ''; cap.dataset.ak = sec + ':' + i;
      if (!it.cap) cap.classList.add('gone');
      f.appendChild(cap);
      if (isEditing()) decorateAdded(f, cap, sec, i);
      const addBtn = host.querySelector(':scope > .ebtn.add');
      host.insertBefore(f, addBtn || null);
    });
  });
};
const applyLayout = s => {
  Object.keys(s.layout || {}).forEach(sec => {
    const host = document.getElementById(sec); const ids = s.layout[sec];
    if (!host || !Array.isArray(ids)) return;
    const blocks = [...host.querySelectorAll(':scope > [data-b]')];
    const byId = new Map(blocks.map(b => [b.dataset.b, b]));
    const ordered = ids.map(id => byId.get(id)).filter(Boolean);
    const rest = blocks.filter(b => !ordered.includes(b));
    const addBtn = host.querySelector(':scope > .ebtn.add');
    [...ordered, ...rest].forEach(b => host.insertBefore(b, addBtn || null));
  });
};
const applyAll = s => { applyTexts(s); applyPhotos(s); renderAdded(s); applyLayout(s); recount(); };

const bar = document.querySelector('.editbar'), editBtn = document.querySelector('.editbtn'), pick = document.querySelector('.filepick');
let onPicked = null;
const askFile = cb => { onPicked = cb; pick.value = ''; pick.click(); };
pick.addEventListener('change', async () => {
  const f = pick.files && pick.files[0]; if (!f || !onPicked || !assets) return;
  const cb = onPicked; onPicked = null; toast('사진 올리는 중…', 30000);
  try { const r = await assets.upload(f); cb(r.url); toast('사진을 넣었어요. 다 고치면 저장을 눌러 주세요'); }
  catch (e) { toast('사진을 올리지 못했어요. 다시 해 주세요'); }
});
const mkBtn = (label, cls, fn) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'ebtn ' + cls; b.textContent = label; b.addEventListener('click', e => { e.preventDefault(); e.stopPropagation(); fn(b); }); return b; };
const editable = el => { try { el.contentEditable = 'plaintext-only'; } catch (e) {} if (el.contentEditable !== 'plaintext-only') el.contentEditable = 'true'; };

function decorateAdded(f, cap, sec, i) {
  editable(cap); cap.classList.remove('gone');
  if (!cap.textContent) cap.dataset.ph = '사진 설명 (비워 두면 안 보여요)';
  const tools = document.createElement('div'); tools.className = 'etools';
  tools.appendChild(mkBtn('사진 빼기', '', () => { syncLayout(); work.added[sec].splice(i, 1); syncAddedCaps(); renderAdded(work); applyLayout(work); }));
  f.appendChild(tools);
}
function syncAddedCaps() {
  document.querySelectorAll('.added figcaption[data-ak]').forEach(c => {
    const [sec, i] = c.dataset.ak.split(':'); const it = work.added[sec] && work.added[sec][+i];
    if (it) it.cap = c.textContent.replace(/ /g, ' ').trim();
  });
}

const enter = () => {
  work = clone(saved);
  document.body.classList.add('editing'); bar.hidden = false; editBtn.hidden = true;
  texts.forEach(el => { editable(el); el.classList.remove('gone-view'); });
  pics.forEach(im => {
    const f = im.closest('figure'); const k = im.dataset.pk;
    const tools = document.createElement('div'); tools.className = 'etools';
    if (assets) tools.appendChild(mkBtn('사진 바꾸기', '', () => askFile(url => { work.photos[k] = url; im.setAttribute('src', url); f.classList.remove('gone'); })));
    tools.appendChild(mkBtn(f.classList.contains('gone') ? '다시 넣기' : '사진 빼기', 'rm', b => {
      const gone = !f.classList.contains('gone');
      f.classList.toggle('gone', gone); b.textContent = gone ? '다시 넣기' : '사진 빼기';
      if (gone) work.photos[k] = ''; else if (work.photos[k] === '') delete work.photos[k];
    }));
    f.appendChild(tools);
  });
  if (assets) document.querySelectorAll('main section[id]').forEach(sec => {
    const b = mkBtn('+ 이 꼭지에 사진 추가', 'add', () => askFile(url => {
      syncAddedCaps();
      (work.added[sec.id] = Array.isArray(work.added[sec.id]) ? work.added[sec.id] : []).push({ url, cap: '' });
      syncLayout(); renderAdded(work); applyLayout(work); sec.appendChild(b);
    }));
    sec.appendChild(b);
  });
  renderAdded(work);
  document.querySelectorAll('main section[id]').forEach(sec => { const b = sec.querySelector(':scope > .ebtn.add'); if (b) sec.appendChild(b); });
  toast('글자를 눌러 고쳐요. 글자를 다 지우면 그 줄은 빠져요');
};
const syncLayout = () => {
  if (!work) return;
  document.querySelectorAll('main section[id]').forEach(sec => {
    work.layout[sec.id] = [...sec.querySelectorAll(':scope > [data-b]')].map(b => b.dataset.b);
  });
};
let selBlk = null;
const select = blk => { if (selBlk) selBlk.classList.remove('sel'); selBlk = blk; if (blk) blk.classList.add('sel'); upB.disabled = downB.disabled = !blk; };
const move = dir => {
  if (!selBlk) return;
  const sec = selBlk.parentElement;
  const sib = dir < 0 ? selBlk.previousElementSibling : selBlk.nextElementSibling;
  if (!sib || !sib.dataset.b) { toast(dir < 0 ? '이 꼭지의 맨 위예요' : '이 꼭지의 맨 아래예요'); return; }
  if (dir < 0) sec.insertBefore(selBlk, sib); else sec.insertBefore(sib, selBlk);
  syncLayout(); recount();
  selBlk.scrollIntoView({ block: 'center', behavior: 'smooth' });
};
const ebBtns = bar.querySelector('.eb-btns');
const upB = document.createElement('button'); upB.type = 'button'; upB.className = 'eb-move'; upB.textContent = '↑ 위로'; upB.disabled = true;
const downB = document.createElement('button'); downB.type = 'button'; downB.className = 'eb-move'; downB.textContent = '↓ 아래로'; downB.disabled = true;
upB.addEventListener('mousedown', e => e.preventDefault()); downB.addEventListener('mousedown', e => e.preventDefault());
upB.addEventListener('click', () => move(-1)); downB.addEventListener('click', () => move(1));
ebBtns.prepend(downB); ebBtns.prepend(upB);
bar.querySelector('.eb-msg').textContent = '글자를 눌러 고치고, 글·사진을 누른 뒤 ↑↓로 자리를 옮겨요';
document.addEventListener('pointerdown', e => {
  if (!isEditing() || e.target.closest('.editbar')) return;
  const blk = e.target.closest('main section[id] > [data-b]'); if (blk) select(blk);
}, true);
document.addEventListener('focusin', e => {
  if (!isEditing()) return;
  const blk = e.target.closest && e.target.closest('main section[id] > [data-b]'); if (blk) select(blk);
});
const leave = () => {
  select(null);
  document.body.classList.remove('editing'); bar.hidden = true; editBtn.hidden = false;
  texts.forEach(el => el.removeAttribute('contenteditable'));
  document.querySelectorAll('.etools, .ebtn.add').forEach(b => b.remove());
  work = null;
};
document.addEventListener('click', e => { if (isEditing() && e.target.closest('main a')) e.preventDefault(); }, true);

bar.querySelector('.eb-cancel').addEventListener('click', () => { leave(); applyAll(saved); toast('바꾼 내용을 되돌렸어요'); });
bar.querySelector('.eb-save').addEventListener('click', async () => {
  syncAddedCaps();
  syncLayout();
  const next = { texts: {}, photos: {}, added: {}, layout: {} };
  texts.forEach(el => { const k = el.dataset.k; const v = el.textContent.replace(/ /g, ' ').replace(/\n{3,}/g, '\n\n').trim(); if (v !== base.t[k].trim()) next.texts[k] = v; });
  Object.keys(work.photos).forEach(k => { const v = work.photos[k]; if (v === '' || (okUrl(v) && v !== base.p[k])) next.photos[k] = v; });
  Object.keys(work.added).forEach(sec => { const arr = (work.added[sec] || []).filter(it => it && okUrl(it.url)); if (arr.length) next.added[sec] = arr; });
  const defOrder = sec => [...document.getElementById(sec).querySelectorAll(':scope > [data-b]')].map(b => b.dataset.b).filter(id => !id.startsWith('a:')).sort((x, y) => (+x.split('.b')[1]) - (+y.split('.b')[1]));
  Object.keys(work.layout).forEach(sec => {
    const cur = work.layout[sec].filter(id => id.startsWith('a:') ? (next.added[sec] || []).some(it => 'a:' + it.url === id) : true);
    const plain = cur.filter(id => !id.startsWith('a:'));
    const addedAtEnd = cur.slice(0, plain.length).every(id => !id.startsWith('a:'));
    const isDefault = plain.join() === defOrder(sec).join() && addedAtEnd;
    if (!isDefault) next.layout[sec] = cur;
  });
  const btn = bar.querySelector('.eb-save'); btn.disabled = true; btn.textContent = '저장 중…';
  try {
    await ref.set({ texts: next.texts, photos: next.photos, added: next.added, layout: next.layout, at: new Date().toISOString() });
    saved = next; leave(); applyAll(saved); toast('저장했어요');
  } catch (e) { toast('저장하지 못했어요. 잠시 뒤 다시 눌러 주세요'); }
  btn.disabled = false; btn.textContent = '저장';
});
editBtn.addEventListener('click', enter);

(async () => {
  if (!window.claude || typeof claude.use !== 'function') return;
  try {
    db = await claude.use('db');
    if (db) {
      ref = db.doc('letter/edits');
      const snap = await ref.get();
      if (snap.exists) { saved = clean(snap.data()); applyAll(saved); }
    }
    const user = await claude.use('user');
    const owner = user ? await user.isOwner() : false;
    if (owner && db) { assets = await claude.use('assets'); editBtn.hidden = false; }
  } catch (e) { /* 편집 기능 없이 읽기만 */ }
})();
}
