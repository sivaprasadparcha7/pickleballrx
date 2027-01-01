(function () {
  var P = window.PADDLES || [];
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  /* ---------- mobile menu ---------- */
  var tog = $('.nav-toggle'), navEl = $('#site-nav');
  if (tog && navEl) tog.addEventListener('click', function () {
    var open = navEl.classList.toggle('open');
    tog.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  P.forEach(function (p) { p.overall = Math.round((p.power + p.spin + p.control + p.forgiveness) / 4 * 10) / 10; });
  var bar = function (v) { return '<span class="cell-bar"><i style="width:' + v * 10 + '%"></i></span>'; };

  /* ---------- database ---------- */
  var db = $('#db');
  if (db) {
    var tbody = $('tbody', db), sortKey = 'overall', dir = -1;
    var uniq = function (k) { return P.map(function (p) { return p[k]; }).filter(function (v, i, a) { return a.indexOf(v) === i; }).sort(); };
    uniq('shape').forEach(function (v) { $('#f-shape').insertAdjacentHTML('beforeend', '<option>' + esc(v) + '</option>'); });
    uniq('core_mm').forEach(function (v) { $('#f-core').insertAdjacentHTML('beforeend', '<option value="' + v + '">' + v + ' mm</option>'); });
    var params = new URLSearchParams(location.search);
    if (params.get('style')) $('#f-style').value = params.get('style');
    var render = function () {
      var q = $('#f-q').value.toLowerCase(), st = $('#f-style').value, sh = $('#f-shape').value, co = $('#f-core').value,
        pr = parseFloat($('#f-price').value), xr = $('#f-xray').checked, vi = $('#f-video').checked;
      var rows = P.filter(function (p) {
        return (!q || (p.name + ' ' + p.brand).toLowerCase().indexOf(q) > -1) && (!st || p.style === st) && (!sh || p.shape === sh) &&
          (!co || String(p.core_mm) === co) && (isNaN(pr) || p.price <= pr) && (!xr || p.xray) && (!vi || p.video);
      }).sort(function (a, b) { var x = a[sortKey], y = b[sortKey]; return (x > y ? 1 : x < y ? -1 : 0) * dir; });
      tbody.innerHTML = rows.map(function (p) {
        var ex = [p.xray ? 'X-ray' : '', p.micro ? 'Micro' : '', p.video ? 'Video' : ''].filter(Boolean).map(function (t) { return '<span class="badge">' + t + '</span>'; }).join(' ');
        return '<tr><td><a href="reviews/' + p.slug + '.html">' + esc(p.name) + '</a><br><span class="muted" style="font-size:.8rem">' + esc(p.brand) + '</span></td>' +
          '<td class="num"><b>' + p.overall + '</b></td>' +
          ['power', 'spin', 'control', 'forgiveness'].map(function (k) { return '<td class="num">' + p[k] + bar(p[k]) + '</td>'; }).join('') +
          '<td class="num">' + p.swing_weight + '</td><td class="num">' + p.twist_weight + '</td><td class="num">' + p.weight_oz + ' oz</td>' +
          '<td class="num">' + p.core_mm + ' mm</td><td>' + esc(p.shape) + '</td><td class="num">$' + p.price + '</td><td>' + (ex || '<span class="muted">&ndash;</span>') + '</td></tr>';
      }).join('') || '<tr><td colspan="13" class="muted">No paddles match those filters.</td></tr>';
      $('#db-count').textContent = rows.length + ' of ' + P.length + ' paddles';
      $$('th[data-k]', db).forEach(function (th) {
        if (th.dataset.k === sortKey) th.setAttribute('aria-sort', dir > 0 ? 'ascending' : 'descending'); else th.removeAttribute('aria-sort');
      });
    };
    $$('th[data-k] button', db).forEach(function (b) {
      b.addEventListener('click', function () {
        var k = b.parentNode.dataset.k;
        if (k === sortKey) dir = -dir; else { sortKey = k; dir = (k === 'name' || k === 'price' || k === 'shape') ? 1 : -1; }
        render();
      });
    });
    $$('#db-filters input, #db-filters select').forEach(function (el) { el.addEventListener('input', render); });
    render();
  }

  /* ---------- compare ---------- */
  var cmp = $('#cmp');
  if (cmp) {
    var pick = (new URLSearchParams(location.search).get('p') || '').split(',').filter(Boolean);
    if (!pick.length) pick = P.slice(0, 2).map(function (p) { return p.slug; });
    var pickers = $('#cmp-pickers');
    for (var i = 0; i < 4; i++) {
      var opts = '<option value="">' + (i < 2 ? 'Choose a paddle' : 'Add a paddle (optional)') + '</option>' +
        P.map(function (p) { return '<option value="' + p.slug + '">' + esc(p.name) + '</option>'; }).join('');
      pickers.insertAdjacentHTML('beforeend', '<label><span class="muted" style="font-size:.85rem">Paddle ' + (i + 1) + '</span><select data-i="' + i + '">' + opts + '</select></label>');
    }
    var sels = $$('select', pickers);
    sels.forEach(function (s, i) { s.value = pick[i] || ''; s.addEventListener('change', draw); });
    var ROWS = [
      ['Scores'], ['overall', 'Overall', 1], ['power', 'Power', 1], ['spin', 'Spin', 1], ['control', 'Control', 1], ['forgiveness', 'Forgiveness', 1],
      ['Measured specs'], ['swing_weight', 'Swing weight', 0], ['twist_weight', 'Twist weight', 1], ['weight_oz', 'Weight (oz)', 0], ['core_mm', 'Core (mm)', 0],
      ['length_in', 'Length (in)', 0], ['width_in', 'Width (in)', 0], ['grip_in', 'Grip length (in)', 0], ['shape', 'Shape'], ['face', 'Face'],
      ['Buying'], ['price', 'Price ($)', -1], ['level', 'Best for']
    ];
    function draw() {
      var chosen = sels.map(function (s) { return P.find(function (p) { return p.slug === s.value; }); }).filter(Boolean);
      history.replaceState(null, '', '?p=' + chosen.map(function (p) { return p.slug; }).join(','));
      if (!chosen.length) { cmp.innerHTML = '<tbody><tr><td class="muted">Choose at least one paddle.</td></tr></tbody>'; return; }
      var h = '<thead><tr><th></th>' + chosen.map(function (p) { return '<th><a href="reviews/' + p.slug + '.html">' + esc(p.name) + '</a></th>'; }).join('') + '</tr></thead><tbody>';
      ROWS.forEach(function (r) {
        if (r.length === 1) { h += '<tr class="group"><th colspan="' + (chosen.length + 1) + '">' + r[0] + '</th></tr>'; return; }
        var vals = chosen.map(function (p) { return p[r[0]]; }), best = null;
        if (r[2] === 1 && chosen.length > 1) best = Math.max.apply(null, vals);
        if (r[2] === -1 && chosen.length > 1) best = Math.min.apply(null, vals);
        h += '<tr><th>' + r[1] + '</th>' + vals.map(function (v) {
          var cell = typeof v === 'number' && r[2] === 1 && r[0] !== 'twist_weight' ? v + bar(v) : esc(v);
          return '<td' + (best !== null && v === best ? ' class="best"' : '') + '>' + cell + '</td>';
        }).join('') + '</tr>';
      });
      cmp.innerHTML = h + '</tbody>';
    }
    draw();
  }

  /* finder: see rx.js */

  /* ---------- X-Ray Rx search + filter ---------- */
  var xg = $('#x-grid');
  if (xg) {
    var tag = '', xq = $('#x-q'), sugg = $('#x-sugg'), active = -1, shown = [];
    // "Grit E2-CF", "grit e2cf" and "GRIT. E2 CF" should all find the same paddle.
    var norm = function (s) {
      s = String(s || '').toLowerCase();
      if (s.normalize) s = s.normalize('NFKD').replace(/[̀-ͯ]/g, '');
      return s.replace(/&/g, ' and ').replace(/[^a-z0-9]+/g, ' ').trim();
    };
    var cards = $$('.xcard', xg).map(function (c) {
      var n = norm(c.dataset.name);
      return { el: c, n: ' ' + n + ' ', c: n.replace(/ /g, ''), t: norm(c.dataset.title), title: c.dataset.title, core: c.dataset.core, center: c.dataset.center, href: c.dataset.href };
    });
    // Lower score = better match; -1 = no match.
    var score = function (x, q) {
      if (!q) return 0;
      var toks = q.split(' '), qc = toks.join('');
      var all = toks.every(function (t) { return x.n.indexOf(t) > -1 || x.c.indexOf(t) > -1; });
      if (!all && x.c.indexOf(qc) < 0) return -1;
      if (x.t.indexOf(q) === 0) return 0;
      if (x.n.indexOf(' ' + q) > -1) return 1;
      if (toks.every(function (t) { return x.n.indexOf(' ' + t) > -1; })) return 2;
      return 3;
    };
    var go = function (href) { if (href) location.href = href; };
    var setActive = function (i) {
      active = i;
      $$('li', sugg).forEach(function (li, j) { li.setAttribute('aria-selected', j === i ? 'true' : 'false'); });
      if (i > -1) xq.setAttribute('aria-activedescendant', 'x-sugg-' + i); else xq.removeAttribute('aria-activedescendant');
    };
    var closeSugg = function () { sugg.hidden = true; xq.setAttribute('aria-expanded', 'false'); setActive(-1); };
    var xr = function (fromTyping) {
      var q = norm(xq.value), n = 0, hits = [];
      cards.forEach(function (x) {
        var sc = score(x, q);
        var show = (!tag || (' ' + x.el.dataset.tags + ' ').indexOf(' ' + tag + ' ') > -1) && sc > -1;
        x.el.hidden = !show; if (show) n++;
        if (q && sc > -1) hits.push({ x: x, s: sc });
      });
      // Gen 3 / MPP foam / EPP foam / ... headings: count what is showing, hide the empty ones.
      $$('.xgroup', xg).forEach(function (g) {
        var k = $$('.xcard', g).filter(function (c) { return !c.hidden; }).length;
        g.hidden = !k; $('.n', g).textContent = k;
      });
      hits.sort(function (a, b) { return a.s - b.s || a.x.title.length - b.x.title.length || a.x.title.localeCompare(b.x.title); });
      shown = hits.slice(0, 8).map(function (h) { return h.x; });
      var tb = tag ? $('#x-chips button[data-t="' + tag + '"]') : null, tl = tb ? tb.dataset.label + ' ' : '';
      $('#x-count').innerHTML = q
        ? n + (tag ? ' ' + tl : ' of ' + cards.length + ' ') + 'paddles match &ldquo;' + esc(xq.value.trim()) + '&rdquo; <button type="button" class="linkish" id="x-clear">Show all</button>'
        : tag ? 'Showing ' + n + ' ' + tl + 'paddles <button type="button" class="linkish" id="x-clear">Show all ' + cards.length + '</button>'
        : n + ' paddles';
      var cl = $('#x-clear');
      if (cl) cl.addEventListener('click', function () { xq.value = ''; closeSugg(); setTag(''); });
      if (!fromTyping) return;
      if (!q) { closeSugg(); return; }
      sugg.innerHTML = shown.length
        ? shown.map(function (x, i) { return '<li role="option" id="x-sugg-' + i + '" aria-selected="false"><a href="' + esc(x.href) + '"><strong>' + esc(x.title) + '</strong><span>' + (x.center ? esc(x.center) + ' &middot; ' : '') + esc(x.core) + '</span></a></li>'; }).join('') +
          (hits.length > shown.length ? '<li class="more"><a href="#all-xrays">See all ' + hits.length + ' matches</a></li>' : '')
        : '<li class="none">No X-ray yet for &ldquo;' + esc(xq.value.trim()) + '&rdquo;. <a href="paddles.html">Search the paddle database</a></li>';
      sugg.hidden = false; xq.setAttribute('aria-expanded', 'true');
      setActive(shown.length ? 0 : -1);
      var more = $('li.more a', sugg);
      if (more) more.addEventListener('click', closeSugg);
    };
    // Core filter: the chips, the core badges on each card and the "See all" links all call setTag.
    var chips = $$('#x-chips button');
    var setTag = function (t, scroll) {
      var b = chips.filter(function (c) { return c.dataset.t === (t || ''); })[0];
      if (!b) { b = chips[0]; t = ''; }
      tag = t || '';
      chips.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      if (history.replaceState) {
        var u = new URL(location.href);
        if (tag) u.searchParams.set('core', tag); else u.searchParams['delete']('core');
        history.replaceState(null, '', u.pathname + u.search + u.hash);
      }
      xr();
      // Bring the "Showing N paddles" line to the top, under the sticky header, so the results
      // are in view right away (on a phone the chips sit far above the first card).
      if (scroll) {
        var g = $('#x-count'), h = $('.site-header');
        if (g) {
          var top = g.getBoundingClientRect().top + window.pageYOffset - (h ? h.offsetHeight : 0) - 12;
          var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
          window.scrollTo({ top: Math.max(top, 0), behavior: reduce ? 'auto' : 'smooth' });
        }
      }
    };
    chips.forEach(function (b) { b.addEventListener('click', function () { setTag(b.dataset.t, true); }); });
    document.addEventListener('click', function (ev) {
      var a = ev.target.closest('a.xtag[data-t]');
      if (!a || ev.metaKey || ev.ctrlKey || ev.shiftKey) return;
      ev.preventDefault();
      setTag(a.dataset.t, true);
    });
    xq.addEventListener('input', function () { xr(true); });
    xq.addEventListener('focus', function () { if (xq.value.trim()) xr(true); });
    xq.addEventListener('keydown', function (ev) {
      if (ev.key === 'ArrowDown' && shown.length) { ev.preventDefault(); if (sugg.hidden) xr(true); setActive(Math.min(active + 1, shown.length - 1)); }
      else if (ev.key === 'ArrowUp' && shown.length) { ev.preventDefault(); setActive(Math.max(active - 1, 0)); }
      else if (ev.key === 'Enter') {
        ev.preventDefault();
        if (!norm(xq.value)) return;
        if (sugg.hidden) xr(true);
        if (shown.length) go(shown[Math.max(active, 0)].href);
        else { closeSugg(); var g = $('#all-xrays'); if (g) g.scrollIntoView({ behavior: 'smooth' }); }
      }
      else if (ev.key === 'Escape') closeSugg();
    });
    document.addEventListener('click', function (ev) { if (!ev.target.closest('.xfind')) closeSugg(); });
    // lab.html?q=jade fills the search box, so a search can be shared as a link.
    var q0 = new URLSearchParams(location.search).get('q');
    if (q0) xq.value = q0;
    // lab.html?core=honeycomb opens the list filtered to that core.
    var c0 = new URLSearchParams(location.search).get('core');
    if (c0) setTag(c0.toLowerCase()); else xr();
  }
})();

/* ---------- generic sortable tables ---------- */
(function () {
  document.querySelectorAll('table.sortable').forEach(function (t) {
    var ths = Array.prototype.slice.call(t.querySelectorAll('thead th'));
    ths.forEach(function (th, i) {
      var b = th.querySelector('button'); if (!b) return;
      b.addEventListener('click', function () {
        var dir = th.getAttribute('aria-sort') === 'descending' ? 1 : -1;
        if (!th.hasAttribute('aria-sort') && i === 0) dir = 1;
        ths.forEach(function (x) { x.removeAttribute('aria-sort'); });
        th.setAttribute('aria-sort', dir > 0 ? 'ascending' : 'descending');
        var tb = t.tBodies[0], rows = Array.prototype.slice.call(tb.rows);
        rows.sort(function (a, b) {
          var x = a.cells[i].dataset.v || a.cells[i].textContent.trim(), y = b.cells[i].dataset.v || b.cells[i].textContent.trim();
          // Dashes (no raw value for that session) always sort last.
          var dx = /^[\u2013-]$/.test(x), dy = /^[\u2013-]$/.test(y);
          if (dx || dy) return dx === dy ? 0 : (dx ? 1 : -1);
          var nx = parseFloat(x), ny = parseFloat(y);
          if (!isNaN(nx) && !isNaN(ny)) return (nx - ny) * dir;
          return x.localeCompare(y) * dir;
        });
        rows.forEach(function (r) { tb.appendChild(r); });
      });
    });
  });
})();

/* ---------- Arm & Elbow Score page: sort the one ranking by wrist or elbow ---------- */
(function () {
  var bar = document.querySelector('.arm-tabs');
  var list = document.querySelector('.duo-ladder');
  if (!bar || !list) return;
  var btns = Array.prototype.slice.call(bar.querySelectorAll('[data-sort]'));
  var rows = Array.prototype.slice.call(list.children);
  var val = function (li, key) { var v = li.getAttribute('data-' + key); return v === '' ? -1 : +v; };
  var sort = function (key) {
    var other = key === 'wrist' ? 'elbow' : 'wrist';
    btns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-sort') === key ? 'true' : 'false'); });
    rows.slice().sort(function (a, b) { return val(b, key) - val(a, key) || val(b, other) - val(a, other); }).forEach(function (li, i) {
      li.querySelector('.arm-rank').textContent = val(li, key) < 0 ? '\u2013' : i + 1;
      list.appendChild(li);
    });
    list.setAttribute('data-by', key);
  };
  // Old links to the Elbow Score (#elbow-score, #elbow-<paddle>) open the list sorted by elbow.
  var fromHash = function () { if (/^#elbow-(?!details)/.test(location.hash)) sort('elbow'); };
  bar.hidden = false;
  sort('wrist');
  fromHash();
  window.addEventListener('hashchange', fromHash);
  btns.forEach(function (b) { b.addEventListener('click', function () { sort(b.getAttribute('data-sort')); }); });
})();

/* ---------- Deep links: page.html#paddle-id lands on that paddle ---------- */
// The lab pages are long and full of images. Without this, a link like specs.html#rpm-jade
// can end up under the sticky header, or images loading above the paddle push it off screen,
// so it looks like the link just opened the page. This puts the paddle in view and flashes it.
(function () {
  var header = document.querySelector('.site-header');
  var timer = null;
  var find = function () {
    var id = location.hash.slice(1);
    if (!id) return null;
    try { id = decodeURIComponent(id); } catch (err) {}
    var el = document.getElementById(id);
    return el && el.id !== 'site-nav' ? el : null;
  };
  var reveal = function (el) {
    for (var p = el; p && p !== document.body; p = p.parentElement) {
      if (p.tagName === 'DETAILS') p.open = true;
      if (p.hidden) p.hidden = false;
    }
  };
  var place = function (el) {
    var off = (header ? header.getBoundingClientRect().height : 0) + 14;
    var y = Math.max(0, Math.round(el.getBoundingClientRect().top + window.pageYOffset - off));
    if (Math.abs(window.pageYOffset - y) > 2) window.scrollTo(0, y);
  };
  var go = function () {
    var el = find();
    if (!el) return;
    reveal(el);
    place(el);
    if (!/^(SECTION|H1|H2|H3|MAIN|BODY)$/.test(el.tagName)) {
      el.classList.remove('rx-hit'); void el.offsetWidth; el.classList.add('rx-hit');
    }
    // Keep it in place while images above it finish loading (on a phone that can take a few
    // seconds), until the page has been still for 1.5 s after load, or the reader scrolls.
    clearTimeout(timer);
    var stopped = false, t0 = Date.now(), still = 0, lastH = -1;
    var stop = function () { stopped = true; };
    ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function (ev) { window.addEventListener(ev, stop, { once: true, passive: true }); });
    var tick = function () {
      if (stopped || Date.now() - t0 > 15000) return;
      place(el);
      var h = document.documentElement.scrollHeight;
      still = (h === lastH && document.readyState === 'complete') ? still + 1 : 0;
      lastH = h;
      if (still < 12) timer = setTimeout(tick, 120);
    };
    timer = setTimeout(tick, 120);
  };
  if ('scrollRestoration' in history && location.hash) history.scrollRestoration = 'manual';
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
  window.addEventListener('load', function () { var el = find(); if (el) place(el); });
  window.addEventListener('hashchange', go);
})();

/* ---------- YouTube: tap thumbnail to play ---------- */
(function () {
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('a.video.yt[data-yt]');
    if (!a || ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
    ev.preventDefault();
    var f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(a.dataset.yt) + '?autoplay=1&rel=0';
    f.title = a.getAttribute('aria-label') || 'YouTube video';
    f.allow = 'accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture';
    f.allowFullscreen = true;
    var d = document.createElement('div'); d.className = a.className.replace(' yt', ''); d.appendChild(f);
    a.parentNode.replaceChild(d, a);
  });
})();

/* ---------- Grit in 3D: load and play clips only while on screen ---------- */
(function () {
  var vids = document.querySelectorAll('video[data-lazy-src]');
  if (!vids.length) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function load(v) { if (!v.src) { v.src = v.dataset.lazySrc; } }
  if (reduce || !('IntersectionObserver' in window)) {
    /* no autoplay: show the poster with controls; nothing downloads until play is pressed (preload=none) */
    vids.forEach(function (v) { v.controls = true; load(v); });
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      var v = en.target;
      if (en.isIntersecting) { load(v); var p = v.play(); if (p && p.catch) p.catch(function () { v.controls = true; }); }
      else if (v.src) { v.pause(); }
    });
  }, { rootMargin: '200px 0px', threshold: 0.25 });
  vids.forEach(function (v) { io.observe(v); });
})();

/* ---------- Visitor counter: count taps on shop links (does nothing while the counter is off) ---------- */
document.querySelectorAll('a[rel~="sponsored"]').forEach(function (a) {
  a.setAttribute('data-goatcounter-click', 'shop-' + a.hostname.replace(/^www\./, ''));
});
