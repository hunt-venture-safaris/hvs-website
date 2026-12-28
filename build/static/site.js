/* Hunt Venture Safaris — navigation, hunt filter, enquiry form. No dependencies. */
(function () {
  'use strict';

  /* Enquiry tracking (Vercel Web Analytics). Counts contact clicks and form enquiries by page. */
  function track(name, data) { try { if (window.va) window.va('event', { name: name, data: data }); } catch (e) {} try { if (window.gtag) window.gtag('event', name.toLowerCase().replace(/[^a-z0-9]+/g, '_').slice(0, 40), data || {}); } catch (e) {} }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var href = a.getAttribute('href') || '';
    var kind = /^https:\/\/wa\.me\//.test(href) ? 'WhatsApp click' : /^mailto:/.test(href) ? 'Email click' : /^tel:/.test(href) ? 'Call click' : '';
    if (!kind) {
      if (/\/(plan-your-hunt|es\/planificar-caceria)\//.test(href) && !/\/(plan-your-hunt|es\/planificar-caceria)\//.test(location.pathname)) kind = 'Plan your hunt click';
      else return;
    }
    var place = a.id || (a.closest('.sticky-bar') ? 'sticky bar' : a.closest('footer') ? 'footer' : a.closest('header, nav') ? 'header' : 'page');
    track(kind, { page: location.pathname, place: place });
  });

  /* Mobile navigation */
  var nav = document.getElementById('nav');
  if (nav) {
    var toggle = nav.querySelector('.hvs-nav-toggle');
    var setOpen = function (open) {
      nav.setAttribute('data-open', String(open));
      toggle.setAttribute('aria-expanded', String(open));
    };
    toggle.addEventListener('click', function () { setOpen(nav.getAttribute('data-open') !== 'true'); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.getAttribute('data-open') === 'true') { setOpen(false); toggle.focus(); } });
  }

  var reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Navigation bar: shrinks and turns solid once the page scrolls */
  var header = document.querySelector('.site-header');
  if (header) {
    var ticking = false;
    var onScroll = function () {
      ticking = false;
      header.classList.toggle('is-scrolled', window.scrollY > 40);
    };
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
    onScroll();
  }

  /* Gentle reveal of cards and photos as they scroll into view */
  if ('IntersectionObserver' in window && !reduceMotion) {
    var sel = '.prose tbody tr, .combo-card, .hunt-card, .tw-item, .why-item, .hvs-rate, .terms-list > div, .guide-list li, .hvs-glance > div, .pro-photo, .video-grid > *';
    var items = Array.prototype.slice.call(document.querySelectorAll(sel)).filter(function (el) {
      return !el.closest('.site-header, .enquiry, footer') && el.getBoundingClientRect().top > window.innerHeight * 0.9;
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target, sibs = Array.prototype.indexOf.call(el.parentNode.children, el);
        el.style.transitionDelay = Math.min(sibs % 6, 5) * 70 + 'ms';
        el.classList.add('rv-in');
        io.unobserve(el);
        setTimeout(function () { el.style.transitionDelay = ''; }, 1200);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el) { el.classList.add('rv'); io.observe(el); });
  }

  /* Prices and figures count up the first time they come into view */
  if ('IntersectionObserver' in window && !reduceMotion) {
    var nums = Array.prototype.slice.call(document.querySelectorAll('.combo-price, .hvs-trust b, .hvs-rate p, .price-from'))
      .filter(function (el) { var t = el.textContent.trim(), m = t.match(/(\d[\d,]*)/); return m && el.children.length === 0 && (/US\$/.test(t) || /^\d[\d,]*\+$/.test(t)) && +m[1].replace(/,/g, '') >= 20; });
    var cio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target, txt = el.textContent, m = txt.match(/(\d[\d,]*)/), end = +m[1].replace(/,/g, ''), t0 = null;
        cio.unobserve(el);
        var step = function (t) {
          if (!t0) t0 = t;
          var p = Math.min(1, (t - t0) / 1100), v = Math.round(end * (1 - Math.pow(1 - p, 3)));
          el.textContent = txt.replace(m[1], v.toLocaleString('en-US'));
          if (p < 1) requestAnimationFrame(step); else el.textContent = txt;
        };
        requestAnimationFrame(step);
      });
    }, { threshold: 0.6 });
    nums.forEach(function (el) { cio.observe(el); });
  }

  /* 10-day weather forecast (MET Norway, CC BY 4.0). Loaded only when the strip comes into view; cached for an hour. */
  var wx = document.querySelector('.wx-band');
  if (wx) {
    var es = wx.getAttribute('data-lang') === 'es';
    var daysEl = wx.querySelector('.wx-days'), unitBtn = wx.querySelector('.wx-unit');
    var unit = 'C';
    try { unit = localStorage.getItem('hvs-unit') || (navigator.language === 'en-US' ? 'F' : 'C'); } catch (e) {}
    var current = null, lastDays = null;
    var ICON = {
      sun: '<circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/>',
      part: '<path d="M8.5 6.2a3.6 3.6 0 0 1 6.6 1.9"/><path d="M8.5 2.8v1.4M3.6 7.8H5M4.9 4.1l1 1"/><path d="M7.5 19.5h9.2a3.6 3.6 0 0 0 .3-7.2 5 5 0 0 0-9.6 1.2 3 3 0 0 0 .1 6z"/>',
      cloud: '<path d="M6.5 18.5h10.8a4 4 0 0 0 .4-8 5.6 5.6 0 0 0-10.8 1.4 3.3 3.3 0 0 0-.4 6.6z"/>',
      rain: '<path d="M6.5 14.5h10.8a4 4 0 0 0 .4-8 5.6 5.6 0 0 0-10.8 1.4 3.3 3.3 0 0 0-.4 6.6z"/><path d="M8.5 17.5l-1 2.5M12.5 17.5l-1 2.5M16.5 17.5l-1 2.5"/>',
      snow: '<path d="M6.5 13.5h10.8a4 4 0 0 0 .4-8 5.6 5.6 0 0 0-10.8 1.4 3.3 3.3 0 0 0-.4 6.6z"/><path d="M8 17.2v.1M12 19.2v.1M16 17.2v.1M10 21v.1M14 21v.1"/>',
      fog: '<path d="M4 9h16M6 13h12M4 17h16"/>',
      storm: '<path d="M6.5 14.5h10.8a4 4 0 0 0 .4-8 5.6 5.6 0 0 0-10.8 1.4 3.3 3.3 0 0 0-.4 6.6z"/><path d="M12.5 15l-2 3.5h3l-2 3.5"/>'
    };
    var LABEL = es ? { sun: 'Despejado', part: 'Parcialmente nuboso', cloud: 'Nuboso', rain: 'Lluvia', snow: 'Nieve', fog: 'Niebla', storm: 'Tormenta' }
                   : { sun: 'Clear', part: 'Partly cloudy', cloud: 'Cloudy', rain: 'Rain', snow: 'Snow', fog: 'Fog', storm: 'Thunder' };
    var RANK = { sun: 0, part: 1, cloud: 2, fog: 3, rain: 4, snow: 5, storm: 6 };
    var kind = function (code) {
      code = code || '';
      if (/thunder/.test(code)) return 'storm';
      if (/snow|sleet/.test(code)) return 'snow';
      if (/rain/.test(code)) return 'rain';
      if (/fog/.test(code)) return 'fog';
      if (/partlycloudy|fair/.test(code)) return 'part';
      if (/cloudy/.test(code)) return 'cloud';
      return 'sun';
    };
    var PKT = 5 * 3600 * 1000; /* Pakistan time, UTC+5 all year */
    var toDays = function (data) {
      var by = {}, order = [];
      (data.properties && data.properties.timeseries || []).forEach(function (ts) {
        var t = new Date(ts.time).getTime() + PKT, d = new Date(t), key = d.toISOString().slice(0, 10), hr = d.getUTCHours();
        if (!by[key]) { by[key] = { date: key, max: -99, min: 99, prec: 0, sym: null, symRank: -1, midday: null }; order.push(key); }
        var day = by[key], det = ts.data.instant.details, n1 = ts.data.next_1_hours, n6 = ts.data.next_6_hours, n12 = ts.data.next_12_hours;
        var tmp = det.air_temperature;
        if (typeof tmp === 'number') { day.max = Math.max(day.max, tmp); day.min = Math.min(day.min, tmp); }
        if (n6 && n6.details) {
          if (typeof n6.details.air_temperature_max === 'number') day.max = Math.max(day.max, n6.details.air_temperature_max);
          if (typeof n6.details.air_temperature_min === 'number') day.min = Math.min(day.min, n6.details.air_temperature_min);
        }
        if (n1 && n1.details) day.prec += n1.details.precipitation_amount || 0;
        else if (n6 && n6.details) day.prec += n6.details.precipitation_amount || 0;
        var sc = (n6 && n6.summary && n6.summary.symbol_code) || (n12 && n12.summary && n12.summary.symbol_code) || (n1 && n1.summary && n1.summary.symbol_code);
        if (sc) {
          var k = kind(sc);
          if (hr >= 11 && hr <= 13 && !day.midday) day.midday = k;
          if (RANK[k] > day.symRank) { day.symRank = RANK[k]; day.sym = k; }
        }
      });
      return order.map(function (k) { var d = by[k]; d.icon = (d.symRank >= 4 ? d.sym : d.midday || d.sym) || 'cloud'; return d; })
                  .filter(function (d) { return d.max > -99; }).slice(0, 10);
    };
    var fmtT = function (c) { return Math.round(unit === 'F' ? c * 9 / 5 + 32 : c) + '°'; };
    var render = function (days) {
      lastDays = days;
      unitBtn.textContent = '°' + unit;
      var locale = es ? 'es-ES' : 'en-GB';
      daysEl.innerHTML = days.map(function (d, i) {
        var dt = new Date(d.date + 'T12:00:00Z');
        var name = i === 0 ? (es ? 'Hoy' : 'Today') : dt.toLocaleDateString(locale, { weekday: 'short', timeZone: 'UTC' });
        var dm = dt.toLocaleDateString(locale, { day: 'numeric', month: 'short', timeZone: 'UTC' });
        var pr = d.prec >= 0.5 ? '<span class="wx-prec">' + (Math.round(d.prec * 10) / 10) + ' mm</span>' : '<span class="wx-prec wx-dry">–</span>';
        return '<div class="wx-day" role="listitem"><span class="wx-name">' + name + '</span><span class="wx-date">' + dm + '</span>' +
          '<svg class="wx-ico wx-' + d.icon + '" viewBox="0 0 24 24" role="img" aria-label="' + LABEL[d.icon] + '">' + ICON[d.icon] + '</svg>' +
          '<span class="wx-t"><b>' + fmtT(d.max) + '</b> <span>' + fmtT(d.min) + '</span></span>' + pr + '</div>';
      }).join('');
      daysEl.setAttribute('role', 'list');
    };
    var load = function (tab) {
      current = tab;
      wx.querySelectorAll('.wx-tab').forEach(function (b) { b.setAttribute('aria-selected', String(b === tab)); });
      var lat = (+tab.getAttribute('data-lat')).toFixed(4), lon = (+tab.getAttribute('data-lon')).toFixed(4), alt = tab.getAttribute('data-alt');
      var key = 'hvs-wx-' + tab.getAttribute('data-key');
      try {
        var c = JSON.parse(sessionStorage.getItem(key) || 'null');
        if (c && Date.now() - c.at < 3600 * 1000) { render(c.days); return; }
      } catch (e) {}
      daysEl.classList.add('is-loading');
      fetch('https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=' + lat + '&lon=' + lon + '&altitude=' + alt)
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(function (data) {
          var days = toDays(data);
          if (!days.length) throw new Error('empty');
          try { sessionStorage.setItem(key, JSON.stringify({ at: Date.now(), days: days })); } catch (e) {}
          if (current === tab) render(days);
        })
        .catch(function () { if (current === tab) daysEl.innerHTML = '<p class="wx-msg">' + (es ? 'La previsión no está disponible ahora mismo.' : 'The forecast is not available right now.') + '</p>'; })
        .then(function () { daysEl.classList.remove('is-loading'); });
    };
    wx.querySelectorAll('.wx-tab').forEach(function (b) { b.addEventListener('click', function () { load(b); }); });
    unitBtn.addEventListener('click', function () {
      unit = unit === 'C' ? 'F' : 'C';
      try { localStorage.setItem('hvs-unit', unit); } catch (e) {}
      if (lastDays) render(lastDays);
    });
    unitBtn.textContent = '°' + unit;
    var first = wx.querySelector('.wx-tab');
    if ('IntersectionObserver' in window) {
      var wio = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { wio.disconnect(); load(first); } }, { rootMargin: '300px 0px' });
      wio.observe(wx);
    } else load(first);
  }

  /* Auriga signature journeys carousel arrows */
  var auTrack = document.querySelector('.au-track');
  if (auTrack) {
    var auStep = function (d) { var c = auTrack.querySelector('.au-card'); auTrack.scrollBy({ left: d * ((c ? c.offsetWidth : 320) + 14) * 2, behavior: reduceMotion ? 'auto' : 'smooth' }); };
    var pv = document.querySelector('.au-prev'), nx = document.querySelector('.au-next');
    if (pv) pv.addEventListener('click', function () { auStep(-1); });
    if (nx) nx.addEventListener('click', function () { auStep(1); });
  }

  /* Hunts filter by month */
  var filter = document.getElementById('month-filter');
  if (filter) {
    var status = document.querySelector('.filter-status');
    filter.addEventListener('change', function () {
      var m = filter.value, shown = 0;
      document.querySelectorAll('.hunt-card[data-months]').forEach(function (card) {
        var ok = !m || card.getAttribute('data-months').split(' ').indexOf(m) > -1;
        card.hidden = !ok; if (ok) shown++;
      });
      if (status) status.textContent = m ? shown + ' / 5' : '';
    });
  }

  /* Enquiry form */
  var form = document.getElementById('enquiry');
  if (!form) return;
  var T = {};
  try { T = JSON.parse(document.getElementById('form-i18n').textContent); } catch (e) {}
  var params = new URLSearchParams(location.search);
  var pre = (params.get('hunt') || params.get('species') || '').split(',');
  form.querySelectorAll('input[name="hunt"]').forEach(function (c) { if (pre.indexOf(c.value) > -1) c.checked = true; });
  var combo = params.get('combo');
  var msg = form.querySelector('#message');
  if (combo && msg && !msg.value) msg.value = (document.documentElement.lang.indexOf('es') === 0 ? 'Me interesa el paquete ' : 'I would like to book the ') + combo.slice(0, 80) + '.';
  var src = params.get('source') || params.get('utm_source');
  if (src) form.querySelector('#source').value = src.slice(0, 40);

  var DRAFT = 'hvs-enquiry-draft';
  try {
    var saved = JSON.parse(sessionStorage.getItem(DRAFT) || 'null');
    if (saved) Object.keys(saved).forEach(function (k) {
      var el = form.elements[k];
      if (el && el.type !== 'checkbox' && !el.length && !el.value) el.value = saved[k];
    });
  } catch (e) {}
  form.addEventListener('input', function () {
    var d = {};
    ['name', 'email', 'phone', 'country', 'message', 'month', 'hunters', 'companions'].forEach(function (k) { if (form.elements[k]) d[k] = form.elements[k].value; });
    try { sessionStorage.setItem(DRAFT, JSON.stringify(d)); } catch (e) {}
  });

  function setError(fieldId, errId, msg) {
    var f = document.getElementById(fieldId), e = document.getElementById(errId);
    if (!f || !e) return;
    if (msg) { f.setAttribute('data-state', 'error'); e.textContent = msg; e.hidden = false; }
    else { f.removeAttribute('data-state'); e.textContent = ''; e.hidden = true; }
  }

  function buildMessage() {
    var hunts = Array.prototype.slice.call(form.querySelectorAll('input[name="hunt"]:checked')).map(function (c) { return c.getAttribute('data-label'); });
    var v = function (k) { return (form.elements[k] && form.elements[k].value || '').trim(); };
    var lines = [T.msg_intro || 'Hunt enquiry', ''];
    var add = function (label, val) { if (val) lines.push(label + ': ' + val); };
    add(T.msg_hunt, hunts.join(', '));
    add(T.msg_month, v('month'));
    add(T.msg_hunters, v('hunters'));
    add(T.msg_companions, v('companions'));
    add(T.msg_name, v('name'));
    add(T.msg_email, v('email'));
    add(T.msg_phone, v('phone'));
    add(T.msg_country, v('country'));
    if (v('source') && v('source') !== 'website') add(T.msg_source, v('source'));
    if (v('message')) { lines.push(''); lines.push(v('message')); }
    return { text: lines.join('\n'), hunts: hunts };
  }

  /* One question at a time (Typeform style). Without JavaScript the whole form shows as before. */
  var steps = Array.prototype.slice.call(form.querySelectorAll('.fstep'));
  var cur = 0;
  var nextBtn = form.querySelector('.fstep-next'), backBtn = form.querySelector('.fstep-back');
  var submitBtn = form.querySelector('button[type="submit"]'), hint = form.querySelector('.fstep-hint');
  var prog = form.querySelector('.fstep-progress');
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function validStep(i) {
    var n = steps[i] && steps[i].getAttribute('data-step');
    if (n === '4') {
      var nm = form.elements.name.value.trim();
      setError('fld-name', 'err-name', nm ? '' : T.err_name);
      if (!nm) { form.elements.name.focus(); return false; }
    }
    if (n === '5') {
      var em = form.elements.email.value.trim(), ph = form.elements.phone.value.trim();
      var bad = em && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(em);
      setError('fld-email', 'err-email', !em && !ph ? T.err_contact : (bad ? T.err_email : ''));
      if ((!em && !ph) || bad) { form.elements.email.focus(); return false; }
    }
    return true;
  }
  function show(i, dir) {
    cur = Math.max(0, Math.min(steps.length - 1, i));
    steps.forEach(function (s, k) {
      s.hidden = k !== cur;
      s.classList.remove('in-next', 'in-back');
      if (k === cur && !reduce && dir) { void s.offsetWidth; s.classList.add(dir > 0 ? 'in-next' : 'in-back'); }
    });
    var last = cur === steps.length - 1;
    backBtn.hidden = cur === 0;
    nextBtn.hidden = last;
    submitBtn.hidden = !last;
    if (hint) hint.hidden = last;
    prog.querySelector('.fstep-bar span').style.width = Math.round((cur + 1) / steps.length * 100) + '%';
    prog.querySelector('.fstep-count').textContent = (T.step_of || 'Step {n} of {t}').replace('{n}', cur + 1).replace('{t}', steps.length);
    if (dir) {
      var q = steps[cur].querySelector('.fstep-q');
      var top = form.getBoundingClientRect().top + scrollY - 110;
      if (scrollY > top) scrollTo({ top: top, behavior: reduce ? 'auto' : 'smooth' });
      var field = steps[cur].querySelector('input:not([type="checkbox"]):not([type="hidden"]), select, textarea');
      setTimeout(function () { (field && matchMedia('(pointer: fine)').matches ? field : q).focus({ preventScroll: true }); }, reduce ? 0 : 260);
      try { if (window.gtag) gtag('event', 'enquiry_step', { step: cur + 1 }); } catch (e) {}
    }
  }
  if (steps.length) {
    form.classList.add('is-stepped');
    prog.hidden = false;
    nextBtn.addEventListener('click', function () { if (validStep(cur)) show(cur + 1, 1); });
    backBtn.addEventListener('click', function () { show(cur - 1, -1); });
    form.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && e.target.tagName !== 'TEXTAREA' && e.target.type !== 'submit' && cur < steps.length - 1 && !e.target.closest('.send-panel')) {
        e.preventDefault(); if (validStep(cur)) show(cur + 1, 1);
      }
    });
    show(0, 0);
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var name = form.elements.name.value.trim(), email = form.elements.email.value.trim(), phone = form.elements.phone.value.trim();
    var ok = true;
    setError('fld-name', 'err-name', name ? '' : T.err_name); if (!name) ok = false;
    var emailBad = email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    setError('fld-email', 'err-email', !email && !phone ? T.err_contact : (emailBad ? T.err_email : ''));
    if ((!email && !phone) || emailBad) ok = false;
    var consent = form.elements.consent.checked;
    setError('fld-consent', 'err-consent', consent ? '' : T.err_consent); if (!consent) ok = false;
    var summary = document.getElementById('form-error');
    if (!ok && steps.length) {
      var errStep = form.querySelector('[data-state="error"]');
      var st = errStep && errStep.closest('.fstep');
      if (st && st.hidden) { show(steps.indexOf(st), -1); return; }
    }
    if (!ok) {
      summary.hidden = false; summary.focus();
      var first = form.querySelector('[data-state="error"] input');
      if (first) setTimeout(function () { first.focus(); }, 50);
      return;
    }
    summary.hidden = true;
    var msg = buildMessage();
    track('Enquiry form', { hunts: (msg.hunts.join(', ') || 'none').slice(0, 250), source: form.elements.source ? form.elements.source.value : 'website' });
    var endpoint = form.getAttribute('data-endpoint');
    if (endpoint) {
      var btn = form.querySelector('button[type="submit"]'); var label = btn.textContent;
      btn.disabled = true; btn.textContent = T.sending || '…';
      var fd = new FormData(form); fd.append('summary', msg.text); fd.append('hunts', msg.hunts.join(', '));
      fetch(endpoint, { method: 'POST', body: fd, headers: { 'Accept': 'application/json' } })
        .then(function (r) { if (!r.ok) throw new Error(r.status); try { sessionStorage.removeItem(DRAFT); } catch (e) {} location.href = form.getAttribute('data-thanks'); })
        .catch(function () { btn.disabled = false; btn.textContent = label; showSend(msg, T.send_failed); });
      return;
    }
    showSend(msg);
  });

  function showSend(msg, note) {
    var panel = document.getElementById('send-panel');
    document.getElementById('send-preview').textContent = msg.text;
    document.getElementById('send-wa').href = 'https://wa.me/923111667829?text=' + encodeURIComponent(msg.text);
    var subject = (T.msg_intro || 'Hunt enquiry') + (msg.hunts.length ? ' — ' + msg.hunts.join(', ') : '');
    document.getElementById('send-mail').href = 'mailto:huntventuresafaris@gmail.com?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(msg.text);
    document.getElementById('send-wa').setAttribute('target', '_blank');
    if (note) { var p = panel.querySelector('.hvs-success p'); if (p) p.textContent = note; }
    panel.hidden = false; panel.focus();
    panel.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }

  /* After the enquiry is handed to WhatsApp or email, show the thank-you page.
     Its page views, tagged with UTM values, count enquiries in Vercel Web Analytics (free plan). */
  function toThanks(channel) {
    var hunts = Array.prototype.slice.call(form.querySelectorAll('input[name="hunt"]:checked')).map(function (c) { return c.value; });
    var src = form.elements.source ? form.elements.source.value : 'website';
    var q = '?utm_source=' + encodeURIComponent(src || 'website') + '&utm_medium=enquiry&utm_campaign=' + channel +
            '&utm_content=' + encodeURIComponent(hunts.join('+') || 'none');
    try { sessionStorage.removeItem(DRAFT); } catch (e) {}
    setTimeout(function () { location.href = form.getAttribute('data-thanks') + q; }, channel === 'email' ? 1500 : 800);
  }
  ['send-wa', 'send-mail'].forEach(function (id) {
    var el = document.getElementById(id);
    if (el) el.addEventListener('click', function () { toThanks(id === 'send-wa' ? 'whatsapp' : 'email'); });
  });

  var copyBtn = document.getElementById('send-copy');
  if (copyBtn) copyBtn.addEventListener('click', function () {
    var text = document.getElementById('send-preview').textContent;
    var done = function () { var span = copyBtn.lastChild; var old = span.textContent; span.textContent = ' ' + (T.copied || 'Copied'); setTimeout(function () { span.textContent = old; }, 1800); };
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, function () {});
  });
})();

/* Gallery: filters and lightbox */
(function () {
  var grid = document.querySelector('.gal-grid');
  if (!grid) return;
  var items = Array.prototype.slice.call(grid.querySelectorAll('.gal-item'));
  document.querySelectorAll('.gal-chip').forEach(function (chip) {
    chip.addEventListener('click', function () {
      var f = chip.getAttribute('data-filter');
      document.querySelectorAll('.gal-chip').forEach(function (c) { c.setAttribute('aria-pressed', c === chip ? 'true' : 'false'); });
      items.forEach(function (it) { it.hidden = !(f === 'all' || it.getAttribute('data-cat') === f); });
    });
  });
  var box = document.querySelector('.gal-box');
  if (!box || typeof box.showModal !== 'function') return;
  var img = box.querySelector('img'), cap = box.querySelector('figcaption'), cur = 0;
  function visible() { return items.filter(function (it) { return !it.hidden; }); }
  function show(it) {
    var a = it.querySelector('a'), t = it.querySelector('figcaption').textContent;
    img.src = a.getAttribute('href'); img.alt = t; cap.textContent = t; cur = visible().indexOf(it);
  }
  function step(d) { var v = visible(); if (!v.length) return; show(v[(cur + d + v.length) % v.length]); }
  items.forEach(function (it) {
    it.querySelector('a').addEventListener('click', function (e) { e.preventDefault(); show(it); box.showModal(); });
  });
  box.querySelector('.gal-close').addEventListener('click', function () { box.close(); });
  box.querySelector('.gal-prev').addEventListener('click', function () { step(-1); });
  box.querySelector('.gal-next').addEventListener('click', function () { step(1); });
  box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
  box.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') step(-1);
    if (e.key === 'ArrowRight') step(1);
  });
})();

/* Markhor auction alerts */
(function () {
  'use strict';
  /* Markhor auction alerts: post to the Google Form, show a confirmation in place. */
  Array.prototype.forEach.call(document.querySelectorAll('.signup-form'), function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var email = f.elements.email.value.trim(), err = f.querySelector('.signup-error');
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { err.hidden = false; f.elements.email.focus(); return; }
      err.hidden = true;
      var body = new URLSearchParams();
      body.append(f.getAttribute('data-f-email'), email);
      body.append(f.getAttribute('data-f-name'), f.elements.name.value.trim());
      body.append(f.getAttribute('data-f-country'), f.elements.country.value.trim());
      body.append(f.getAttribute('data-f-page'), location.pathname);
      var btn = f.querySelector('button'); btn.disabled = true;
      var done = function () {
        var box = f.parentNode, ok = box.querySelector('.signup-done');
        f.hidden = true; ok.hidden = false; ok.focus();
        try { if (window.va) window.va('event', { name: 'Auction alert sign-up', data: { page: location.pathname } }); } catch (x) {}
      };
      fetch(f.getAttribute('data-action'), { method: 'POST', mode: 'no-cors', body: body }).then(done, function () { btn.disabled = false; err.hidden = false; });
    });
  });
})();

/* WhatsApp taps: route through /go/whatsapp/<page>/ so Vercel Analytics counts them per page. */
(function () {
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="https://wa.me/"]');
    if (!a || e.defaultPrevented || e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    var t = '';
    try { t = new URL(a.href).searchParams.get('text') || ''; } catch (x) {}
    /* the page the tap came from goes in the path (/go/whatsapp/hunts/himalayan-ibex/), which the Hobby plan reports */
    var from = location.pathname.replace(/^\/+|\/+$/g, '') || 'home';
    e.preventDefault();
    location.href = '/go/whatsapp/' + from + '/' + (t ? '?t=' + encodeURIComponent(t) : '');
  });
})();

/* YouTube click-to-play: load the player only when pressed */
document.addEventListener('click', function (e) {
  var b = e.target.closest && e.target.closest('.yt-btn');
  if (!b) return;
  var box = b.parentNode, id = box.getAttribute('data-yt');
  if (!/^[\w-]{11}$/.test(id)) return;
  var f = document.createElement('iframe');
  f.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0';
  f.title = b.querySelector('img').alt;
  f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
  f.allowFullscreen = true;
  box.replaceChildren(f);
});
