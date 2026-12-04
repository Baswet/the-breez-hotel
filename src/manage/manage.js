/* The Breez Hotel: content dashboard (demonstration).
   Edits content/site.json, the single source the website is built from. In this demonstration the draft, the published
   copy and the restore points live in this browser (localStorage) only; the public pages show them only to this browser,
   through ?preview=draft or ?preview=published (src/js/site.js). Production publishing is described in
   docs/CONTENT_MANAGEMENT.md. No guest data is read or stored here. */
(() => {
  'use strict';
  const KEY = { draft: 'breez-dash-draft', pub: 'breez-dash-published', hist: 'breez-dash-history', saved: 'breez-dash-saved' };
  const STATUS = ['confirmed', 'approved', 'listed', 'proposed', 'unknown'];
  const SHOWN = ['confirmed', 'approved', 'listed'];
  const STATUS_HELP = {
    confirmed: 'Supplied by the hotel. Shown on the site.',
    approved: 'Approved by the hotel. Shown on the site.',
    listed: 'Stated by booking platforms, not yet confirmed. Shown, worded "as listed".',
    proposed: 'A recommendation. Not shown until approved.',
    unknown: 'Not known. The site offers a WhatsApp question instead.'
  };
  const main = document.getElementById('main');
  const toastEl = document.querySelector('.toast');
  let server = null, photos = [], draft = null, pub = null;

  /* ---------- helpers ---------- */
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const clone = (o) => JSON.parse(JSON.stringify(o));
  const read = (k) => { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { return null; } };
  const write = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { toast('This browser could not save. Its storage may be full.'); return false; } };
  const kes = (n) => (n === 0 ? 'Included' : 'KES ' + Number(n).toLocaleString('en-GB'));
  const today = () => new Date().toISOString().slice(0, 10);
  const isShown = (f) => f && SHOWN.includes(f.status) && f.value !== null && f.value !== '' && (!f.from || f.from <= today()) && (!f.to || today() <= f.to);
  const step = (o, k) => (o == null ? o : Array.isArray(o) ? o.find((x) => x.id === k) : o[k]);
  const get = (root, path) => path.split('.').reduce(step, root);
  const label = (s) => s.replace(/_/g, ' ').replace(/^./, (c) => c.toUpperCase());
  let tt = 0;
  const toast = (msg) => { toastEl.textContent = msg; toastEl.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => toastEl.classList.remove('on'), 3200); };

  /* every {value, status} in the content, with its path */
  const facts = (o, path = '', out = []) => {
    if (o && typeof o === 'object') {
      if (!Array.isArray(o) && 'status' in o && 'value' in o) out.push({ path, f: o });
      else if (Array.isArray(o)) o.forEach((x) => facts(x, path + '.' + (x && x.id ? x.id : ''), out));
      else Object.keys(o).forEach((k) => { if (k !== 'photos') facts(o[k], path ? path + '.' + k : k, out); });
    }
    return out;
  };
  const nice = (path) => {
    const parts = path.split('.');
    const room = draft.rooms.find((r) => r.id === parts[1]);
    if (parts[0] === 'rooms' && room) return room.name + ' · ' + (parts[2] === 'rates' ? 'rate, ' + parts[3] + ' use' : label(parts[2]));
    const it = get(draft, parts.slice(0, 2).join('.'));
    if (it && (it.label || it.name)) return (it.label || it.name) + (parts[2] && parts[2] !== 'price' ? ' · ' + label(parts[2]) : '');
    const it3 = get(draft, parts.slice(0, 3).join('.'));
    if (it3 && (it3.label || it3.name)) return label(parts[0]) + ' · ' + (it3.label || it3.name);
    return parts.map(label).join(' · ');
  };

  /* ---------- saving ---------- */
  let st = 0;
  const saved = (text) => { document.querySelector('[data-savetext]').textContent = text; };
  const save = () => {
    clearTimeout(st); saved('Saving…');
    st = setTimeout(() => { if (write(KEY.draft, draft)) { const t = new Date(); write(KEY.saved, t.toISOString()); saved('Draft saved ' + t.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })); } }, 350);
  };

  /* ---------- widgets ---------- */
  const statusSel = (path, v) => `<select data-p="${esc(path)}" data-k="status" aria-label="Status">${STATUS.map((s) => `<option${s === v ? ' selected' : ''}>${s}</option>`).join('')}</select>`;
  const pill = (f) => `<span class="pill ${isShown(f) ? 'pill--on' : ''}" data-pill>${isShown(f) ? 'On the site' : 'Hidden'}</span>`;
  /* one editable fact: value, status, optional effective dates */
  const field = (lab, path, opt = {}) => {
    const f = get(draft, path); if (!f) return '';
    const type = opt.num ? 'number' : 'text';
    const val = f.value == null ? '' : f.value;
    return `<div class="fld" data-row="${esc(path)}">
      <label class="fld-l" for="v-${esc(path)}">${esc(lab)}</label>
      <div class="fld-v"><input id="v-${esc(path)}" type="${type}" ${opt.num ? 'min="0" step="50" inputmode="numeric"' : ''} value="${esc(val)}" data-p="${esc(path)}" data-k="value" placeholder="${opt.num ? 'KES' : 'Not set'}">
        ${opt.num && val !== '' ? `<small>${esc(kes(Number(val)))}</small>` : ''}${f.note ? `<small class="fld-n">${esc(f.note)}</small>` : ''}</div>
      <div class="fld-s">${statusSel(path, f.status)}${pill(f)}</div>
      ${opt.dates ? `<div class="fld-d"><label>From <input type="date" value="${esc(f.from || '')}" data-p="${esc(path)}" data-k="from"></label><label>Until <input type="date" value="${esc(f.to || '')}" data-p="${esc(path)}" data-k="to"></label></div>` : ''}
    </div>`;
  };
  const text = (lab, path, key, area) => {
    const o = get(draft, path); if (!o) return '';
    const v = esc(o[key] || ''); const id = `t-${esc(path)}-${key}`;
    return `<div class="txt"><label for="${id}">${esc(lab)}</label>${area ? `<textarea id="${id}" rows="3" data-p="${esc(path)}" data-k="${key}" data-plain>${v}</textarea>` : `<input id="${id}" type="text" value="${v}" data-p="${esc(path)}" data-k="${key}" data-plain>`}</div>`;
  };
  const head = (k, h, p) => `<header class="sh"><p class="sh-k">${k}</p><h1>${h}</h1>${p ? `<p class="sh-p">${p}</p>` : ''}</header>`;

  /* ---------- sections ---------- */
  const S = {};
  S.overview = () => {
    const all = facts(draft);
    const n = (s) => all.filter((x) => x.f.status === s).length;
    const waiting = all.filter((x) => x.f.status === 'proposed');
    const unknown = all.filter((x) => x.f.status === 'unknown');
    const changed = diff(pub, draft).length;
    return head('Overview', 'Good to see you.', 'What the website says today, and what is waiting for the hotel\'s decision.') + `
      <dl class="stats">
        <div><dt>On the site</dt><dd>${n('confirmed') + n('approved') + n('listed')}</dd><dd class="st-n">${n('confirmed') + n('approved')} confirmed or approved · ${n('listed')} as listed by booking platforms</dd></div>
        <div><dt>Awaiting approval</dt><dd>${waiting.length}</dd><dd class="st-n">Proposals from the market research. Hidden until approved.</dd></div>
        <div><dt>Unknown</dt><dd>${unknown.length}</dd><dd class="st-n">Visitors get a one-tap WhatsApp question instead.</dd></div>
        <div><dt>Unpublished changes</dt><dd>${changed}</dd><dd class="st-n"><a href="#publish">Review and publish</a></dd></div>
      </dl>
      <section class="blk"><h2>Awaiting approval</h2><p class="hint">Approving puts the value on the site at the next publish. Approve only what the hotel has agreed.</p>
        <ol class="queue">${waiting.map((x) => `<li><span class="q-t">${esc(nice(x.path))}</span><span class="q-v">${esc(typeof x.f.value === 'number' ? kes(x.f.value) : x.f.value)}</span><button type="button" class="btn btn--s" data-approve="${esc(x.path)}">Approve</button></li>`).join('') || '<li class="empty">Nothing is waiting.</li>'}</ol></section>
      <section class="blk"><h2>Still unknown</h2><ol class="queue queue--plain">${unknown.map((x) => `<li><span class="q-t">${esc(nice(x.path))}</span></li>`).join('')}</ol></section>`;
  };

  S.rooms = () => head('Rooms', 'The four rooms.', 'Names, descriptions, facts and photographs. Room categories match the hotel\'s own; add a new one only when the hotel has it.') +
    draft.rooms.map((r) => {
      const p = 'rooms.' + r.id;
      const own = photos.filter((x) => x.cat === 'rooms');
      return `<section class="blk room" id="room-${esc(r.id)}">
        <div class="room-h"><h2>${esc(r.name)}</h2><label class="sw"><input type="checkbox" data-p="${p}" data-k="published" data-bool ${r.published ? 'checked' : ''}> Published</label><label class="ord">Order <input type="number" min="1" max="9" value="${r.order}" data-p="${p}" data-k="order" data-plain data-num></label></div>
        <div class="grid2">${text('Name', p, 'name')}${text('Short line', p, 'tagline')}${text('Description', p, 'description', true)}${text('Best for', p, 'best_for', true)}</div>
        <h3>Facts</h3>
        ${['bed', 'sleeps', 'size', 'view', 'balcony', 'climate', 'bathroom', 'breakfast', 'extra_bed'].filter((k) => r[k]).map((k) => field(label(k === 'climate' ? 'air_conditioning' : k), `${p}.${k}`, { num: k === 'sleeps' })).join('')}
        <h3>Amenities</h3>
        <ul class="amen">${r.amenities.map((a, i) => `<li><input type="text" value="${esc(a.label)}" aria-label="Amenity" data-am="${esc(r.id)}" data-i="${i}" data-k="label">${`<select aria-label="Amenity status" data-am="${esc(r.id)}" data-i="${i}" data-k="status">${STATUS.map((s) => `<option${s === a.status ? ' selected' : ''}>${s}</option>`).join('')}</select>`}</li>`).join('')}</ul>
        <button type="button" class="btn btn--s btn--ghost" data-add-amen="${esc(r.id)}">Add an amenity</button>
        <h3>Photographs <small>(${r.photos.length} chosen, up to 4; the first leads)</small></h3>
        <div class="pick">${own.map((x) => `<button type="button" class="ph${r.photos.includes(x.k) ? ' on' : ''}" data-photo="${esc(x.k)}" data-room="${esc(r.id)}" aria-pressed="${r.photos.includes(x.k)}"><img src="../${esc(x.rel)}-800.webp" alt="${esc(x.alt)}" loading="lazy" width="160" height="120"><span>${r.photos.includes(x.k) ? r.photos.indexOf(x.k) + 1 : ''}</span></button>`).join('')}</div>
      </section>`;
    }).join('');

  S.pricing = () => head('Pricing', 'Rates and packages.', 'Per room per night, bed and breakfast, taxes included, in KES. A rate shows on the site only when approved and inside its dates; leave the dates empty for "from now on".') +
    `<section class="blk"><h2>Room rates</h2>${draft.rooms.map((r) => `<h3>${esc(r.name)}</h3>${Object.keys(r.rates).map((u) => field(label(u) + ' use', `rooms.${r.id}.rates.${u}`, { num: true, dates: true })).join('')}`).join('')}</section>
     <section class="blk"><h2>Meal plans</h2>${draft.meal_plans.map((m) => field(m.name, `meal_plans.${m.id}.price`, { num: true, dates: true })).join('')}</section>
     <section class="blk"><h2>Families and extra guests</h2>${draft.extras.map((m) => field(m.label, `extras.${m.id}.price`, { num: true, dates: true })).join('')}</section>`;

  S.hotel = () => head('Hotel information', 'Times, policies and the pools.', 'Anything not approved is replaced on the site by a WhatsApp question, so guests are never told a guess.') +
    `<section class="blk"><h2>Stay</h2>${draft.policies.map((x) => field(x.label, `policies.${x.id}`)).join('')}</section>
     <section class="blk"><h2>Pools</h2>${draft.pools.map((x) => field(x.label, `pools.${x.id}`)).join('')}</section>`;

  S.gallery = () => {
    const hidden = new Set(draft.gallery.hidden);
    const cats = [...new Set(photos.map((x) => x.cat))];
    return head('Gallery', 'Every photograph.', 'Hide a photograph from the gallery archive; it stays in the library. Illustrative stock photographs are marked and always credited.') +
      cats.map((c) => `<section class="blk"><h2>${esc(label(c))} <small>${photos.filter((x) => x.cat === c).length}</small></h2><div class="pick pick--g">${photos.filter((x) => x.cat === c).map((x) => `<button type="button" class="ph${hidden.has(x.k) ? ' off' : ' on'}" data-hide="${esc(x.k)}" aria-pressed="${!hidden.has(x.k)}" title="${esc(x.alt)}"><img src="../${esc(x.rel)}-800.webp" alt="${esc(x.alt)}" loading="lazy" width="160" height="120"><span>${hidden.has(x.k) ? 'Hidden' : x.stock ? 'Stock' : ''}</span></button>`).join('')}</div></section>`).join('');
  };

  S.dining = () => head('Dining', 'Hours and the menu.', 'Menu items appear on the Dining page once approved. Until then the page offers "Ask for today\'s menu".') +
    `<section class="blk"><h2>Hours</h2>${draft.dining.hours.map((x) => field(x.label, `dining.hours.${x.id}`)).join('')}</section>
     <section class="blk"><h2>Menu</h2>
       <ol class="menu">${draft.dining.menu.map((m, i) => `<li><input type="text" value="${esc(m.section || '')}" placeholder="Section" aria-label="Section" data-menu="${i}" data-k="section"><input type="text" value="${esc(m.name)}" placeholder="Dish" aria-label="Dish" data-menu="${i}" data-k="name"><input type="text" value="${esc(m.desc || '')}" placeholder="Description" aria-label="Description" data-menu="${i}" data-k="desc"><input type="number" min="0" step="50" value="${m.price && m.price.value != null ? m.price.value : ''}" placeholder="KES" aria-label="Price in KES" data-menu="${i}" data-k="price"><select aria-label="Status" data-menu="${i}" data-k="status">${STATUS.map((s) => `<option${s === m.status ? ' selected' : ''}>${s}</option>`).join('')}</select></li>`).join('') || '<li class="empty">No items yet. The kitchen supplies the menu.</li>'}</ol>
       <button type="button" class="btn btn--s btn--ghost" data-add-menu>Add a dish</button></section>`;

  S.events = () => head('Events', 'Occasions and packages.', 'Each occasion opens the event enquiry with its type chosen. Package prices appear only when approved.') +
    `<section class="blk"><h2>Occasions</h2>${draft.events.occasions.map((o) => `<div class="grid2">${text('Name', 'events.occasions.' + o.id, 'name')}${text('Description', 'events.occasions.' + o.id, 'desc', true)}</div>`).join('')}</section>
     <section class="blk"><h2>Packages</h2>${draft.events.packages.map((x) => `<p class="hint">${esc(x.includes)} · ${esc(x.unit)}</p>` + field(x.name, `events.packages.${x.id}.price`, { num: true, dates: true })).join('')}</section>`;

  S.website = () => head('Website content', 'The notice line.', 'A short line above the header on every page, for an offer or a closure. Approve it to show it; set it back to proposed to take it down.') +
    `<section class="blk">${field('Notice', 'site.notice', { dates: true })}<div class="grid2">${text('Link (a page, e.g. rooms.html#packages)', 'site.notice', 'link')}${text('Link words', 'site.notice', 'link_label')}</div></section>`;

  S.publish = () => {
    const d = diff(pub, draft), hist = read(KEY.hist) || [];
    const pages = [['index.html', 'Home'], ['rooms.html', 'Rooms'], ['dining.html', 'Dining'], ['pools.html', 'Pools'], ['meetings.html', 'Meetings'], ['faq.html', 'Questions']];
    return head('Preview & publishing', 'Check it, then publish.', 'Preview opens the real pages showing your draft, in this browser only. Publishing keeps a restore point first.') + `
      <section class="blk"><h2>Changes since the last publish <small>${d.length}</small></h2>
        <ol class="queue queue--plain">${d.map((x) => `<li><span class="q-t">${esc(nice(x.path) || x.path)}</span><span class="q-v">${esc(x.from)} → ${esc(x.to)}</span></li>`).join('') || '<li class="empty">The draft matches what is published.</li>'}</ol></section>
      <section class="blk"><h2>Preview</h2><p class="hint">Rates, times and facts update in the preview. Layout changes (adding a room, the menu, hidden photographs) appear after the next build.</p>
        <div class="row">${pages.map(([h, t]) => `<a class="btn btn--s btn--ghost" href="../${h}?preview=draft" target="_blank" rel="noopener">${t}: draft</a>`).join('')}</div>
        <div class="row">${pages.slice(0, 2).map(([h, t]) => `<a class="btn btn--s btn--ghost" href="../${h}?preview=published" target="_blank" rel="noopener">${t}: published</a>`).join('')}</div></section>
      <section class="blk"><h2>Publish</h2>
        <div class="row"><button type="button" class="btn" data-act="publish">Publish the draft</button><button type="button" class="btn btn--ghost" data-act="unpublish">Unpublish: go back to the live content</button></div>
        <p class="hint">In this demonstration, publishing changes what <i>?preview=published</i> shows in this browser. In production the same button saves content/site.json on the server, rebuilds the pages and keeps the previous version.</p></section>
      <section class="blk"><h2>Restore points <small>${hist.length}</small></h2>
        <ol class="queue">${hist.slice().reverse().map((h, i) => `<li><span class="q-t">${esc(new Date(h.at).toLocaleString('en-GB'))}</span><span class="q-v">${esc(h.note)}</span><button type="button" class="btn btn--s btn--ghost" data-restore="${hist.length - 1 - i}">Restore to draft</button></li>`).join('') || '<li class="empty">None yet. Each publish keeps one.</li>'}</ol></section>
      <section class="blk"><h2>Hand over</h2>
        <div class="row"><button type="button" class="btn btn--s btn--ghost" data-act="export">Download the draft (JSON)</button><label class="btn btn--s btn--ghost">Load a JSON file<input type="file" accept="application/json,.json" data-act="import" hidden></label><button type="button" class="btn btn--s btn--ghost" data-act="discard">Discard the draft</button></div>
        <p class="hint">The downloaded file is the content file the website is built from. Send it to the web team to put changes live.</p></section>`;
  };

  /* changed facts and texts between two content versions */
  const diff = (a, b) => {
    const out = [];
    const walk = (x, y, path) => {
      if (Array.isArray(y)) { y.forEach((v, i) => walk(Array.isArray(x) ? (v && v.id ? x.find((z) => z && z.id === v.id) : x[i]) : undefined, v, path + '.' + (v && v.id ? v.id : i))); return; }
      if (y && typeof y === 'object') { Object.keys(y).forEach((k) => walk(x ? x[k] : undefined, y[k], path ? path + '.' + k : k)); return; }
      if (JSON.stringify(x) !== JSON.stringify(y)) out.push({ path: path.replace(/^\./, ''), from: x == null ? '—' : x, to: y == null ? '—' : y });
    };
    walk(a, b, ''); return out;
  };

  /* ---------- render and events ---------- */
  const route = () => {
    const id = (location.hash || '#overview').slice(1);
    const fn = S[id] || S.overview;
    main.innerHTML = fn();
    document.querySelectorAll('.nav a').forEach((a) => a.setAttribute('aria-current', a.getAttribute('href') === '#' + (S[id] ? id : 'overview') ? 'page' : 'false'));
    main.focus({ preventScroll: true }); scrollTo(0, 0);
  };
  const refreshRow = (path) => {
    const row = main.querySelector(`[data-row="${CSS.escape(path)}"]`); const f = get(draft, path);
    if (!row || !f) return;
    const p = row.querySelector('[data-pill]'); p.outerHTML = pill(f);
  };

  main.addEventListener('input', (e) => {
    const el = e.target;
    if (el.dataset.p) {
      const o = get(draft, el.dataset.p); if (!o) return;
      const k = el.dataset.k;
      if ('bool' in el.dataset) o[k] = el.checked;
      else if (k === 'value' && el.type === 'number') o.value = el.value === '' ? null : Number(el.value);
      else if ('num' in el.dataset) o[k] = Number(el.value);
      else o[k] = el.value;
      if (k === 'value' && el.type === 'number') { const sm = el.parentElement.querySelector('small:not(.fld-n)'); if (sm) sm.textContent = el.value === '' ? '' : kes(Number(el.value)); }
      refreshRow(el.dataset.p); save(); return;
    }
    if (el.dataset.am) { const r = draft.rooms.find((x) => x.id === el.dataset.am); r.amenities[+el.dataset.i][el.dataset.k] = el.value; save(); return; }
    if (el.dataset.menu !== undefined) {
      const m = draft.dining.menu[+el.dataset.menu];
      if (el.dataset.k === 'price') m.price = { value: el.value === '' ? null : Number(el.value), status: m.status };
      else m[el.dataset.k] = el.value;
      if (el.dataset.k === 'status' && m.price) m.price.status = el.value;
      save();
    }
  });

  main.addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.approve) { const f = get(draft, b.dataset.approve); f.status = 'approved'; save(); route(); toast('Approved in the draft. Publish to put it on the site.'); return; }
    if (b.dataset.photo) {
      const r = draft.rooms.find((x) => x.id === b.dataset.room), k = b.dataset.photo, i = r.photos.indexOf(k);
      if (i >= 0) { if (r.photos.length === 1) { toast('A room needs at least one photograph.'); return; } r.photos.splice(i, 1); }
      else { if (r.photos.length >= 4) { toast('Up to four photographs. Remove one first.'); return; } r.photos.push(k); }
      save(); const y = scrollY; route(); scrollTo(0, y); return;
    }
    if (b.dataset.hide) { const h = draft.gallery.hidden, i = h.indexOf(b.dataset.hide); if (i >= 0) h.splice(i, 1); else h.push(b.dataset.hide); save(); const y = scrollY; route(); scrollTo(0, y); return; }
    if ('addAmen' in b.dataset) { draft.rooms.find((x) => x.id === b.dataset.addAmen).amenities.push({ label: '', status: 'proposed' }); save(); const y = scrollY; route(); scrollTo(0, y); return; }
    if ('addMenu' in b.dataset) { draft.dining.menu.push({ section: '', name: '', desc: '', price: { value: null, status: 'proposed' }, status: 'proposed' }); save(); const y = scrollY; route(); scrollTo(0, y); return; }
    if (b.dataset.restore) { const h = (read(KEY.hist) || [])[+b.dataset.restore]; if (h && confirm('Replace the draft with this restore point? The current draft is kept as a restore point first.')) { keep('Draft before a restore', draft); draft = clone(h.data); write(KEY.draft, draft); route(); toast('Restored to the draft. Preview it, then publish.'); } return; }
    const act = b.dataset.act;
    if (act === 'publish') { if (!diff(pub, draft).length) { toast('Nothing to publish: the draft matches what is published.'); return; } if (!confirm('Publish the draft? (Demonstration: this browser only.)')) return; keep('Before publishing', pub); pub = clone(draft); write(KEY.pub, pub); route(); toast('Published. Open a page with ?preview=published to see it.'); }
    if (act === 'unpublish') { if (!confirm('Take the published changes down and go back to the live content?')) return; keep('Before unpublishing', pub); pub = clone(server); write(KEY.pub, pub); route(); toast('Unpublished. The live content is back.'); }
    if (act === 'export') { const blob = new Blob([JSON.stringify(draft, null, 2) + '\n'], { type: 'application/json' }); const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'site.json'; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500); }
    if (act === 'discard') { if (!confirm('Discard the draft and start again from what is published? It is kept as a restore point.')) return; keep('Discarded draft', draft); draft = clone(pub); write(KEY.draft, draft); route(); toast('Draft discarded.'); }
  });
  main.addEventListener('change', (e) => {
    if (e.target.dataset.act !== 'import') return;
    const f = e.target.files[0]; if (!f) return;
    f.text().then((t) => { const d = JSON.parse(t); if (!d || !Array.isArray(d.rooms) || !d.policies) throw new Error('not a Breez content file'); keep('Draft before loading a file', draft); draft = d; write(KEY.draft, draft); route(); toast('Loaded into the draft.'); })
      .catch((err) => toast('That file could not be loaded: ' + err.message));
  });
  const keep = (note, data) => { const h = read(KEY.hist) || []; h.push({ at: new Date().toISOString(), note, data: clone(data) }); while (h.length > 15) h.shift(); write(KEY.hist, h); };

  /* ---------- start ---------- */
  Promise.all([fetch('site.json', { cache: 'no-store' }).then((r) => r.json()), fetch('photos.json').then((r) => r.json())])
    .then(([s, p]) => {
      server = s; photos = p;
      draft = read(KEY.draft) || clone(server);
      pub = read(KEY.pub) || clone(server);
      ['site', 'gallery'].forEach((k) => { if (!draft[k]) draft[k] = clone(server[k] || {}); if (!pub[k]) pub[k] = clone(server[k] || {}); });
      if (!draft.gallery.hidden) draft.gallery.hidden = [];
      const t = read(KEY.saved); saved(t ? 'Draft saved ' + new Date(t).toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) : 'No changes yet');
      route(); addEventListener('hashchange', route);
    })
    .catch(() => { main.innerHTML = '<p class="loading">The content could not be loaded. Refresh the page to try again.</p>'; });
})();
