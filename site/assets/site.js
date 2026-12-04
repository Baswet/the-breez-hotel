/* The Breez Hotel — site behaviour. No dependencies. */
(() => {
  document.documentElement.classList.add('js');
  // page-to-page transitions (motion.css) are skipped by the browser when a visitor navigates again mid-way;
  // that is expected, so their promises must not surface as errors
  const quiet = (e) => { const vt = e.viewTransition; if (vt) [vt.ready, vt.finished, vt.updateCallbackDone].forEach((p) => p && p.catch(() => {})); };
  addEventListener('pageswap', quiet); addEventListener('pagereveal', quiet);
  quiet({ viewTransition: document.activeViewTransition });   // this script is deferred: the entry transition may already be running
  const WA = '254707461665';
  const EMAIL = 'thebreezhotel@gmail.com';

  /* header shadow on scroll */
  const hdr = document.querySelector('.hdr');
  const onScroll = () => hdr && hdr.classList.toggle('scrolled', window.scrollY > 24);
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* homepage: the header belongs to the hero until the hero has passed under it,
     then turns into the light header (both directions, driven by the hero boundary) */
  const heroEl = document.querySelector('.hb, [data-hero-edge]');
  if (hdr && heroEl && hdr.classList.contains('hdr--over')) {
    if ('IntersectionObserver' in window) {
      let io;
      const watch = () => {
        if (io) io.disconnect();
        io = new IntersectionObserver(([e]) => hdr.classList.toggle('is-solid', !e.isIntersecting),
          { rootMargin: `-${Math.round(hdr.offsetHeight)}px 0px 0px 0px`, threshold: 0 });
        io.observe(heroEl);
      };
      watch(); addEventListener('resize', watch);
    } else { hdr.classList.add('is-solid'); }
    /* belt and braces: also check the hero edge on scroll, so a throttled
       observer can never leave the header in the wrong state */
    let hb = 0;
    addEventListener('scroll', () => { if (hb) return; hb = requestAnimationFrame(() => { hb = 0; hdr.classList.toggle('is-solid', heroEl.getBoundingClientRect().bottom <= hdr.offsetHeight); }); }, { passive: true });
  }

  /* reveal */
  const rv = document.querySelectorAll('.rv, .rv-mask');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    rv.forEach((el) => io.observe(el));
  } else rv.forEach((el) => el.classList.add('in'));

  /* menu overlay */
  const ov = document.getElementById('menu');
  const openBtn = document.querySelector('[data-open-menu]');
  const setMenu = (open) => {
    if (!ov) return;
    ov.classList.toggle('open', open); ov.setAttribute('aria-hidden', String(!open));
    if (openBtn) openBtn.setAttribute('aria-expanded', String(open));
    document.body.style.overflow = open ? 'hidden' : '';
    if (open) setTimeout(() => ov.querySelector('.ov-close').focus(), 60); else if (openBtn) openBtn.focus();
  };
  if (openBtn) openBtn.addEventListener('click', () => setMenu(true));
  if (ov) {
    ov.querySelector('.ov-close').addEventListener('click', () => setMenu(false));
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && ov.classList.contains('open')) setMenu(false); });
  }

  /* dates helpers */
  const iso = (d) => { const z = new Date(d.getTime() - d.getTimezoneOffset() * 60000); return z.toISOString().slice(0, 10); };
  const nice = (s) => s ? new Date(s + 'T12:00:00').toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' }) : '';
  const ref = () => 'BRZ-' + new Date().toISOString().slice(2, 10).replace(/-/g, '') + '-' + Math.random().toString(36).slice(2, 6).toUpperCase();

  /* forms: [data-form="booking"|"event"|"contact"] */
  document.querySelectorAll('form[data-form]').forEach((form) => {
    const type = form.dataset.form;
    const inEl = form.querySelector('[name=checkin]');
    const outEl = form.querySelector('[name=checkout]');
    const nightsEl = form.querySelector('[data-nights]');
    const today = new Date(); today.setHours(0, 0, 0, 0);
    if (inEl) inEl.min = iso(today);
    const params = new URLSearchParams(location.search);
    form.querySelectorAll('input,select,textarea').forEach((f) => { if (f.name && params.get(f.name)) f.value = params.get(f.name); });
    const upd = () => {
      if (!inEl || !outEl) return;
      if (inEl.value) {
        const n = new Date(inEl.value + 'T12:00:00'); n.setDate(n.getDate() + 1);
        outEl.min = iso(n);
        if (outEl.value && outEl.value <= inEl.value) outEl.value = iso(n);
      }
      if (nightsEl) {
        const n = inEl.value && outEl.value ? Math.round((new Date(outEl.value) - new Date(inEl.value)) / 864e5) : 0;
        nightsEl.textContent = n > 0 ? `${n} night${n > 1 ? 's' : ''}` : '—';
      }
      form.querySelectorAll('[data-show]').forEach((el) => { const f = form.querySelector(`[name=${el.dataset.show}]`); if (f) el.textContent = f.value ? (f.type === 'date' ? nice(f.value) : f.value) : '—'; });
    };
    form.addEventListener('input', upd); form.addEventListener('change', upd); upd();

    const started = Date.now();
    const apiMeta = document.querySelector('meta[name="breez-api"]');
    const api = apiMeta && apiMeta.content;
    const tel = form.querySelector('input[type=tel]');
    if (tel) {
      tel.setAttribute('inputmode', 'tel');
      tel.addEventListener('input', () => tel.setCustomValidity(''));
    }
    form.addEventListener('submit', (ev) => {
      ev.preventDefault();
      if (tel && tel.value.trim()) {
        const digits = tel.value.replace(/\D/g, '');
        const ok = /^[+\d\s()\-]+$/.test(tel.value.trim()) && digits.length >= 9 && digits.length <= 15;
        tel.setCustomValidity(ok ? '' : 'Please enter a phone number reception can call or WhatsApp, for example 0712 345 678.');
      }
      if (!form.reportValidity()) return;
      const fd = new FormData(form); const r = ref();
      const title = { booking: 'Room booking request', event: 'Meeting / event enquiry', contact: 'Website message' }[type] || 'Enquiry';
      const lines = [`${title} — ${r}`, ''];
      form.querySelectorAll('[name]').forEach((f) => {
        if (!f.name || f.type === 'hidden' || f.name === 'channel' || f.name === 'website' || !fd.get(f.name)) return;
        const lab = (f.closest('label') && f.closest('label').dataset.label) || f.name;
        lines.push(`${lab}: ${f.type === 'date' ? nice(fd.get(f.name)) : fd.get(f.name)}`);
      });
      if (inEl && outEl && inEl.value && outEl.value) lines.push(`Nights: ${Math.round((new Date(outEl.value) - new Date(inEl.value)) / 864e5)}`);
      const ask = { booking: 'Please confirm availability and rate.', event: 'Please reply with availability and a quotation.' }[type] || 'Please reply when you can.';
      lines.push('', `Sent from The Breez Hotel website. ${ask}`);
      const text = lines.join('\n');
      const channel = (fd.get('channel') || 'whatsapp');
      const wa = `https://wa.me/${WA}?text=${encodeURIComponent(text)}`;
      const mail = `mailto:${EMAIL}?subject=${encodeURIComponent(title + ' ' + r)}&body=${encodeURIComponent(text)}`;
      const box = form.parentElement.querySelector('.form-status');
      const show = (head, body) => {
        if (!box) return;
        box.querySelector('[data-ref]').textContent = r;
        box.querySelector('[data-wa]').href = wa;
        box.querySelector('[data-mail]').href = mail;
        box.querySelector('[data-head]').textContent = head;
        box.querySelector('[data-body]').textContent = body;
        box.classList.add('show'); box.setAttribute('tabindex', '-1'); box.focus();
      };
      const openMailApp = () => {
        show('Your email is ready to send', 'We opened your email app with your details. Press send there. If it did not open, use one of these:');
        location.href = mail;
      };
      if (channel === 'email' && api) {
        // cPanel site: the hotel's inbox receives it directly (src/api/enquiry.php)
        const btn = form.querySelector('[type=submit]'); const label = btn.textContent;
        btn.disabled = true; btn.textContent = 'Sending…';
        const post = new FormData(form); post.append('type', type); post.append('ref', r); post.append('t', String(started));
        fetch(api, { method: 'POST', body: post, credentials: 'same-origin' })
          .then((res) => res.json().catch(() => ({})).then((j) => ({ res, j })))
          .then(({ res, j }) => {
            if (res.ok && j.ok) show('Your request has reached reception', 'It was emailed to the hotel. Reception will reply by phone, WhatsApp or email. To reach them sooner:');
            else if (j.error === 'not_configured') openMailApp();
            else if (j.error === 'rate') show('Please wait a few minutes', 'Several requests were sent from this connection. Try again shortly, or send it now on WhatsApp or by email:');
            else show('We could not send it from this page', 'Please send it on WhatsApp or by email instead:');
          })
          .catch(() => show('We could not send it from this page', 'Please send it on WhatsApp or by email instead:'))
          .finally(() => { btn.disabled = false; btn.textContent = label; });
        return;
      }
      if (channel === 'email') { openMailApp(); return; }
      show('Your request is ready to send', 'We opened WhatsApp with your details. Press send there. If it did not open, use one of these:');
      window.open(wa, '_blank', 'noopener');
    });
  });

  /* horizontal strip controls */
  document.querySelectorAll('[data-strip]').forEach((ctl) => {
    const strip = document.getElementById(ctl.dataset.strip);
    ctl.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => strip.scrollBy({ left: (b.dataset.dir === 'next' ? 1 : -1) * strip.clientWidth * 0.8, behavior: 'smooth' })));
  });

  /* sticky story (pools) */
  const ss = document.querySelector('.ss-media');
  if (ss && 'IntersectionObserver' in window) {
    const media = ss.querySelectorAll('.ph');
    const io2 = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { const i = +e.target.dataset.step; media.forEach((m, k) => m.classList.toggle('on', k === i)); } }), { rootMargin: '-45% 0px -45% 0px' });
    document.querySelectorAll('.ss-step').forEach((s) => io2.observe(s));
  }

  /* gallery filters */
  document.querySelectorAll('[data-filters]').forEach((bar) => {
    const grid = document.getElementById(bar.dataset.filters);
    bar.addEventListener('click', (ev) => {
      const b = ev.target.closest('button[data-filter]'); if (!b) return;
      bar.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
      const f = b.dataset.filter;
      grid.querySelectorAll('[data-cat]').forEach((it) => { it.hidden = !(f === 'all' || it.dataset.cat === f); });
    });
  });

  /* lightbox */
  const groups = document.querySelectorAll('[data-lightbox]');
  if (groups.length) {
    const box = document.createElement('div');
    box.className = 'lb'; box.hidden = true; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', 'Photo viewer');
    box.innerHTML = '<span class="lb-n"></span><button class="lb-p" aria-label="Previous photo">‹</button><figure><img alt=""><figcaption></figcaption><a class="lb-go" hidden></a></figure><button class="lb-nx" aria-label="Next photo">›</button><button class="lb-x" aria-label="Close">×</button>';
    document.body.appendChild(box);
    let items = [], idx = 0, last = null;
    const img = box.querySelector('img'), cap = box.querySelector('figcaption'), num = box.querySelector('.lb-n'), go = box.querySelector('.lb-go');
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const show = (i, dir = 0) => {
      idx = (i + items.length) % items.length; const a = items[idx];
      img.src = a.getAttribute('href'); img.alt = a.dataset.alt || ''; cap.textContent = a.dataset.caption || ''; num.textContent = `${idx + 1} / ${items.length}`;
      go.hidden = !a.dataset.link; if (a.dataset.link) { go.href = a.dataset.link; go.textContent = (a.dataset.linkLabel || 'See more') + ' →'; }
      if (!still && img.animate) img.animate(dir ? [{ opacity: 0, transform: `translateX(${dir * 70}px) scale(.985)`, clipPath: dir > 0 ? 'inset(0 0 0 30%)' : 'inset(0 30% 0 0)' }, { opacity: 1, transform: 'none', clipPath: 'inset(0 0 0 0)' }] : [{ opacity: 0, transform: 'scale(.97)' }, { opacity: 1, transform: 'none' }], { duration: 650, easing: 'cubic-bezier(.22,1,.36,1)' });
    };
    const close = () => { box.hidden = true; document.body.style.overflow = ''; if (last) last.focus(); };
    groups.forEach((g) => g.addEventListener('click', (ev) => {
      let a = ev.target.closest('a[href]'); if (!a || !g.contains(a)) return;
      ev.preventDefault(); last = a; items = [...g.querySelectorAll('a[href]')].filter((x) => !x.hidden && !x.dataset.twin);
      if (a.dataset.twin) a = g.querySelector(`a[data-k="${a.dataset.twin}"]`) || a;   // a looping copy opens its original
      show(items.indexOf(a)); box.hidden = false; document.body.style.overflow = 'hidden'; box.querySelector('.lb-x').focus();
    }));
    box.querySelector('.lb-x').onclick = close;
    box.querySelector('.lb-p').onclick = () => show(idx - 1, -1);
    box.querySelector('.lb-nx').onclick = () => show(idx + 1, 1);
    let tx = null; box.addEventListener('touchstart', (e) => { tx = e.touches[0].clientX; }, { passive: true }); box.addEventListener('touchend', (e) => { if (tx === null) return; const d = e.changedTouches[0].clientX - tx; if (Math.abs(d) > 50) show(idx + (d < 0 ? 1 : -1), d < 0 ? 1 : -1); tx = null; });
    box.addEventListener('click', (e) => { if (e.target === box) close(); });
    document.addEventListener('keydown', (e) => { if (box.hidden) return; if (e.key === 'Escape') close(); if (e.key === 'ArrowLeft') show(idx - 1, -1); if (e.key === 'ArrowRight') show(idx + 1, 1); });
  }


  /* rooms hero: image index swaps the main photograph on hover/focus */
  document.querySelectorAll('[data-index]').forEach((list) => {
    const main = document.querySelector('.hx-rooms-media .main img');
    if (!main) return;
    const links = list.querySelectorAll('a[data-swap]');
    const show = (a) => {
      links.forEach((x) => x.classList.toggle('on', x === a));
      const base = a.dataset.swap;
      if (main.dataset.base === base) return;
      main.style.opacity = '0';
      setTimeout(() => { main.srcset = `${base}-800.webp 800w, ${base}-1600.webp 1600w`; main.src = `${base}-1600.webp`; main.alt = a.dataset.alt || ''; main.dataset.base = base; main.onload = () => { main.style.opacity = '1'; }; }, 180);
    };
    links.forEach((a) => { a.addEventListener('mouseenter', () => show(a)); a.addEventListener('focus', () => show(a)); });
  });

  /* header height for things that stick beneath it (Rooms index) */
  if (hdr) { const setH = () => document.documentElement.style.setProperty('--hdr-h', hdr.offsetHeight + 'px'); setH(); let hq = 0; const q = () => { if (!hq) hq = requestAnimationFrame(() => { hq = 0; setH(); }); }; addEventListener('resize', q); addEventListener('scroll', q, { passive: true }); }

  /* rooms: comparison, photographs, the index and the floating booking action */
  const cmp = document.querySelector('[data-compare]');
  const cmpT = document.querySelector('.rc-t');
  const syncCmp = () => {
    if (!cmp || !cmpT) return;
    const on = [...cmp.querySelectorAll('input')].filter((i) => i.checked).map((i) => i.value);
    cmpT.querySelectorAll('[data-col]').forEach((c) => c.classList.toggle('off', !on.includes(c.dataset.col)));
    cmpT.style.setProperty('--cols', on.length);
  };
  if (cmp) cmp.addEventListener('change', (e) => {
    const boxes = [...cmp.querySelectorAll('input')];
    if (!boxes.some((b) => b.checked)) e.target.checked = true;   // always keep one room in view
    syncCmp();
  });
  document.querySelectorAll('[data-compare-add]').forEach((b) => b.addEventListener('click', () => {
    const id = b.dataset.compareAdd, box = cmp && cmp.querySelector(`input[value="${id}"]`);
    if (box) { box.checked = true; syncCmp(); }
    const sec = document.getElementById('compare'); if (sec) sec.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    if (cmpT) { const cells = cmpT.querySelectorAll(`[data-col="${id}"]`); cells.forEach((c) => c.classList.add('hl')); setTimeout(() => cells.forEach((c) => c.classList.remove('hl')), 2600); }
  }));
  document.querySelectorAll('[data-photos]').forEach((b) => b.addEventListener('click', () => {
    const first = document.querySelector(`.rd[data-room="${b.dataset.photos}"] .rd-strip a`); if (first) first.click();
  }));
  const rj = document.querySelector('.rj, .pn');
  const rooms = [...document.querySelectorAll('.rd[data-room]')];
  if (rj && 'IntersectionObserver' in window) {
    const links = [...rj.querySelectorAll('a[href^="#"]')];
    const targets = links.map((a) => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
    const io3 = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) links.forEach((a) => { const on = a.getAttribute('href') === '#' + e.target.id; a.classList.toggle('on', on); if (on) { const ol = rj.querySelector('ol'); ol.scrollLeft = a.parentElement.offsetLeft - 16; } }); }), { rootMargin: '-40% 0px -55% 0px' });
    targets.forEach((t) => io3.observe(t));
  }
  if (rooms.length && 'IntersectionObserver' in window) {
    const fl = document.createElement('div'); fl.className = 'rfloat'; fl.setAttribute('aria-hidden', 'true');
    fl.innerHTML = '<span>Chosen: <b></b></span><a tabindex="-1" href="book.html">Book</a>';
    document.body.appendChild(fl);
    const nameEl = fl.querySelector('b'), link = fl.querySelector('a');
    const pick = (el) => { const n = el.dataset.roomName; nameEl.textContent = n; link.href = 'book.html?room=' + encodeURIComponent(n).replace(/%20/g, '+'); };
    pick(rooms[0]);
    const arts = rooms.map((d) => document.getElementById(d.dataset.room)).filter(Boolean);
    const io4 = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { const d = rooms.find((x) => x.dataset.room === e.target.id || x === e.target); if (d) pick(d); } }), { rootMargin: '-45% 0px -45% 0px' });
    arts.concat(rooms).forEach((a) => io4.observe(a));
    const hero = document.querySelector('.rp-hero'), close = document.querySelector('.rp-close');
    const mid = () => arts.concat(rooms).some((a) => { const b = a.getBoundingClientRect(); return b.top < innerHeight * 0.6 && b.bottom > innerHeight * 0.4; });
    const vis = () => { const past = hero ? hero.getBoundingClientRect().bottom < 0 : true; const end = close ? close.getBoundingClientRect().top < innerHeight : false; fl.classList.toggle('on', past && !end && mid()); };
    addEventListener('scroll', vis, { passive: true }); vis();
  }

  /* gallery: open on a category from the address (gallery.html#rooms) */
  if (location.hash) {
    const f = document.querySelector(`[data-filters] button[data-filter="${CSS.escape(location.hash.slice(1))}"]`);
    if (f) { f.click(); const arc = document.getElementById('arc-h'); if (arc) requestAnimationFrame(() => arc.scrollIntoView()); }
  }

  /* dashboard preview: ?preview=draft or ?preview=published shows content saved by the demonstration dashboard in this
     browser only (localStorage). Nothing is sent anywhere, and other visitors never see it. */
  const pv = new URLSearchParams(location.search).get('preview');
  if (pv === 'draft' || pv === 'published') {
    let data = null; try { data = JSON.parse(localStorage.getItem(pv === 'draft' ? 'breez-dash-draft' : 'breez-dash-published') || 'null'); } catch (e) { data = null; }
    const SHOWN = ['confirmed', 'approved', 'listed'];
    const get = (path) => path.split('.').reduce((o, k) => (o == null ? o : Array.isArray(o) ? o.find((x) => x.id === k) : o[k]), data);
    if (data) {
      document.querySelectorAll('[data-c]').forEach((el) => {
        const f = get(el.dataset.c); if (!f || typeof f !== 'object') return;
        const ok = SHOWN.includes(f.status) && f.value !== null && f.value !== '';
        const v = ok ? f.value : null;
        el.textContent = v === null ? (el.dataset.fb || '') : (el.dataset.fmt === 'kes' ? (v === 0 ? 'Included' : 'KES ' + Number(v).toLocaleString('en-GB')) : String(v));
        el.classList.toggle('pv-changed', true);
      });
      const bar = document.createElement('div'); bar.className = 'pv-bar'; bar.setAttribute('role', 'status');
      bar.innerHTML = `<b>Preview</b> ${pv === 'draft' ? 'draft' : 'published'} content from the demonstration dashboard, in this browser only. <a href="${location.pathname}">Leave preview</a>`;
      document.body.prepend(bar);
    }
  }

  /* meetings: an occasion fills the event type and goes to the enquiry, without reloading the page */
  document.querySelectorAll('a[data-event]').forEach((a) => a.addEventListener('click', (e) => {
    const sel = document.querySelector('#enquire select[name="event"]'); if (!sel) return;
    e.preventDefault(); sel.value = a.dataset.event; sel.dispatchEvent(new Event('change', { bubbles: true }));
    const enq = document.getElementById('enquire'); enq.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    history.replaceState(null, '', a.getAttribute('href')); setTimeout(() => sel.focus({ preventScroll: true }), 500);
  }));

  /* year */
  document.querySelectorAll('[data-year]').forEach((el) => { el.textContent = new Date().getFullYear(); });
})();
