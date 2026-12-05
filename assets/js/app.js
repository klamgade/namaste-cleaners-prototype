/* Namaste Aussie Cleaners: Phase 1 prototype script.
   One file, no framework. Sections: config, prices, job parser + estimate,
   hero estimator, call + test message (MOCK), chat assistant + voice,
   quote form, nav/menu, PWA bits. Search "MOCK" for everything simulated. */
(function () {
  'use strict';
  var d = document, w = window;
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); };

  /* ===================== Config (edit here) ===================== */
  var CONFIG = {
    phoneDisplay: '045 251 7812',          // [[CONFIRM: number is 0452 517 812]]
    phoneTel: '+61452517812',
    // Mobile that receives the lead text when a visitor taps "Call".
    // Same as the business mobile, per the brief. [[CONFIRM: which mobile gets lead texts]]
    notifyMobileDisplay: '045 251 7812',
    // 'mock' = nothing is sent; the text is saved to this browser's Test outbox.
    // Phase 2 swaps this for a server endpoint + SMS provider ([[CONFIRM: provider and cost]]).
    smsMode: 'mock',
    formEndpoint: '',                       // [[ADD: form endpoint]] (Formspree / Web3Forms)
    email: 'info@namasteaussiecleaners.com.au'
  };
  w.NAMASTE_CONFIG = CONFIG;

  /* ===================== Prices (single source: assets/data/prices.json) ===================== */
  var PRICES = w.NAMASTE_PRICES || { services: [] };
  function byId(id) { for (var i = 0; i < PRICES.services.length; i++) if (PRICES.services[i].id === id) return PRICES.services[i]; return null; }
  var aud = new Intl.NumberFormat('en-AU', { style: 'currency', currency: 'AUD', maximumFractionDigits: 0 });
  // Prefer the live JSON when served over http(s), so editing prices.json is enough.
  if (location.protocol.indexOf('http') === 0 && w.fetch) {
    fetch(d.documentElement.getAttribute('data-root') + 'assets/data/prices.json', { cache: 'no-cache' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) { if (j && j.services) { PRICES = j; renderPriceTables(); } })
      .catch(function () {});
  }
  function renderPriceTables() {
    $$('[data-price-table]').forEach(function (tb) {
      tb.innerHTML = PRICES.services.filter(function (s) { return s.offered; }).map(function (s) {
        var f = s.site_figures.slice().sort(function (a, b) { return a - b; });
        var unit = s.unit === 'visit' ? '' : ' per ' + s.unit;
        var conflict = f.length > 1 ? '<span class="block text-xs text-amber-800">Site shows ' + f.map(function (x) { return aud.format(x); }).join(' / ') + ' [[CONFIRM]]</span>' : '<span class="block text-xs text-slate-500">[[CONFIRM]]</span>';
        return '<tr class="border-b border-line"><th scope="row" class="py-3 pr-3 text-left font-semibold text-ink">' + s.name + (s.duration ? '<span class="block text-xs font-normal text-slate-500">' + s.duration + '</span>' : '') + '</th><td class="py-3 text-right whitespace-nowrap"><span class="font-semibold text-ink">From ' + aud.format(f[0]) + unit + '</span>' + conflict + '</td></tr>';
      }).join('');
    });
  }

  /* ===================== Job parser ("understands" a free-text description) ===================== */
  var NUM = { one: 1, a: 1, an: 1, single: 1, two: 2, couple: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12, fifteen: 15, twenty: 20 };
  function toNum(s) { if (!s) return null; s = String(s).toLowerCase(); return /^\d+$/.test(s) ? parseInt(s, 10) : (NUM[s] || null); }
  var NUMRX = '(\\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|a|an|single|couple(?: of)?)';
  function findQty(t, nouns) {
    var m = t.match(new RegExp(NUMRX + '\\s*(?:x\\s*)?(?:[a-z-]+\\s){0,2}(?:' + nouns + ')\\b'));
    return m ? toNum(m[1].replace(' of', '')) : null;
  }
  var SYDNEY = ['sydney', 'parramatta', 'cbd', 'north sydney', 'chatswood', 'bondi', 'penrith', 'liverpool', 'blacktown', 'ryde', 'hornsby', 'sutherland', 'cronulla', 'newtown', 'inner west', 'eastern suburbs', 'north shore', 'northern beaches', 'manly', 'hills district', 'norwest', 'castle hill', 'western sydney', 'surry hills', 'pyrmont', 'macquarie park', 'bankstown', 'campbelltown', 'strathfield', 'burwood', 'mascot', 'alexandria', 'st leonards', 'homebush', 'olympic park'].sort(function (a, b) { return b.length - a.length; });
  function understand(text) {
    var t = ' ' + (text || '').toLowerCase().replace(/[’']/g, "'") + ' ';
    var r = { items: [], details: [], region: null, place: null, frequency: null, when: null, afterHours: false, raw: (text || '').trim() };
    PRICES.services.forEach(function (s) {
      if (!s.offered) return;
      for (var i = 0; i < s.keywords.length; i++) {
        if (t.indexOf(s.keywords[i]) > -1 && (s.keywords[i].length > 3 || new RegExp('\\b' + s.keywords[i] + '\\b').test(t))) { r.items.push({ id: s.id, qty: 1, assumed: s.unit !== 'visit' }); break; }
      }
    });
    var ids = r.items.map(function (i) { return i.id; });
    // A deep clean mentioned together with end of lease is the same job.
    if (ids.indexOf('end-of-lease') > -1) r.items = r.items.filter(function (i) { return i.id !== 'deep-clean' && i.id !== 'home-regular'; });
    var beds = findQty(t, 'bed|beds|bedroom|bedrooms|br|bdr');
    var baths = findQty(t, 'bath|baths|bathroom|bathrooms');
    r.items.forEach(function (it) {
      if (it.id === 'carpet') { var q = findQty(t, 'room|rooms|carpeted rooms'); if (!q && beds) q = beds; if (q) { it.qty = q; it.assumed = false; } }
      if (it.id === 'upholstery') { var s = findQty(t, 'sofa|sofas|couch|couches|seater|armchair|armchairs'); if (s) { it.qty = s; it.assumed = false; } }
    });
    if (beds) r.details.push(beds + ' bedroom' + (beds > 1 ? 's' : ''));
    if (baths) r.details.push(baths + ' bathroom' + (baths > 1 ? 's' : ''));
    var desks = findQty(t, 'desk|desks|staff|people|person|workstation|workstations|employees');
    if (desks) r.details.push(desks + ' desks/staff');
    var m2 = t.match(/(\d{2,5})\s*(?:m2|m²|sqm|square met)/); if (m2) r.details.push(m2[1] + ' m²');
    var storey = t.match(/(\d|two|three|single|double)[\s-]*(?:storey|story)/); if (storey) r.details.push(storey[0].trim());
    if (/\b(pet|pets|dog|dogs|cat|cats)\b/.test(t)) r.details.push('pets at home');
    if (/after[\s-]?hours|night|evening|before 7|early morning/.test(t)) { r.afterHours = true; r.details.push('after hours'); }
    var f = t.match(/\b(daily|weekly|fortnightly|monthly|one-off|one off|once)\b/); if (f) r.frequency = f[1].replace('once', 'one-off').replace('one off', 'one-off');
    var wh = t.match(/\b(today|tomorrow|this week|next week|this weekend|next weekend|asap|urgent|(?:this|next)?\s?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday))\b/); if (wh) r.when = wh[0].trim();
    for (var i = 0; i < SYDNEY.length; i++) if (t.indexOf(SYDNEY[i]) > -1) { r.region = 'Sydney'; r.place = SYDNEY[i].replace(/\b\w/g, function (c) { return c.toUpperCase(); }).replace('Cbd', 'CBD'); break; }
    if (!r.region && /adelaide/.test(t)) r.region = 'Adelaide';
    if (!r.region && /whyalla/.test(t)) r.region = 'Whyalla';
    if (r.place === 'Sydney') r.place = null;
    return r;
  }
  function estimate(items) {
    var lo = 0, hi = 0, lines = [], single = true;
    items.forEach(function (it) {
      var s = byId(it.id); if (!s) return;
      var f = s.site_figures.slice().sort(function (a, b) { return a - b; });
      var a = f[0] * it.qty, b = f[f.length - 1] * it.qty;
      if (f.length > 1) single = false;
      lo += a; hi += b;
      lines.push({ id: s.id, name: s.name, qty: it.qty, unit: s.unit, plural: s.unit_plural, assumed: it.assumed, lo: a, hi: b, each: f, duration: s.duration });
    });
    return { lo: lo, hi: hi, lines: lines, text: !lines.length ? '' : (lo === hi ? 'From ' + aud.format(lo) : aud.format(lo) + ' – ' + aud.format(hi)) };
  }
  function lineLabel(l) { return l.name + (l.unit !== 'visit' ? ' × ' + l.qty + ' ' + (l.qty > 1 ? l.plural : l.unit) : ''); }
  function summaryText(job, est, who) {
    var out = ['NEW WEBSITE LEAD (test)'];
    out.push('Job: ' + (est.lines.length ? est.lines.map(lineLabel).join('; ') : 'not sure yet'));
    if (est.text) out.push('Estimate shown: ' + est.text + ' (indicative, unconfirmed)');
    var bits = job.details.slice(); if (job.place || job.region) bits.push((job.place ? job.place + ', ' : '') + (job.region || '')); if (job.frequency) bits.push(job.frequency); if (job.when) bits.push('when: ' + job.when);
    if (bits.length) out.push('Details: ' + bits.join(' · '));
    if (job.raw) out.push('They wrote: "' + job.raw.slice(0, 240) + '"');
    if (who) { if (who.name) out.push('Name: ' + who.name); if (who.phone) out.push('Mobile: ' + who.phone); }
    out.push('They are calling you now from the website.');
    return out.join('\n');
  }
  w.NamasteAgent = { understand: understand, estimate: estimate };

  /* ===================== Shared job state ===================== */
  var STATE = { job: understand(''), est: estimate([]) };
  function setJob(job) {
    STATE.job = job; STATE.est = estimate(job.items);
    try { sessionStorage.setItem('namaste-job', JSON.stringify(job)); } catch (e) {}
  }
  try { var saved = JSON.parse(sessionStorage.getItem('namaste-job') || 'null'); if (saved && saved.items) setJob(saved); } catch (e) {}

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function announce(el, msg) { if (el) { el.textContent = ''; setTimeout(function () { el.textContent = msg; }, 30); } }

  /* ===================== Hero estimator ===================== */
  var est = $('#estimator');
  if (est) {
    var ta = $('#job-text', est), result = $('#est-result', est), live = $('#est-live', est);
    var addSel = $('#est-add', est);
    if (addSel) addSel.innerHTML = '<option value="">+ Add a service…</option>' + PRICES.services.filter(function (s) { return s.offered; }).map(function (s) { return '<option value="' + s.id + '">' + s.name + '</option>'; }).join('');
    $$('[data-example]', est).forEach(function (b) { b.addEventListener('click', function () { ta.value = b.getAttribute('data-example'); run(); }); });
    $('#est-form', est).addEventListener('submit', function (e) { e.preventDefault(); run(); });
    if (addSel) addSel.addEventListener('change', function () {
      if (!addSel.value) return; var job = STATE.job;
      if (!job.items.some(function (i) { return i.id === addSel.value; })) job.items.push({ id: addSel.value, qty: 1, assumed: byId(addSel.value).unit !== 'visit' });
      addSel.value = ''; setJob(job); draw();
    });
    result.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-act]'); if (!b) return;
      var id = b.getAttribute('data-id'), job = STATE.job, act = b.getAttribute('data-act');
      job.items = job.items.filter(function (it) {
        if (it.id !== id) return true;
        if (act === 'remove') return false;
        it.qty = Math.max(1, Math.min(30, it.qty + (act === 'plus' ? 1 : -1))); it.assumed = false; return true;
      });
      setJob(job); draw();
    });
    function run() {
      var text = ta.value.trim();
      if (!text) { ta.focus(); announce(live, 'Tell us about the job first, for example: end of lease clean, 2 bedroom unit in Parramatta.'); return; }
      est.classList.add('is-thinking');
      setTimeout(function () { est.classList.remove('is-thinking'); setJob(understand(text)); draw(true); }, 450);
    }
    function draw(focus) {
      var job = STATE.job, e = STATE.est;
      result.hidden = false;
      var html = '';
      if (!e.lines.length) {
        html = '<p class="text-ink font-semibold">We couldn’t match a service from that yet.</p><p class="mt-1 text-sm text-slate">Pick one below, or call and tell us. Every job gets a free quote.</p>';
      } else {
        html = '<p class="text-xs font-semibold uppercase tracking-wider text-eucalypt">Indicative price range</p>' +
          '<p class="font-display text-4xl font-semibold text-ink mt-1" data-range>' + e.text + '</p>' +
          '<ul class="mt-3 space-y-2">' + e.lines.map(function (l) {
            var stepper = l.unit !== 'visit' ? '<span class="inline-flex items-center rounded-full border border-line bg-white"><button type="button" class="size-9 rounded-full text-lg leading-none hover:bg-mist" data-act="minus" data-id="' + l.id + '" aria-label="Fewer ' + l.plural + '">−</button><span class="min-w-14 text-center text-sm">' + l.qty + ' ' + (l.qty > 1 ? l.plural : l.unit) + '</span><button type="button" class="size-9 rounded-full text-lg leading-none hover:bg-mist" data-act="plus" data-id="' + l.id + '" aria-label="More ' + l.plural + '">+</button></span>' : '';
            return '<li class="flex flex-wrap items-center gap-2 rounded-xl bg-mist px-3 py-2"><span class="flex-1 min-w-40 text-sm"><strong class="text-ink">' + esc(l.name) + '</strong><span class="block text-xs text-slate">' + (l.lo === l.hi ? 'from ' + aud.format(l.lo) : aud.format(l.lo) + ' – ' + aud.format(l.hi)) + (l.duration ? ' · ' + l.duration : '') + (l.assumed ? ' · quantity assumed, adjust' : '') + '</span></span>' + stepper + '<button type="button" class="size-9 rounded-full text-slate hover:bg-white" data-act="remove" data-id="' + l.id + '" aria-label="Remove ' + esc(l.name) + '">✕</button></li>';
          }).join('') + '</ul>';
      }
      var tags = job.details.slice(); if (job.region) tags.push((job.place ? job.place + ', ' : '') + job.region); if (job.frequency) tags.push(job.frequency); if (job.when) tags.push(job.when);
      if (tags.length) html += '<p class="mt-3 text-xs text-slate"><span class="font-semibold">We noted:</span> ' + tags.map(esc).join(' · ') + '</p>';
      if (job.region === 'Sydney') html += '<p class="mt-1 text-xs text-amber-800">Sydney coverage area [[CONFIRM: regions served]]</p>';
      html += '<p class="mt-3 rounded-lg border border-saffron/50 bg-saffron/10 px-3 py-2 text-xs text-ink"><strong>Indicative only, not a quote.</strong> Built from the “from” prices on our current website, which aren’t confirmed yet [[CONFIRM]]. Size, condition and frequency set the final price. GST [[CONFIRM]].</p>';
      result.querySelector('[data-body]').innerHTML = html;
      $('#est-actions', est).hidden = false;
      announce(live, e.lines.length ? 'Estimated range ' + e.text + '. Indicative only.' : 'No service matched yet.');
      if (focus) { var h = $('[data-range]', result) || result; h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: false }); }
    }
    if (STATE.job.raw && ta) { ta.value = STATE.job.raw; draw(); }
  }
  $$('[data-written-quote]').forEach(function (a) { a.addEventListener('click', function () { setJob(STATE.job); }); });

  /* ===================== Call + test message (MOCK SMS) ===================== */
  var dlg = $('#call-dialog');
  function outbox() { try { return JSON.parse(localStorage.getItem('namaste-test-outbox') || '[]'); } catch (e) { return []; } }
  function mockSendSms(to, body) {
    // MOCK: nothing leaves the browser. Phase 2: POST to /api/lead-sms (server holds the SMS provider key).
    return new Promise(function (resolve) {
      setTimeout(function () {
        var item = { id: Date.now(), to: to, body: body, at: new Date().toISOString(), status: 'simulated, not sent' };
        var list = outbox(); list.unshift(item);
        try { localStorage.setItem('namaste-test-outbox', JSON.stringify(list.slice(0, 50))); } catch (e) {}
        resolve(item);
      }, 900);
    });
  }
  function openCall() {
    if (!dlg || !dlg.showModal) { location.href = 'tel:' + CONFIG.phoneTel; return; }
    var job = STATE.job, e = STATE.est;
    $('[data-call-summary]', dlg).innerHTML = e.lines.length
      ? '<p class="text-sm"><strong>' + e.lines.map(function (l) { return esc(lineLabel(l)); }).join(', ') + '</strong></p><p class="text-sm text-slate">Indicative: ' + e.text + '</p>'
      : '<p class="text-sm text-slate">No job details yet. That’s fine, just tell the team on the call.</p>';
    dlg.querySelector('[data-stage="form"]').hidden = false;
    dlg.querySelector('[data-stage="sent"]').hidden = true;
    updatePreview();
    dlg.showModal();
  }
  function updatePreview() {
    if (!dlg) return;
    var who = { name: $('#call-name', dlg).value.trim(), phone: $('#call-phone', dlg).value.trim() };
    $('[data-sms-preview]', dlg).textContent = summaryText(STATE.job, STATE.est, who);
    var sms = $('[data-sms-self]', dlg);
    if (sms) sms.href = 'sms:' + CONFIG.phoneTel + '?&body=' + encodeURIComponent(summaryText(STATE.job, STATE.est, who).replace('NEW WEBSITE LEAD (test)\n', 'Hi Namaste, '));
  }
  if (dlg) {
    $$('input', dlg).forEach(function (i) { i.addEventListener('input', updatePreview); });
    $$('[data-close]', dlg).forEach(function (b) { b.addEventListener('click', function () { dlg.close(); }); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    $('#call-form', dlg).addEventListener('submit', function (e) {
      e.preventDefault();
      var btn = $('button[type=submit]', dlg), send = $('#call-send', dlg).checked;
      var who = { name: $('#call-name', dlg).value.trim(), phone: $('#call-phone', dlg).value.trim() };
      var go = function () {
        dlg.querySelector('[data-stage="form"]').hidden = true;
        var sent = dlg.querySelector('[data-stage="sent"]'); sent.hidden = false;
        $('[data-sent-note]', sent).textContent = send ? 'Test message saved to the Test outbox for ' + CONFIG.notifyMobileDisplay + '. In this prototype no SMS is actually sent.' : 'No details sent. Connecting you now.';
        $('[data-sent-tick]', sent).hidden = !send;
        $('a[href^="tel:"]', sent).focus();
        // On phones, start the call straight away.
        if (w.matchMedia('(pointer: coarse)').matches) setTimeout(function () { location.href = 'tel:' + CONFIG.phoneTel; }, 700);
      };
      if (!send) return go();
      btn.disabled = true; btn.querySelector('span').textContent = 'Sending details…';
      mockSendSms(CONFIG.notifyMobileDisplay, summaryText(STATE.job, STATE.est, who)).then(function () {
        btn.disabled = false; btn.querySelector('span').textContent = 'Send my details & call'; go();
      });
    });
  }
  d.addEventListener('click', function (e) {
    var b = e.target.closest('[data-call]'); if (!b) return;
    e.preventDefault(); openCall();
  });

  /* Test outbox page */
  var ob = $('#outbox-list');
  if (ob) {
    var draw2 = function () {
      var list = outbox();
      ob.innerHTML = list.length ? list.map(function (m) {
        return '<li class="rounded-2xl border border-line bg-white p-4 shadow-sm"><p class="text-xs text-slate">To ' + esc(m.to) + ' · ' + new Date(m.at).toLocaleString('en-AU') + ' · <span class="font-semibold text-amber-800">' + esc(m.status) + '</span></p><pre class="mt-2 whitespace-pre-wrap font-sans text-sm text-ink">' + esc(m.body) + '</pre></li>';
      }).join('') : '<li class="rounded-2xl border border-dashed border-line p-6 text-center text-slate">No test messages yet. Get an estimate on the home page, then tap “Call a team member now”.</li>';
    };
    draw2();
    var clr = $('#outbox-clear'); if (clr) clr.addEventListener('click', function () { localStorage.removeItem('namaste-test-outbox'); draw2(); });
  }

  /* ===================== Voice helpers (Web Speech API) ===================== */
  var SR = w.SpeechRecognition || w.webkitSpeechRecognition;
  var canSpeak = 'speechSynthesis' in w;
  function listen(btn, onText, onState) {
    if (!SR) return null;
    var rec = new SR(); rec.lang = 'en-AU'; rec.interimResults = true; rec.maxAlternatives = 1;
    var final = '';
    rec.onresult = function (ev) {
      var interim = ''; final = '';
      for (var i = 0; i < ev.results.length; i++) { if (ev.results[i].isFinal) final += ev.results[i][0].transcript; else interim += ev.results[i][0].transcript; }
      onText(final || interim, !!final);
    };
    rec.onerror = function (ev) { onState('error', ev.error); };
    rec.onend = function () { onState('end'); };
    try { rec.start(); onState('start'); } catch (e) { onState('error', e.message); }
    return rec;
  }
  var VOICE_MSG = {
    'not-allowed': 'Microphone is blocked. Click the icon left of the address bar, set Microphone to Allow, reload, or type instead.',
    'service-not-allowed': 'Voice input is blocked on this page. Open the site in its own tab over https, or type instead.',
    'no-speech': 'I didn’t hear anything. Tap the mic and try again, or type.',
    'audio-capture': 'No microphone found. Plug one in, or type instead.',
    'network': 'Voice input needs an internet connection (Chrome uses an online service). Type instead.',
    'aborted': ''
  };
  function voiceButton(btn, target, after, statusEl) {
    if (!btn) return;
    var say = function (m) { if (statusEl) statusEl.textContent = m; };
    if (!SR) { btn.disabled = true; btn.classList.add('opacity-50'); btn.setAttribute('aria-label', 'Voice input not supported in this browser'); say('Voice input isn’t supported in this browser. Use Chrome, Edge or Safari, or type instead.'); return; }
    if (!w.isSecureContext) { btn.disabled = true; btn.classList.add('opacity-50'); say('Voice input needs a secure (https) page. Type instead.'); return; }
    var rec = null;
    btn.addEventListener('click', function () {
      if (rec) { rec.stop(); return; }
      say('Asking for the microphone… choose Allow if your browser asks.');
      rec = listen(btn, function (txt, isFinal) { target.value = txt; if (isFinal && after) after(); }, function (st, err) {
        if (st === 'start') { btn.classList.add('is-listening'); btn.setAttribute('aria-pressed', 'true'); say('Listening… speak now. Tap the mic again to stop.'); }
        else {
          btn.classList.remove('is-listening'); btn.setAttribute('aria-pressed', 'false'); rec = null;
          if (st === 'error') say(err in VOICE_MSG ? VOICE_MSG[err] : 'Voice input didn’t work (' + err + '). Type instead.'); else if (/^(Listening|Asking)/.test(statusEl ? statusEl.textContent : '')) say('');
        }
      });
    });
  }
  function speak(text) {
    if (!canSpeak) return;
    try {
      w.speechSynthesis.cancel();
      var u = new SpeechSynthesisUtterance(text.replace(/\[\[[^\]]+\]\]/g, '').replace(/–/g, ' to ').replace(/\$/g, ' dollars ').replace(/ dollars (\d+)/g, ' $1 dollars'));
      u.lang = 'en-AU'; u.rate = 1.02;
      var v = w.speechSynthesis.getVoices().filter(function (x) { return /en-AU/i.test(x.lang); })[0]; if (v) u.voice = v;
      w.speechSynthesis.speak(u);
    } catch (e) {}
  }
  if (est) voiceButton($('#est-mic', est), $('#job-text', est), function () { $('#est-form', est).requestSubmit ? $('#est-form', est).requestSubmit() : null; }, $('#est-voice-status', est));

  /* ===================== Chat assistant (rule-based "agent", no AI service) ===================== */
  var panel = $('#chat-panel'), launcher = $('#chat-launcher');
  if (panel && launcher) {
    var cbody = $('.chat-body', panel), cform = $('#chat-form', panel), cin = $('#chat-input', panel), quick = $('.chat-quick', panel);
    var voiceOut = false, started = false, pending = null;
    var speakBtn = $('#chat-speak', panel);
    if (!canSpeak && speakBtn) speakBtn.hidden = true;
    if (speakBtn) speakBtn.addEventListener('click', function () { voiceOut = !voiceOut; speakBtn.setAttribute('aria-pressed', String(voiceOut)); speakBtn.querySelector('span').textContent = voiceOut ? 'Voice on' : 'Voice off'; if (!voiceOut) w.speechSynthesis.cancel(); else speak('Voice replies on.'); });
    voiceButton($('#chat-mic', panel), cin, function () { cform.requestSubmit ? cform.requestSubmit() : null; }, $('#chat-voice-status', panel));

    var add = function (who, html, steps) {
      var row = d.createElement('div');
      row.className = 'chat-msg chat-' + who;
      row.innerHTML = (steps ? '<p class="chat-steps">' + steps.map(function (s) { return '<span>✓ ' + s + '</span>'; }).join('') + '</p>' : '') + '<div class="chat-bubble">' + html + '</div>';
      cbody.appendChild(row); cbody.scrollTop = cbody.scrollHeight;
      return row;
    };
    var botSay = function (html, steps, actions) {
      var typing = add('bot', '<span class="chat-typing" aria-label="Typing"><i></i><i></i><i></i></span>');
      setTimeout(function () {
        typing.remove();
        add('bot', html, steps);
        setQuick(actions || ['Get a price estimate', 'Do you service Sydney?', 'Call a team member']);
        if (voiceOut) { var tmp = d.createElement('div'); tmp.innerHTML = html; speak(tmp.textContent); }
      }, 550);
    };
    var setQuick = function (list) {
      quick.innerHTML = list.map(function (q) { return '<button type="button" class="chat-chip">' + esc(q) + '</button>'; }).join('');
    };
    quick.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) handle(b.textContent); });
    cbody.addEventListener('click', function (e) { var b = e.target.closest('[data-chat-act]'); if (!b) return; var a = b.getAttribute('data-chat-act'); if (a === 'call') { openCall(); } });

    var FAQ = [
      { k: /area|sydney|adelaide|whyalla|where|suburb|cover|service .*(in|near)/, a: function () { return 'We clean across <strong>Sydney</strong>, <strong>Adelaide</strong> and <strong>Whyalla</strong> (our family’s home base). Exact Sydney suburbs are being confirmed [[ADD: Sydney regions]]. Not sure? Text us your suburb on <a href="sms:' + CONFIG.phoneTel + '">' + CONFIG.phoneDisplay + '</a>.'; } },
      { k: /product|clean with|chemical|eco|toxic|safe|steam|kids|pet|allerg/, a: function () { return 'We clean with <strong>steam</strong> and plant-based, non-toxic products only. That means no harsh chemicals, less water and less waste. Safe around kids and pets.'; } },
      { k: /police|check|clearance|wwc|working with children|trust|vetted/, a: function () { return 'Our team is <strong>police-cleared</strong>, and staff on childcare work hold Working With Children clearances. We’re family-owned and vetted. Insurance details are being confirmed [[CONFIRM: insurer and cover]].'; } },
      { k: /insur/, a: function () { return 'We’re fully insured. The insurer and cover amount are being confirmed for the new site [[CONFIRM: public liability amount]]. Ask on the call and we’ll send the certificate.'; } },
      { k: /pay|invoice|terms|card|bank|deposit/, a: function () { return 'Home visits pay on the day. <strong>Business clients can have 7 or 14-day invoice terms.</strong> We take bank transfer and all major cards.'; } },
      { k: /cancel|reschedul|change/, a: function () { return 'Give us <strong>24 hours’ notice</strong> to reschedule, free. Later changes cost 50% of the booking, and same-day cancellations are charged in full.'; } },
      { k: /hour|open|after.?hours|night|weekend|when can|available/, a: function () { return 'Office cleans can be done after hours. Our exact hours and weekend availability are being confirmed [[ADD: hours]]. Call and we’ll find a time.'; } },
      { k: /ndis|aged|disab|plan.?managed|carer|senior/, a: function () { return 'We do NDIS cleaning support and aged care cleaning with consistent team members and transparent billing. Whether we’re a registered NDIS provider is being confirmed [[CONFIRM]]. <a href="ndis-aged-care.html">See NDIS &amp; aged care</a>.'; } },
      { k: /gst/, a: function () { return 'Whether our prices include GST is being confirmed [[CONFIRM]]. Your written quote will spell it out.'; } },
      { k: /key|access|home|be there|need to be/, a: function () { return 'You don’t need to be home. Just arrange keys or a code. If we can’t get in, a small call-out fee applies.'; } },
      { k: /equipment|bring|supplies/, a: function () { return 'Yes, we bring our own steam equipment and eco products. For builders’ cleans that includes industrial steam and dust extraction.'; } },
      { k: /walk.?through|site visit|inspect/, a: function () { return 'For offices and sites we can arrange a walk-through to scope the job [[CONFIRM: free walk-throughs offered]]. Tap <em>Call a team member</em> or send a written quote request.'; } },
      { k: /^(hi|hello|hey|g'?day|namaste)\b/, a: function () { return 'G’day! Tell me about the job, like “end of lease, 2-bed unit in Parramatta, plus carpets”, and I’ll work out an indicative price range.'; } },
      { k: /human|person|someone|talk|speak|call/, a: function () { return 'Happy to connect you. I’ll text your job details to the team so they’re ready when they pick up. <button type="button" class="chat-cta" data-chat-act="call">Call a team member now</button>'; } }
    ];

    var handle = function (text) {
      text = (text || '').trim(); if (!text) return;
      add('user', esc(text)); cin.value = '';
      var low = text.toLowerCase();
      if (/^(get a price estimate|price|quote|how much|estimate|cost)/.test(low) && !understand(text).items.length) {
        pending = 'describe';
        return botSay('Sure. Describe the job in your own words: what needs cleaning, how big, where, and when. You can also tap the mic and say it.', null, ['End of lease, 3-bed house + 3 rooms carpet', 'Weekly office clean, 12 desks, Parramatta', 'Builders final clean, townhouse, next Friday']);
      }
      var job = understand(text);
      if (job.items.length) {
        // Merge with what we already know, then estimate.
        var known = STATE.job;
        if (pending === 'more' && known.items.length) { job.items.forEach(function (it) { if (!known.items.some(function (k) { return k.id === it.id; })) known.items.push(it); }); known.details = known.details.concat(job.details); known.region = job.region || known.region; known.place = job.place || known.place; known.when = job.when || known.when; known.frequency = job.frequency || known.frequency; known.raw = (known.raw + ' / ' + text).slice(0, 400); job = known; }
        setJob(job); pending = 'more';
        var e = STATE.est;
        var ask = [];
        if (!job.region) ask.push('which suburb it’s in');
        if (!job.when) ask.push('when you need it');
        if (e.lines.some(function (l) { return l.assumed; })) ask.push('how many ' + e.lines.filter(function (l) { return l.assumed; }).map(function (l) { return l.plural; }).join(' and '));
        var noted = job.details.slice(); if (job.region) noted.push((job.place ? job.place + ', ' : '') + job.region); if (job.frequency) noted.push(job.frequency); if (job.when) noted.push(job.when);
        return botSay('Here’s what I’ve got: <strong>' + e.lines.map(function (l) { return esc(lineLabel(l)); }).join(', ') + '</strong>' + (noted.length ? ' (' + noted.map(esc).join(' · ') + ')' : '') + '.<br>Indicative range: <strong>' + e.text + '</strong>.<br><span class="text-xs">Indicative only, from unconfirmed website prices [[CONFIRM]]. The team confirms the final price.</span>' + (ask.length ? '<br>To tighten it up, tell me ' + ask.join(', ') + '.' : '') + '<br><button type="button" class="chat-cta" data-chat-act="call">Call a team member now</button> <a class="chat-link" href="' + (d.documentElement.getAttribute('data-root') || '') + 'contact.html" data-written-quote>Get a written quote</a>',
          ['Read your message', 'Matched ' + e.lines.length + ' service' + (e.lines.length > 1 ? 's' : ''), 'Checked the price list', 'Built an estimate'],
          ['Add carpet cleaning', 'Call a team member', 'What do you clean with?']);
      }
      if (/^add carpet/.test(low)) { pending = 'more'; return handle('carpet 3 rooms'); }
      for (var i = 0; i < FAQ.length; i++) if (FAQ[i].k.test(low)) return botSay(FAQ[i].a());
      if (pending === 'describe' || pending === 'more') return botSay('I couldn’t match a service from that. Try naming it, like “office”, “end of lease”, “carpets” or “builders clean”. Or the team can help on the phone.', null, ['See all services', 'Call a team member']);
      if (/see all services/.test(low)) { location.href = (d.documentElement.getAttribute('data-root') || '') + 'services.html'; return; }
      botSay('I’m a simple automated helper, so I didn’t quite get that. I can estimate prices, answer questions about areas, products, payment and cancellations, or connect you with the team.');
    };
    cform.addEventListener('submit', function (e) { e.preventDefault(); handle(cin.value); });

    var openChat = function () {
      panel.hidden = false; panel.classList.add('is-open'); launcher.setAttribute('aria-expanded', 'true');
      if (!started) { started = true; add('bot', 'G’day, I’m the Namaste helper 👋 Tell me about your cleaning job, by typing or tapping the mic, and I’ll give you an <strong>indicative price range</strong> and get you to the team fast.<br><span class="text-xs">Automated prototype, not a live person.</span>'); setQuick(['Get a price estimate', 'Do you service Sydney?', 'Are your cleaners police-checked?', 'Call a team member']); }
      setTimeout(function () { cin.focus(); }, 60);
    };
    var closeChat = function () { panel.classList.remove('is-open'); panel.hidden = true; launcher.setAttribute('aria-expanded', 'false'); launcher.focus(); if (canSpeak) w.speechSynthesis.cancel(); };
    launcher.addEventListener('click', function () { panel.hidden ? openChat() : closeChat(); });
    $('#chat-close', panel).addEventListener('click', closeChat);
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden && !(dlg && dlg.open)) closeChat(); });
    $$('[data-open-chat]').forEach(function (b) { b.addEventListener('click', function (e) { e.preventDefault(); openChat(); }); });
  }

  /* ===================== Audience switch (For business / For home) ===================== */
  var sw = $$('[data-audience-btn]');
  function setAudience(a) {
    d.documentElement.setAttribute('data-audience', a);
    sw.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-audience-btn') === a)); });
    try { localStorage.setItem('namaste-audience', a); } catch (e) {}
  }
  if (sw.length) {
    var a0 = 'business'; try { a0 = localStorage.getItem('namaste-audience') || 'business'; } catch (e) {}
    setAudience(a0);
    sw.forEach(function (b) { b.addEventListener('click', function () { setAudience(b.getAttribute('data-audience-btn')); }); });
  }

  /* ===================== Menu dialog ===================== */
  var menu = $('#menu-dialog');
  $$('[data-open-menu]').forEach(function (b) { b.addEventListener('click', function () { if (menu && menu.showModal) menu.showModal(); }); });
  if (menu) { $$('[data-close]', menu).forEach(function (b) { b.addEventListener('click', function () { menu.close(); }); }); menu.addEventListener('click', function (e) { if (e.target === menu) menu.close(); }); }

  /* Hide bottom nav while the on-screen keyboard is open */
  if (w.visualViewport) {
    var bn = $('#bottom-nav');
    w.visualViewport.addEventListener('resize', function () { if (bn) bn.classList.toggle('kb-open', w.visualViewport.height < w.innerHeight * 0.72); });
  }

  /* ===================== Reveal on scroll ===================== */
  if ('IntersectionObserver' in w && !w.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    $$('.reveal').forEach(function (el) { el.classList.add('will-reveal'); io.observe(el); });
  }
  $$('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });

  /* ===================== A+ text size (NDIS page) ===================== */
  var aplus = $('#aplus');
  if (aplus) {
    var big = false; try { big = localStorage.getItem('namaste-aplus') === '1'; } catch (e) {}
    var setBig = function (v) { big = v; d.documentElement.classList.toggle('text-large', v); aplus.setAttribute('aria-pressed', String(v)); try { localStorage.setItem('namaste-aplus', v ? '1' : '0'); } catch (e) {} };
    setBig(big); aplus.addEventListener('click', function () { setBig(!big); });
  }

  /* ===================== Quote form (3 steps, offline queue, MOCK submit) ===================== */
  var qf = $('#quote-form');
  if (qf) {
    var steps = $$('[data-step]', qf), cur = 0, bar = $('#q-progress'), lbl = $('#q-step-label'), errBox = $('#q-errors');
    qf.classList.add('is-stepped');
    var params = new URLSearchParams(location.search);
    var type = params.get('type'), svc = params.get('service');
    var preset = svc || (type === 'walkthrough' ? 'office' : null);
    if (STATE.job.items.length && !preset) preset = STATE.job.items[0].id;
    if (preset) { var r = $('input[name=service][value="' + preset + '"]', qf); if (r) r.checked = true; }
    if (STATE.job.raw) { var notes = $('#q-notes'); if (notes && !notes.value) notes.value = 'From the estimator: ' + STATE.job.raw + (STATE.est.text ? ' (indicative ' + STATE.est.text + ')' : ''); }
    if (STATE.job.place || STATE.job.region) { var sub = $('#q-suburb'); if (sub && !sub.value) sub.value = STATE.job.place || STATE.job.region; }
    if (type === 'walkthrough') { var n = $('#q-notes'); if (n && !n.value) n.value = 'I’d like to book a site walk-through.'; }
    var showStep = function (i) {
      cur = i;
      steps.forEach(function (s, k) { s.hidden = k !== i; });
      bar.style.width = ((i + 1) / steps.length * 100) + '%';
      lbl.textContent = 'Step ' + (i + 1) + ' of ' + steps.length;
      $('#q-back').hidden = i === 0; $('#q-next').hidden = i === steps.length - 1; $('#q-submit').hidden = i !== steps.length - 1;
      var h = $('h2', steps[i]); if (h) { h.setAttribute('tabindex', '-1'); h.focus(); }
    };
    var validate = function (i) {
      var bad = [];
      $$('[required]', steps[i]).forEach(function (f) {
        var ok = f.type === 'radio' ? !!$('input[name="' + f.name + '"]:checked', qf) : f.type === 'checkbox' ? f.checked : f.checkValidity();
        var err = d.getElementById(f.getAttribute('aria-describedby') && f.getAttribute('aria-describedby').split(' ')[0]);
        f.setAttribute('aria-invalid', String(!ok));
        if (err && err.classList.contains('field-err')) err.hidden = ok;
        if (!ok && bad.indexOf(f.name) < 0) bad.push(f.name);
      });
      if (bad.length) { errBox.hidden = false; errBox.innerHTML = '<strong>Please check ' + bad.length + ' field' + (bad.length > 1 ? 's' : '') + '.</strong>'; errBox.focus(); }
      else errBox.hidden = true;
      return !bad.length;
    };
    $('#q-next').addEventListener('click', function () { if (validate(cur)) showStep(cur + 1); });
    $('#q-back').addEventListener('click', function () { showStep(cur - 1); });
    qf.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!validate(cur)) return;
      if ($('input[name=_gotcha]', qf).value) return;
      var data = {}; new FormData(qf).forEach(function (v, k) { data[k] = data[k] ? data[k] + ', ' + v : v; });
      data.sent_at = new Date().toISOString();
      if (!navigator.onLine) {
        queue(data); done(data, true); return;
      }
      submit(data).then(function () { done(data, false); });
    });
    var queue = function (data) { var q = []; try { q = JSON.parse(localStorage.getItem('namaste-quote-queue') || '[]'); } catch (e) {} q.push(data); localStorage.setItem('namaste-quote-queue', JSON.stringify(q)); };
    var submit = function (data) {
      if (CONFIG.formEndpoint) return fetch(CONFIG.formEndpoint, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(data) });
      // MOCK: no endpoint yet. Saved locally so the flow can be tested.
      var s = []; try { s = JSON.parse(localStorage.getItem('namaste-test-submissions') || '[]'); } catch (e) {}
      s.unshift(data); try { localStorage.setItem('namaste-test-submissions', JSON.stringify(s.slice(0, 20))); } catch (e) {}
      return new Promise(function (r) { setTimeout(r, 600); });
    };
    var done = function (data, offline) {
      qf.hidden = true;
      var ok = $('#q-success'); ok.hidden = false;
      $('[data-fname]', ok).textContent = data.first_name || 'there';
      $('[data-offline]', ok).hidden = !offline;
      var mail = $('[data-mailto]', ok);
      if (mail) mail.href = 'mailto:' + CONFIG.email + '?subject=' + encodeURIComponent('Quote request: ' + (data.service || '')) + '&body=' + encodeURIComponent(Object.keys(data).filter(function (k) { return k.charAt(0) !== '_'; }).map(function (k) { return k + ': ' + data[k]; }).join('\n'));
      ok.querySelector('h2').focus();
    };
    w.addEventListener('online', function () {
      var q = []; try { q = JSON.parse(localStorage.getItem('namaste-quote-queue') || '[]'); } catch (e) {}
      if (!q.length) return;
      Promise.all(q.map(submit)).then(function () { localStorage.removeItem('namaste-quote-queue'); });
    });
    showStep(0);
  }

  /* ===================== PWA: service worker + install card ===================== */
  if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost')) {
    w.addEventListener('load', function () { navigator.serviceWorker.register((d.documentElement.getAttribute('data-root') || '') + 'sw.js').catch(function () {}); });
  }
  var deferred = null, card = $('#install-card');
  var visits = 0; try { visits = +(localStorage.getItem('namaste-visits') || 0) + 1; localStorage.setItem('namaste-visits', visits); } catch (e) {}
  var dismissed = false; try { dismissed = localStorage.getItem('namaste-install-dismissed') === '1'; } catch (e) {}
  w.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); deferred = e; if (visits > 1 && !dismissed && card) card.hidden = false; });
  if (card) {
    $('[data-install]', card).addEventListener('click', function () { if (deferred) { deferred.prompt(); deferred = null; } card.hidden = true; });
    $('[data-dismiss]', card).addEventListener('click', function () { card.hidden = true; try { localStorage.setItem('namaste-install-dismissed', '1'); } catch (e) {} });
    var ios = /iphone|ipad|ipod/i.test(navigator.userAgent) && !w.navigator.standalone;
    if (ios && visits > 1 && !dismissed) { $('[data-install-text]', card).textContent = 'Tap Share, then “Add to Home Screen” to keep Namaste handy.'; $('[data-install]', card).hidden = true; card.hidden = false; }
  }
})();
