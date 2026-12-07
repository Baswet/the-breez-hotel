/* The Breez menu: search, the dish sheet, the order list, category tracking and offline saving.
   Everything the guest sees is already in the HTML; this script only adds to it. The order list lives in this
   phone's storage only: nothing here sends an order to the kitchen. */
(function () {
  'use strict';
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const DATA = JSON.parse($('#menu-data').textContent);
  const ITEMS = DATA.items;
  const KEY = 'breez-menu-order';
  const fmt = (n) => 'KES ' + n.toLocaleString('en-KE');
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  /* ------------------------------------------------------------ the order list (this phone only) */
  let order = {};
  let table = '';
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) || '{}');
    for (const [id, q] of Object.entries(saved.items || {})) if (ITEMS[id] && q > 0) order[id] = Math.min(20, q | 0);
    table = saved.table || '';
  } catch (e) { order = {}; }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify({ items: order, table, at: Date.now() })); } catch (e) { /* private mode */ } };
  const count = () => Object.values(order).reduce((a, b) => a + b, 0);
  const total = () => Object.entries(order).reduce((a, [id, q]) => a + ITEMS[id].p * q, 0);

  function setQty(id, q) {
    if (!ITEMS[id] || ITEMS[id].off) return;
    if (q <= 0) delete order[id]; else order[id] = Math.min(20, q);
    save(); paint();
  }
  function add(id, n) {
    setQty(id, (order[id] || 0) + (n || 1));
    toast('Added to your list: ' + ITEMS[id].n);
    const li = document.getElementById('i-' + id);
    if (li) { li.classList.add('flash'); setTimeout(() => li.classList.remove('flash'), 700); }
  }

  function paint() {
    const n = count();
    const bag = $('#bag-n');
    bag.hidden = !n; bag.textContent = n;
    $('#open-order').setAttribute('aria-label', 'Your order list, ' + n + (n === 1 ? ' item' : ' items'));
    const tray = $('#tray');
    tray.hidden = !n;
    $('#tray-n').textContent = n + (n === 1 ? ' item' : ' items');
    $('#tray-t').textContent = fmt(total());
    $$('[data-add]').forEach((b) => b.classList.toggle('is-in', !!order[b.dataset.add]));
    paintOrder();
  }

  function paintOrder() {
    const list = $('#order-list');
    const ids = Object.keys(order);
    $('#order-empty').hidden = !!ids.length;
    $('#order-foot').hidden = !ids.length;
    list.innerHTML = ids.map((id) => {
      const it = ITEMS[id];
      return `<li class="ol" data-id="${id}"><span class="ol-n">${esc(it.n)}${it.u ? ' · ' + esc(it.u) : ''}</span><span class="ol-p">${fmt(it.p * order[id])}</span>
        <span class="qty" role="group" aria-label="Quantity of ${esc(it.n)}"><button type="button" data-oq="-1" aria-label="One fewer ${esc(it.n)}">−</button><output>${order[id]}</output><button type="button" data-oq="1" aria-label="One more ${esc(it.n)}">+</button></span>
        <button type="button" class="ol-rm" data-rm aria-label="Remove ${esc(it.n)}">Remove</button></li>`;
    }).join('');
    $('#order-total').textContent = fmt(total());
    const lines = ids.map((id) => `${order[id]} × ${ITEMS[id].n}${ITEMS[id].u ? ' (' + ITEMS[id].u + ')' : ''}: ${fmt(ITEMS[id].p * order[id])}`);
    const msg = `Hello, The Breez. I would like to order${table ? ' (table/room ' + table + ')' : ''}:\n` + lines.join('\n') + `\nTotal: ${fmt(total())}`;
    $('#send-wa').href = 'https://wa.me/' + DATA.wa + '?text=' + encodeURIComponent(msg);
    $('#wa-note').textContent = navigator.onLine ? 'Opens WhatsApp. Reception confirms by reply.' : 'You are offline: WhatsApp needs an internet connection. Show the list to your waiter instead.';
  }

  /* ------------------------------------------------------------ dialogs */
  let lastFocus = null;
  let openDlg = null;
  function open(dlg, focusSel) {
    if (openDlg && openDlg !== dlg) close(openDlg, true);
    lastFocus = lastFocus || document.activeElement;
    dlg.hidden = false; openDlg = dlg;
    document.documentElement.style.overflow = 'hidden';
    const f = focusSel ? $(focusSel, dlg) : $('.x, button, input', dlg);
    if (f) setTimeout(() => f.focus(), 30);
  }
  function close(dlg, keepFocus) {
    if (!dlg || dlg.hidden) return;
    dlg.hidden = true; openDlg = null;
    document.documentElement.style.overflow = '';
    if (!keepFocus && lastFocus && lastFocus.focus) { lastFocus.focus(); lastFocus = null; }
  }
  document.addEventListener('keydown', (ev) => {
    if (ev.key === 'Escape' && openDlg) { ev.preventDefault(); close(openDlg); }
    if (ev.key === 'Tab' && openDlg) {           // keep focus inside the open dialog
      const f = $$('button:not([disabled]), a[href], input', openDlg).filter((el) => el.offsetParent !== null);
      if (!f.length) return;
      if (ev.shiftKey && document.activeElement === f[0]) { ev.preventDefault(); f[f.length - 1].focus(); }
      else if (!ev.shiftKey && document.activeElement === f[f.length - 1]) { ev.preventDefault(); f[0].focus(); }
    }
  });

  /* ------------------------------------------------------------ the dish sheet */
  let sheetId = null, sheetQ = 1;
  function openSheet(id) {
    const it = ITEMS[id]; if (!it) return;
    sheetId = id; sheetQ = 1;
    $('#sheet-ph').innerHTML = it.ph ? `<img src="img/${it.ph}.webp" alt="${esc(it.alt)}" width="1000" height="667">` : '';
    $('#sheet-c').textContent = DATA.cats[it.c];
    $('#sheet-n').textContent = it.n + (it.u ? ' · ' + it.u : '');
    $('#sheet-d').textContent = it.d || '';
    $('#sheet-p').textContent = fmt(it.p);
    $('#sheet-q').textContent = '1';
    const b = $('#sheet-add');
    b.disabled = !!it.off;
    b.textContent = it.off ? 'Not available today' : 'Add to my order list';
    open($('#sheet'), '#sheet-add');
  }
  $('#sheet').addEventListener('click', (ev) => {
    const q = ev.target.closest('[data-q]');
    if (q) { sheetQ = Math.max(1, Math.min(20, sheetQ + (+q.dataset.q))); $('#sheet-q').textContent = sheetQ; }
  });
  $('#sheet-add').addEventListener('click', () => { add(sheetId, sheetQ); close($('#sheet')); });

  /* ------------------------------------------------------------ one listener for the page */
  document.addEventListener('click', (ev) => {
    const t = ev.target;
    const a = t.closest('[data-add]');
    if (a && !a.disabled) { ev.preventDefault(); add(a.dataset.add); return; }
    const o = t.closest('[data-open]');
    if (o) { ev.preventDefault(); openSheet(o.dataset.open); return; }
    if (t.closest('[data-close]')) { close(t.closest('.sheet, .search, .waiter')); return; }
    const oq = t.closest('[data-oq]');
    if (oq) { const id = oq.closest('.ol').dataset.id; setQty(id, (order[id] || 0) + (+oq.dataset.oq)); return; }
    if (t.closest('[data-rm]')) { setQty(t.closest('.ol').dataset.id, 0); return; }
  });
  $('#open-order').addEventListener('click', () => { paintOrder(); open($('#order')); });
  $('#tray').addEventListener('click', () => { paintOrder(); open($('#order')); });
  $('#clear-order').addEventListener('click', () => {
    if (confirm('Clear your order list?')) { order = {}; save(); paint(); }
  });
  $('#show-waiter').addEventListener('click', () => {
    const ids = Object.keys(order);
    $('#waiter-list').innerHTML = ids.map((id) => `<li><b>${order[id]}×</b><span>${esc(ITEMS[id].n)}${ITEMS[id].u ? ' · ' + esc(ITEMS[id].u) : ''}</span><span>${fmt(ITEMS[id].p * order[id])}</span></li>`).join('');
    $('#waiter-total').textContent = 'Total ' + fmt(total());
    $('#table').value = table;
    close($('#order'), true);
    open($('#waiter'), '#table');
  });
  $('#table').addEventListener('input', (ev) => { table = ev.target.value.trim(); save(); paintOrder(); });

  /* ------------------------------------------------------------ search */
  const SYN = { chips: 'fries', fries: 'chips', soda: 'soft drink coke', coke: 'soda', tea: 'chai', chai: 'tea', fish: 'tilapia fillet omena', tilapia: 'fish',
    meat: 'beef goat nyama chicken', nyama: 'beef goat', beef: 'nyama', goat: 'nyama', juice: 'passion mango watermelon pineapple', coffee: 'cafe',
    vegetarian: 'vegetable beans githeri chapati salad', veg: 'vegetable', breakfast: 'eggs pancakes sausages mandazi', sweet: 'cake ice cream fruit dessert' };
  const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  const INDEX = Object.entries(ITEMS).map(([id, it]) => ({ id, it, hay: norm(it.n + ' ' + it.d + ' ' + DATA.cats[it.c]) }));
  function mark(text, words) {
    let out = esc(text);
    words.forEach((w) => { if (w.length > 1) out = out.replace(new RegExp('(' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'ig'), '<mark>$1</mark>'); });
    return out;
  }
  function runSearch() {
    const raw = $('#q').value.trim();
    const words = norm(raw).split(/\s+/).filter(Boolean);
    const res = $('#search-r');
    if (!words.length) { res.innerHTML = ''; $('#search-n').textContent = 'Type a dish or a drink.'; return; }
    const hits = INDEX.map((x) => {
      let score = 0;
      for (const w of words) {
        const alts = [w].concat((SYN[w] || '').split(' ').filter(Boolean));
        const best = Math.max(...alts.map((a) => (x.hay.includes(a) ? (norm(x.it.n).includes(a) ? 3 : 1) : 0)));
        if (!best) return null;
        score += best;
      }
      return { x, score };
    }).filter(Boolean).sort((a, b) => b.score - a.score);
    $('#search-n').textContent = hits.length ? hits.length + (hits.length === 1 ? ' dish' : ' dishes') + ' for “' + raw + '”' : 'Nothing matches “' + raw + '”. Try chicken, tea, fish or juice.';
    res.innerHTML = hits.map(({ x }) => {
      const it = x.it;
      return `<li class="it${it.off ? ' is-off' : ''}"><button type="button" class="it-open" data-open="${x.id}"><span class="sr-c">${esc(DATA.cats[it.c])}</span>
        <span class="it-row"><span class="it-n">${mark(it.n, words)}${it.u ? ' <span class="it-u">' + esc(it.u) + '</span>' : ''}</span><span class="it-dots" aria-hidden="true"></span><span class="it-p"><small>KES</small> ${it.p.toLocaleString('en-KE')}</span></span>
        ${it.d ? '<p class="it-d">' + mark(it.d, words) + '</p>' : ''}${it.off ? '<p class="it-off">Not available today</p>' : ''}</button>
        <button type="button" class="it-add${order[x.id] ? ' is-in' : ''}" data-add="${x.id}" aria-label="Add ${esc(it.n)} to your order list"${it.off ? ' disabled' : ''}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6v12M6 12h12" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button></li>`;
    }).join('');
  }
  $('#open-search').addEventListener('click', () => { open($('#search'), '#q'); runSearch(); });
  $('#q').addEventListener('input', runSearch);

  /* ------------------------------------------------------------ the category bar follows the page */
  const bar = $('.bar');
  const setBar = () => document.documentElement.style.setProperty('--bar', bar.offsetHeight + 'px');
  setBar(); addEventListener('resize', setBar);
  const chips = $$('.chip');
  let current = '';
  function activate(id) {
    if (id === current) return;
    current = id;
    chips.forEach((c) => {
      const on = c.dataset.cat === id;
      c.classList.toggle('is-on', on);
      if (on) { c.setAttribute('aria-current', 'true'); const nav = c.parentElement; nav.scrollTo({ left: c.offsetLeft - nav.clientWidth / 2 + c.clientWidth / 2, behavior: 'smooth' }); }
      else c.removeAttribute('aria-current');
    });
  }
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => { if (en.isIntersecting) activate(en.target.id); });
    }, { rootMargin: '-30% 0px -60% 0px' });
    $$('.cat').forEach((s) => io.observe(s));
  }

  /* ------------------------------------------------------------ toast */
  let toastT = 0;
  function toast(msg, action) {
    const t = $('#toast');
    t.innerHTML = esc(msg) + (action ? ` <button type="button">${esc(action.label)}</button>` : '');
    if (action) t.querySelector('button').onclick = action.run;
    t.hidden = false;
    clearTimeout(toastT);
    toastT = setTimeout(() => { t.hidden = true; }, action ? 9000 : 2200);
  }

  /* ------------------------------------------------------------ offline: save the menu on this phone */
  const net = $('#net');
  function netState(text, cls) { net.textContent = text; net.className = 'net' + (cls ? ' ' + cls : ''); }
  function online() {
    if (!navigator.onLine) netState('Offline · saved', 'is-off');
    else if (navigator.serviceWorker && navigator.serviceWorker.controller) netState('Offline ready', 'is-ready');
    else netState('', '');
    paintOrder();
  }
  addEventListener('online', online);
  addEventListener('offline', online);
  if (DATA.local) {
    $('#sw-state').textContent = 'Hotel Wi-Fi edition';
  } else if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1')) {
    const hadController = !!navigator.serviceWorker.controller;
    navigator.serviceWorker.register('sw.js', { scope: './' }).then((reg) => {
      reg.addEventListener('updatefound', () => {
        const nw = reg.installing;
        if (!nw) return;
        nw.addEventListener('statechange', () => {
          if (nw.state === 'activated') {
            $('#sw-state').textContent = 'Saved on this phone for offline use';
            online();
            if (hadController) toast('A newer menu is ready.', { label: 'Show it', run: () => location.reload() });
          }
        });
      });
      if (reg.active) $('#sw-state').textContent = 'Saved on this phone for offline use';
      online();
    }).catch(() => { $('#sw-state').textContent = ''; });
    navigator.serviceWorker.addEventListener('controllerchange', online);
  }
  online();
  paint();

  // open a dish from a link such as /menu/#i-fi-fillet
  const fromHash = () => { if (/^#i-/.test(location.hash) && ITEMS[location.hash.slice(3)]) setTimeout(() => openSheet(location.hash.slice(3)), 300); };
  fromHash();
  addEventListener('hashchange', fromHash);
})();
