#!/usr/bin/env python3
"""Builds the static prototype into ../site from shared parts + prices.json.
Run once after editing. Output is plain HTML: no build step needed to host it."""
import json, os, html, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, '..') if os.path.exists(os.path.join(HERE, '..', 'index.html')) else os.path.join(HERE, '..', 'site')
P = json.load(open(os.path.join(HERE, 'data', 'prices.json')))
SV = {s['id']: s for s in P['services']}
PHONE, TEL = '045 251 7812', '+61452517812'
EMAIL = 'info@namasteaussiecleaners.com.au'
SMS_BODY = 'sms:+61452517812?&body=Hi%20Namaste%2C%20I%27d%20like%20a%20quote%20for%20'


def ph(t):
    return f'<span class="ph">[[{html.escape(t)}]]</span>'


def aud(n):
    return f'${n:,.0f}'


def from_price(sid):
    s = SV[sid]
    f = sorted(s['site_figures'])
    unit = '' if s['unit'] == 'visit' else f'/{s["unit"]}'
    return f'From {aud(f[0])}{unit}'


def price_chip(sid):
    s = SV[sid]
    f = sorted(s['site_figures'])
    title = 'Current site shows ' + ' / '.join(aud(x) for x in f) + '. Unconfirmed.' if len(f) > 1 else 'Unconfirmed price from current site.'
    return f'<span class="price-chip" title="{title}">{from_price(sid)}<span class="ml-1 text-[.7em] font-medium text-amber-900">*</span></span>'


# ---------- icons (inline SVG sprite, Lucide-style strokes) ----------
ICONS = {
    'phone': '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
    'msg': '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    'leaf': '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.5 19 2c1 2 2 4.2 2 8 0 5.5-4.8 10-10 10Z"/><path d="M2 21c0-3 1.9-5.4 5.2-6.1 2.5-.5 5-2 6.8-3.9"/>',
    'shield': '<path d="M20 13c0 5-3.5 7.5-7.7 9a1 1 0 0 1-.7 0C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.2-2.7a1.2 1.2 0 0 1 1.6 0C14.5 3.8 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    'drop': '<path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5C6 11.1 5 13 5 15a7 7 0 0 0 7 7z"/>',
    'building': '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M16 6h.01M12 6h.01M12 10h.01M12 14h.01M16 10h.01M16 14h.01M8 10h.01M8 14h.01"/>',
    'hardhat': '<path d="M2 18a1 1 0 0 0 1 1h18a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1H3a1 1 0 0 0-1 1z"/><path d="M10 10V5a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1v5M4 15v-3a6 6 0 0 1 6-6M14 6a6 6 0 0 1 6 6v3"/>',
    'home': '<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>',
    'heart': '<path d="M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7Z"/>',
    'baby': '<path d="M9 12h.01M15 12h.01M10 16c.5.3 1.2.5 2 .5s1.5-.2 2-.5"/><path d="M19 6.3a9 9 0 0 1 1.8 3.9 2 2 0 0 1 0 3.6 9 9 0 0 1-17.6 0 2 2 0 0 1 0-3.6A9 9 0 0 1 12 3c2 0 3.5 1.1 3.5 2.5s-.9 2.5-2 2.5c-.8 0-1.5-.4-1.5-1"/>',
    'store': '<path d="m2 7 4.4-4.4A2 2 0 0 1 7.8 2h8.4a2 2 0 0 1 1.4.6L22 7M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8M15 22v-4a2 2 0 0 0-2-2h-2a2 2 0 0 0-2 2v4M2 7h20v3a2 2 0 0 1-2 2 2.7 2.7 0 0 1-2-1 2.7 2.7 0 0 1-2 1 2.7 2.7 0 0 1-2-1 2.7 2.7 0 0 1-2 1 2.7 2.7 0 0 1-2-1 2.7 2.7 0 0 1-2 1 2 2 0 0 1-2-2z"/>',
    'key': '<circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6M15.5 7.5l3 3L22 7l-3-3"/>',
    'mic': '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M19 10v1a7 7 0 0 1-14 0v-1M12 18v4"/>',
    'volume': '<path d="M11 5 6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14"/>',
    'chat': '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/><path d="M8 12h.01M12 12h.01M16 12h.01"/>',
    'menu': '<path d="M4 6h16M4 12h16M4 18h16"/>',
    'x': '<path d="M18 6 6 18M6 6l12 12"/>',
    'check': '<path d="M20 6 9 17l-5-5"/>',
    'arrow': '<path d="M5 12h14M12 5l7 7-7 7"/>',
    'pin': '<path d="M20 10c0 5-5.5 10.2-7.4 11.8a1 1 0 0 1-1.2 0C9.5 20.2 4 15 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/>',
    'clock': '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    'calc': '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M8 6h8M16 14v4M16 10h.01M12 10h.01M8 10h.01M12 14h.01M8 14h.01M12 18h.01M8 18h.01"/>',
    'spark': '<path d="M12 3l1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2z"/>',
    'thermo': '<path d="M14 4v10.5a4 4 0 1 1-4 0V4a2 2 0 0 1 4 0Z"/>',
    'list': '<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/>',
    'star': '<path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/>',
    'invoice': '<path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/><path d="M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8M12 17.5v-11"/>',
    'send': '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
}


def icon(name, cls='icon'):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'


SPRITE = '<svg width="0" height="0" style="position:absolute" aria-hidden="true">' + ''.join(
    f'<symbol id="i-{k}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{v}</symbol>'
    for k, v in ICONS.items()) + '</svg>'

LOGO = ('<a href="index.html" class="flex items-center gap-2 font-display text-lg font-semibold text-ink" aria-label="Namaste Aussie Cleaners home">'
        '<span class="grid size-10 place-items-center rounded-full bg-action text-white">' + icon('leaf', 'size-5') + '</span>'
        '<span class="leading-tight">Namaste Aussie<br class="sm:hidden"> Cleaners</span></a>')

NAV = [('business.html', 'For business'), ('end-of-lease-cleaning.html', 'For home'), ('services.html', 'Services'),
       ('prices.html', 'Prices'), ('areas.html', 'Areas'), ('contact.html', 'Contact')]


def header(cur):
    links = ''.join(
        f'<a href="{h}" class="whitespace-nowrap rounded-full px-3 py-2 text-[.95rem] font-medium hover:bg-mist hover:text-ink' + (' text-action' if h == cur else ' text-slate') + f'"' + (' aria-current="page"' if h == cur else '') + f'>{t}</a>'
        for h, t in NAV)
    return f'''<a href="#main" class="sr-only focus:not-sr-only focus:fixed focus:left-3 focus:top-3 focus:z-[80] focus:rounded-lg focus:bg-white focus:px-4 focus:py-2">Skip to content</a>
<div class="bg-ink text-center text-xs font-medium text-white/90 px-4 py-2">Prototype preview for owner review · prices are unconfirmed · team texts are a test example</div>
<header class="sticky top-0 z-40 border-b border-line/70 bg-white/90 backdrop-blur">
  <div class="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3">
    {LOGO}
    <nav aria-label="Main" class="hidden xl:flex items-center gap-0.5">{links}</nav>
    <div class="flex items-center gap-2">
      <a href="tel:{TEL}" data-call class="hidden md:inline-flex whitespace-nowrap items-center gap-2 rounded-full px-3 py-2 font-semibold text-ink hover:bg-mist">{icon('phone')}{PHONE}</a>
      <a href="contact.html" class="btn-primary hidden sm:inline-flex !min-h-11">Get a free quote</a>
      <button type="button" data-open-menu class="grid size-11 place-items-center rounded-full hover:bg-mist xl:hidden" aria-label="Open menu" >{icon('menu')}</button>
    </div>
  </div>
</header>'''


def bottom_nav(cur):
    def item(h, ic, t):
        return f'<a href="{h}" class="bn-item"' + (' aria-current="page"' if h == cur else '') + f'>{icon(ic, "size-6")}<span>{t}</span></a>'
    return f'''<nav id="bottom-nav" aria-label="Quick actions" class="fixed inset-x-0 bottom-0 z-40 border-t border-line bg-white/95 backdrop-blur transition-transform lg:hidden">
  <div class="mx-auto flex max-w-md items-end px-2">
    {item('index.html', 'home', 'Home')}{item('services.html', 'list', 'Services')}
    <a href="contact.html" class="bn-item -mt-6"><span class="grid size-14 place-items-center rounded-full bg-action text-white shadow-lift ring-4 ring-white">{icon('calc', 'size-6')}</span><span class="text-action">Quote</span></a>
    <a href="tel:{TEL}" data-call class="bn-item">{icon('phone', 'size-6')}<span>Call</span></a>
    <button type="button" data-open-menu class="bn-item">{icon('menu', 'size-6')}<span>Menu</span></button>
  </div>
</nav>'''


MENU = f'''<dialog id="menu-dialog" aria-label="Menu" class="m-0 ml-auto h-dvh max-h-none w-[min(22rem,100%)] bg-white p-0 text-ink">
  <div class="flex items-center justify-between border-b border-line p-4">{LOGO}<button type="button" data-close class="grid size-11 place-items-center rounded-full hover:bg-mist" aria-label="Close menu">{icon('x')}</button></div>
  <nav aria-label="Menu" class="grid gap-1 p-4 text-lg">
    <a class="rounded-xl px-3 py-3 font-semibold hover:bg-mist" href="index.html">Home</a>
    <a class="rounded-xl px-3 py-3 font-semibold hover:bg-mist" href="business.html">For business</a>
    <a class="rounded-xl px-3 py-3 pl-6 hover:bg-mist" href="office-cleaning-sydney.html">Office cleaning</a>
    <a class="rounded-xl px-3 py-3 pl-6 hover:bg-mist" href="construction-cleaning-sydney.html">Construction cleaning</a>
    <a class="rounded-xl px-3 py-3 font-semibold hover:bg-mist" href="end-of-lease-cleaning.html">End of lease</a>
    <a class="rounded-xl px-3 py-3 font-semibold hover:bg-mist" href="ndis-aged-care.html">NDIS &amp; aged care</a>
    <a class="rounded-xl px-3 py-3 font-semibold hover:bg-mist" href="services.html">All services</a>
    <a class="rounded-xl px-3 py-3 font-semibold hover:bg-mist" href="prices.html">Prices</a>
    <a class="rounded-xl px-3 py-3 font-semibold hover:bg-mist" href="areas.html">Areas</a>
    <a class="rounded-xl px-3 py-3 font-semibold hover:bg-mist" href="about.html">About</a>
    <a class="rounded-xl px-3 py-3 font-semibold hover:bg-mist" href="contact.html">Contact &amp; quote</a>
    <a class="mt-4 btn-primary" href="contact.html">Get a free quote</a>
    <a class="btn-ghost" href="{SMS_BODY}">{icon('msg')} Text {PHONE}</a>
  </nav>
</dialog>'''

CALL = f'''<dialog id="call-dialog" aria-labelledby="call-title" class="m-auto w-[min(30rem,calc(100%-1.5rem))] rounded-3xl bg-white p-0 text-ink shadow-lift">
  <form id="call-form" data-stage="form" class="p-5 sm:p-6">
    <div class="flex items-start justify-between gap-3">
      <div><p class="text-xs font-semibold uppercase tracking-wider text-eucalypt">Talk to a real person</p><h2 id="call-title" class="mt-1 text-2xl">Call a team member now</h2></div>
      <button type="button" data-close class="grid size-11 shrink-0 place-items-center rounded-full hover:bg-mist" aria-label="Close">{icon('x')}</button>
    </div>
    <p class="mt-2 text-sm">We’ll text what you’ve told us to the team’s mobile, so whoever answers already knows the job.</p>
    <div data-call-summary class="mt-3 rounded-xl bg-mist px-4 py-3"></div>
    <div class="mt-3 grid gap-3 sm:grid-cols-2">
      <label class="text-sm font-medium">First name <span class="font-normal text-slate">(optional)</span><input id="call-name" class="field mt-1" autocomplete="given-name"></label>
      <label class="text-sm font-medium">Your mobile <span class="font-normal text-slate">(optional)</span><input id="call-phone" class="field mt-1" type="tel" inputmode="tel" autocomplete="tel"></label>
    </div>
    <label class="mt-3 flex items-start gap-3 text-sm"><input id="call-send" type="checkbox" class="mt-1 size-5 accent-action" checked> <span>Text my details to the team before I call</span></label>
    <details class="mt-3 rounded-xl border border-line">
      <summary class="cursor-pointer px-4 py-2.5 text-sm font-semibold">Preview the text <span class="font-normal text-slate">to {PHONE}</span></summary>
      <div class="bg-mist p-3"><p class="mb-2 text-[.7rem] font-semibold uppercase tracking-wider text-amber-900">Test mode · not really sent</p><pre data-sms-preview class="sms-bubble"></pre></div>
    </details>
    <button type="submit" class="btn-primary mt-4 w-full">{icon('phone')}<span>Send my details &amp; call</span></button>
    <div class="mt-3 flex flex-wrap justify-center gap-x-4 gap-y-1 text-sm">
      <a href="tel:{TEL}" class="font-semibold text-action underline">Just call, send nothing</a>
      <a data-sms-self href="sms:{TEL}" class="font-semibold text-action underline">Text it from my phone instead</a>
    </div>
    <p class="mt-3 rounded-lg bg-amber-50 px-3 py-2 text-xs text-amber-950"><strong>Test example.</strong> This prototype doesn’t send real SMS. The message is saved to the <a href="test-outbox.html" class="underline">Test outbox</a> on this device. The call itself uses your phone’s dialler.</p>
  </form>
  <div data-stage="sent" class="p-6 text-center" hidden>
    <svg data-sent-tick viewBox="0 0 52 52" class="mx-auto size-16 text-action" aria-hidden="true"><circle cx="26" cy="26" r="24" fill="#EEF6F5"/><path class="tick" d="M15 27l7 7 15-15" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>
    <h2 class="mt-3 text-2xl">Calling the team now</h2>
    <p data-sent-note class="mt-2 text-sm" role="status"></p>
    <a href="tel:{TEL}" class="btn-primary mt-4 w-full">{icon('phone')} Call {PHONE}</a>
    <div class="mt-3 flex justify-center gap-4 text-sm"><a href="test-outbox.html" class="font-semibold text-action underline">See the Test outbox</a><button type="button" data-close class="font-semibold text-slate underline">Close</button></div>
  </div>
</dialog>'''

CHAT = f'''<button id="chat-launcher" type="button" aria-controls="chat-panel" aria-expanded="false" class="fixed right-4 z-40 flex items-center gap-2 rounded-full bg-ink py-3 pl-4 pr-5 font-semibold text-white shadow-lift bottom-[calc(5.5rem+env(safe-area-inset-bottom))] lg:bottom-6">{icon('chat', 'size-6')}<span class="hidden sm:inline">Ask &amp; estimate</span><span class="sr-only sm:hidden">Open chat assistant</span></button>
<section id="chat-panel" hidden aria-label="Chat assistant" class="fixed inset-x-2 z-50 flex max-h-[min(36rem,calc(100dvh-7rem))] flex-col overflow-hidden rounded-3xl border border-line bg-white shadow-lift bottom-[calc(5.25rem+env(safe-area-inset-bottom))] sm:inset-x-auto sm:right-4 sm:w-[24rem] lg:bottom-6">
  <div class="flex items-center gap-3 bg-ink px-4 py-3 text-white">
    <span class="grid size-9 place-items-center rounded-full bg-action">{icon('leaf', 'size-5')}</span>
    <div class="flex-1"><p class="font-semibold leading-tight">Namaste helper</p><p class="text-xs text-white/75">Automated prototype · not a live person</p></div>
    <button id="chat-speak" type="button" aria-pressed="false" class="flex items-center gap-1 rounded-full px-2 py-1.5 text-xs hover:bg-white/10">{icon('volume', 'size-4')}<span>Voice off</span></button>
    <button id="chat-close" type="button" class="grid size-10 place-items-center rounded-full hover:bg-white/10" aria-label="Close chat">{icon('x')}</button>
  </div>
  <div class="chat-body flex-1 overflow-y-auto p-4" aria-live="polite"></div>
  <div class="chat-quick flex shrink-0 gap-2 overflow-x-auto px-4 pb-3 pt-1"></div>
  <form id="chat-form" class="flex items-center gap-2 border-t border-line p-3">
    <label for="chat-input" class="sr-only">Message</label>
    <input id="chat-input" class="field !min-h-11 !rounded-full !py-2" placeholder="Type or tap the mic…" autocomplete="off">
    <button id="chat-mic" type="button" aria-pressed="false" class="grid size-11 shrink-0 place-items-center rounded-full bg-mist text-ink" aria-label="Speak your message">{icon('mic')}</button>
    <button type="submit" class="grid size-11 shrink-0 place-items-center rounded-full bg-action text-white" aria-label="Send">{icon('send')}</button>
  </form>
  <p id="chat-voice-status" class="px-4 pb-2 text-xs text-slate" aria-live="polite"></p>
</section>'''

INSTALL = f'''<div id="install-card" hidden class="fixed inset-x-3 z-40 rounded-2xl border border-line bg-white p-4 shadow-lift bottom-[calc(5.5rem+env(safe-area-inset-bottom))] sm:left-auto sm:right-4 sm:w-80 lg:bottom-24">
  <p class="font-semibold text-ink">Add Namaste to your home screen</p>
  <p data-install-text class="mt-1 text-sm">Get quotes and call the team in one tap, even on a weak signal.</p>
  <div class="mt-3 flex gap-2"><button type="button" data-install class="btn-primary !min-h-10 !px-4 text-sm">Install</button><button type="button" data-dismiss class="btn-ghost !min-h-10 !px-4 text-sm">Not now</button></div>
</div>'''


def footer():
    return f'''<footer class="bg-ink pb-28 text-white/85 lg:pb-10">
  <div class="mx-auto grid max-w-6xl gap-10 px-4 py-14 md:grid-cols-4">
    <div class="md:col-span-2">
      <p class="font-display text-2xl text-white">Namaste Aussie Cleaners</p>
      <p class="mt-2 max-w-sm">Family-owned, police-cleared eco steam cleaners for Sydney businesses and homes, plus Adelaide and Whyalla.</p>
      <p class="mt-4"><a href="tel:{TEL}" data-call class="font-semibold text-white underline-offset-4 hover:underline">{PHONE}</a> · <a href="mailto:{EMAIL}" class="underline-offset-4 hover:underline">{EMAIL}</a></p>
      <p class="mt-2 text-sm">ABN <span class="rounded bg-white/10 px-1">[[ADD: ABN and legal name]]</span> · Hours <span class="rounded bg-white/10 px-1">[[ADD: hours]]</span></p>
      <p class="mt-2 text-sm">Socials <span class="rounded bg-white/10 px-1">[[ADD: Facebook / Instagram / Google Business Profile]]</span></p>
    </div>
    <nav aria-label="Services"><p class="font-semibold text-white">Services</p><ul class="mt-3 space-y-2 text-sm">
      <li><a class="hover:underline" href="office-cleaning-sydney.html">Office cleaning Sydney</a></li>
      <li><a class="hover:underline" href="construction-cleaning-sydney.html">Construction cleaning Sydney</a></li>
      <li><a class="hover:underline" href="commercial-cleaning-sydney.html">Retail, gyms &amp; studios</a></li>
      <li><a class="hover:underline" href="end-of-lease-cleaning.html">End of lease cleaning</a></li>
      <li><a class="hover:underline" href="ndis-aged-care.html">NDIS &amp; aged care</a></li>
      <li><a class="hover:underline" href="services.html">All services</a></li></ul></nav>
    <nav aria-label="Company"><p class="font-semibold text-white">Company</p><ul class="mt-3 space-y-2 text-sm">
      <li><a class="hover:underline" href="about.html">About</a></li><li><a class="hover:underline" href="areas.html">Areas: Sydney, Adelaide, Whyalla</a></li>
      <li><a class="hover:underline" href="prices.html">Prices</a></li><li><a class="hover:underline" href="blog.html">Blog</a></li>
      <li><a class="hover:underline" href="policies.html">Policies</a></li><li><a class="hover:underline" href="privacy.html">Privacy</a></li>
      <li><a class="hover:underline" href="accessibility.html">Accessibility</a></li>
      <li><a class="hover:underline" href="test-outbox.html">Test outbox (prototype)</a></li></ul></nav>
  </div>
  <p class="mx-auto max-w-6xl border-t border-white/15 px-4 pt-6 text-xs text-white/70">© <span data-year>{datetime.date.today().year}</span> Namaste Aussie Cleaners. Prototype for owner review. * Prices are the “from” figures on the current website and aren’t confirmed yet.</p>
</footer>'''


def page(fn, title, desc, body, cur=None, extra_head=''):
    doc = f'''<!doctype html>
<html lang="en-AU" data-root="">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#1F6B4A">
<link rel="manifest" href="site.webmanifest">
<link rel="icon" href="assets/img/icon-192.png" type="image/png">
<link rel="apple-touch-icon" href="assets/img/icon-180.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:type" content="website">
<link rel="preload" href="assets/fonts/fraunces-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/styles.css">
<script src="assets/data/prices.js" defer></script>
<script src="assets/js/app.js" defer></script>
{extra_head}</head>
<body>
{SPRITE}
{header(cur or fn)}
<main id="main">
{body}
</main>
{footer()}
{bottom_nav(cur or fn)}
{CHAT}
{CALL}
{MENU}
{INSTALL}
</body>
</html>
'''
    open(os.path.join(SITE, fn), 'w').write(doc)


# ---------- reusable blocks ----------
def section(inner, cls='', id_=''):
    return f'<section{" id=" + chr(34) + id_ + chr(34) if id_ else ""} class="px-4 py-16 sm:py-20 {cls}"><div class="mx-auto max-w-6xl">{inner}</div></section>'


def eyebrow(t):
    return f'<p class="text-sm font-semibold uppercase tracking-wider text-eucalypt">{t}</p>'


def checklist(items, cols=2):
    return f'<ul class="mt-5 grid gap-3 sm:grid-cols-{cols}">' + ''.join(
        f'<li class="flex gap-3"><span class="mt-0.5 grid size-6 shrink-0 place-items-center rounded-full bg-mist text-action">{icon("check", "size-4")}</span><span>{i}</span></li>' for i in items) + '</ul>'


def cta_band(title='Get a price range in seconds', sub='Describe the job, see an indicative range, then call the team or ask for a written quote.', service=None):
    q = f'contact.html?service={service}' if service else 'contact.html'
    return section(f'''<div class="overflow-hidden rounded-3xl bg-ink p-8 text-white sm:p-12 md:flex md:items-center md:justify-between md:gap-10">
  <div><h2 class="text-3xl text-white sm:text-4xl">{title}</h2><p class="mt-3 max-w-xl text-white/85">{sub}</p></div>
  <div class="mt-6 flex flex-col gap-3 sm:flex-row md:mt-0 md:shrink-0">
    <a href="{q}" class="btn-saffron">Get a free quote</a>
    <a href="tel:{TEL}" data-call class="btn border-2 border-white/30 text-white hover:bg-white/10">{icon('phone')} Call the team</a>
  </div></div>''', 'py-10 sm:py-14')


TRUST_ITEMS = [('shield', 'Police-cleared team'), ('shield', 'Fully insured ' + ph('CONFIRM: insurer, cover')), ('leaf', '100% eco-safe products'),
               ('drop', 'Water-efficient steam'), ('heart', 'Family-owned')]


def trust_strip(dark=False):
    c = 'text-white/90' if dark else 'text-ink'
    return f'<ul class="flex flex-wrap gap-x-5 gap-y-2 text-sm font-medium {c}">' + ''.join(
        f'<li class="flex items-center gap-1.5"><span class="text-eucalypt">{icon(i, "size-4")}</span>{t}</li>' for i, t in TRUST_ITEMS) + '</ul>'


def service_card(sid, title, who, bullets, href, ic, highlight=False):
    ring = ' ring-2 ring-saffron' if highlight else ''
    tag = '<span class="absolute -top-3 left-6 rounded-full bg-saffron px-3 py-0.5 text-xs font-bold text-ink">Most booked ' + ph('CONFIRM') + '</span>' if highlight else ''
    return f'''<article class="card card-lift relative flex flex-col{ring}">{tag}
  <div class="flex items-center justify-between gap-3"><span class="grid size-12 place-items-center rounded-2xl bg-mist text-action">{icon(ic, 'size-6')}</span>{price_chip(sid)}</div>
  <h3 class="mt-4 text-xl">{title}</h3><p class="mt-1 text-sm">{who}</p>
  <ul class="mt-3 space-y-1.5 text-sm">{''.join(f'<li class="flex gap-2"><span class="text-action">{icon("check", "size-4 mt-1")}</span>{b}</li>' for b in bullets)}</ul>
  <div class="mt-auto flex items-center gap-3 pt-5"><a href="{href}" class="font-semibold text-action underline-offset-4 hover:underline">Details</a><a href="contact.html?service={sid}" class="ml-auto inline-flex items-center gap-1 whitespace-nowrap text-sm font-semibold text-ink hover:text-action">Exact quote {icon('arrow', 'size-4')}</a></div>
</article>'''


REVIEWS = [
    ('The professional carpet steam clean at $39 per room was incredible value. My home feels so much fresher and entirely safe for my kids to crawl around on.', 'S. Marshall', 'Whyalla Norrie'),
    ('Remarkable service for our NDIS needs. They are respectful, eco-friendly, and the pricing is very transparent. I trust them completely with our home care.', 'D. Knight', 'Whyalla Playford'),
    ('We booked the Move-Out clean for $249 and our property manager was stunned by the results. The steam cleaned windows and floors looked absolutely perfect.', 'J. Lawson', 'Whyalla Stuart'),
]


def review_card(r):
    stars = '<span class="flex text-saffron" aria-label="5 out of 5 stars">' + icon('star', 'size-4 fill-current') * 5 + '</span>'
    return f'<figure class="card h-full">{stars}<blockquote class="mt-3 text-ink">“{r[0]}”</blockquote><figcaption class="mt-4 text-sm font-semibold">{r[1]} <span class="font-normal text-slate">· {r[2]}</span></figcaption></figure>'


def faq(items):
    return '<div class="mt-6 divide-y divide-line rounded-2xl border border-line bg-white">' + ''.join(
        f'<details class="group px-5"><summary class="flex min-h-14 cursor-pointer list-none items-center justify-between gap-4 py-4 font-semibold text-ink">{q}<span class="text-action transition group-open:rotate-45">{icon("x", "size-5 rotate-45")}</span></summary><div class="pb-5 -mt-1">{a}</div></details>'
        for q, a in items) + '</div>'


def page_hero(eb, h1, sub, ctas=True, service=None, aside=''):
    q = f'contact.html?service={service}' if service else 'contact.html'
    btns = f'''<div class="mt-7 flex flex-col gap-3 sm:flex-row"><a href="{q}" class="btn-primary">Get a free quote</a><a href="tel:{TEL}" data-call class="btn-ghost">{icon('phone')} Call or text {PHONE}</a></div>''' if ctas else ''
    return f'''<section class="relative overflow-hidden bg-mist px-4 pb-14 pt-12 sm:pt-16"><div class="mx-auto grid max-w-6xl gap-10 lg:grid-cols-[1.2fr_1fr] lg:items-center">
  <div>{eyebrow(eb)}<h1 class="mt-3 text-4xl sm:text-5xl lg:text-6xl">{h1}</h1><p class="mt-4 max-w-xl text-lg">{sub}</p>{btns}<div class="mt-6">{trust_strip()}</div></div>
  <div>{aside}</div></div></section>'''


def photo_slot(label, ic='spark'):
    return f'''<div class="relative grid aspect-[4/3] place-items-center overflow-hidden rounded-3xl bg-gradient-to-br from-white via-mist to-sky/30 ring-1 ring-line">
  <span class="text-action/30">{icon(ic, 'size-32')}</span>
  <span class="absolute bottom-3 left-3 right-3 rounded-xl bg-white/90 px-3 py-2 text-xs text-ink">{ph('ADD: real photo')} {label}</span></div>'''


BIZ_TRUST = f'''<div class="card bg-white"><h3 class="text-xl">Trust block for business buyers</h3>
<ul class="mt-4 grid gap-3 text-sm sm:grid-cols-2">
<li class="flex gap-2">{icon('invoice', 'size-5 text-action')}<span>ABN {ph('ADD: ABN')}, tax invoices</span></li>
<li class="flex gap-2">{icon('invoice', 'size-5 text-action')}<span><strong>7 or 14-day</strong> invoice terms for business clients</span></li>
<li class="flex gap-2">{icon('shield', 'size-5 text-action')}<span>Police-cleared staff; WWC-cleared for childcare work</span></li>
<li class="flex gap-2">{icon('shield', 'size-5 text-action')}<span>Public liability {ph('CONFIRM: insurer and cover amount')}</span></li>
<li class="flex gap-2">{icon('leaf', 'size-5 text-action')}<span>Eco-safe steam and plant-based products: an easy win for tenant ESG reporting</span></li>
<li class="flex gap-2">{icon('key', 'size-5 text-action')}<span>Secure access protocols for keys, codes and alarms</span></li>
</ul></div>'''

# ======================= PAGES =======================

def build_index():
    words = "Sydney’s|<span class=\"swipe\">spotless.</span>|Minus|the|chemicals.".split('|')
    h1 = ' '.join(f'<span class="hero-word" style="--i:{i}">{w}</span>' for i, w in enumerate(words))
    wisp = '<svg class="wisp" viewBox="0 0 60 200" aria-hidden="true"><path d="M30 200c-18-30 18-50 0-80s18-50 0-80 10-30 0-40" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round"/></svg>'
    examples = [('Office', 'Weekly after-hours clean for a 12-desk office in Parramatta'),
                ('Builders', 'Builders final clean for a townhouse handover next Friday in Sydney'),
                ('End of lease', 'End of lease clean, 3 bedroom unit in Sydney, plus carpet steam 3 rooms')]
    ex = ''.join(f'<button type="button" class="chip hover:bg-line" data-example="{html.escape(t)}">{l}</button>' for l, t in examples)
    estimator = f'''<div id="estimator" class="hero-fade relative rounded-3xl bg-white p-5 shadow-lift ring-1 ring-line sm:p-7">
  <span class="absolute -top-3 right-5 rounded-full bg-saffron px-3 py-1 text-xs font-bold text-ink">Free · no sign-up</span>
  <h2 class="text-2xl sm:text-3xl">Describe the job.<br>Get a price range in seconds.</h2>
  <form id="est-form" class="mt-4">
    <label for="job-text" class="text-sm font-semibold text-ink">What needs cleaning, how big, where and when?</label>
    <div class="relative mt-2">
      <textarea id="job-text" rows="3" class="field resize-none pr-14" placeholder="e.g. Weekly after-hours clean for a 12-desk office in Parramatta"></textarea>
      <button id="est-mic" type="button" aria-pressed="false" class="absolute bottom-2 right-2 grid size-11 place-items-center rounded-full bg-mist text-ink hover:bg-line" aria-label="Describe it by voice">{icon('mic')}</button>
    </div>
    <p id="est-voice-status" class="mt-1 min-h-4 text-xs text-slate" aria-live="polite"></p>
    <div class="mt-1 flex flex-wrap items-center gap-2"><span class="text-xs text-slate">Try:</span>{ex}</div>
    <button type="submit" class="btn-primary mt-4 w-full">{icon('calc')} Get my price range <span data-think class="items-center gap-1 text-sm font-normal">· checking prices…</span></button>
  </form>
  <noscript><p class="mt-3 text-sm">The estimator needs JavaScript. See our <a class="underline" href="prices.html">price list</a> or call {PHONE}.</p></noscript>
  <div id="est-result" class="mt-5 border-t border-line pt-5" hidden>
    <div data-body></div>
    <label class="mt-3 block"><span class="sr-only">Add another service</span><select id="est-add" class="field !min-h-11 text-sm"></select></label>
  </div>
  <div id="est-actions" class="mt-4 grid gap-2" hidden>
    <button type="button" data-call class="btn-primary w-full">{icon('phone')} Call a team member now</button>
    <a href="contact.html" data-written-quote class="btn-ghost w-full">Get a written quote instead</a>
    <p class="text-center text-xs text-slate">Calling sends your details to the team’s mobile first (test example in this prototype).</p>
  </div>
  <p id="est-live" class="sr-only" aria-live="polite"></p>
</div>'''
    hero = f'''<section class="relative overflow-hidden bg-gradient-to-br from-mist via-white to-mist px-4 pb-16 pt-10 sm:pt-14">
  <div class="hero-scene" aria-hidden="true">
    <svg class="absolute inset-0 h-full w-full text-ink/[.06]" preserveAspectRatio="xMidYMax slice" viewBox="0 0 1200 600"><g fill="currentColor"><rect x="40" y="260" width="120" height="340"/><rect x="180" y="180" width="90" height="420"/><rect x="290" y="300" width="140" height="300"/><rect x="450" y="120" width="80" height="480"/><rect x="550" y="230" width="130" height="370"/><rect x="700" y="160" width="100" height="440"/><rect x="820" y="280" width="150" height="320"/><rect x="990" y="200" width="90" height="400"/><rect x="1100" y="320" width="100" height="280"/></g></svg>
    <div class="absolute -right-24 -top-24 size-[28rem] rounded-full bg-sky/20 blur-3xl"></div>
    <div class="absolute bottom-0 left-[8%] flex h-full gap-[12vw]">{wisp * 4}</div>
    <div class="fog"></div>
  </div>
  <div class="relative mx-auto grid max-w-6xl gap-10 lg:grid-cols-[1.1fr_1fr] lg:items-center">
    <div>
      <p class="hero-fade inline-flex items-center gap-2 rounded-full bg-white/80 px-3 py-1 text-sm font-semibold text-eucalypt ring-1 ring-line">{icon('leaf', 'size-4')} Eco steam cleaning for Sydney SMBs</p>
      <h1 class="mt-4 text-[2.6rem] sm:text-6xl lg:text-[4.5rem]">{h1}</h1>
      <p class="hero-fade mt-5 max-w-xl text-lg">Family-owned, police-cleared eco steam cleaners for Sydney offices, building sites and homes. Clear prices, no lock-in fuss.</p>
      <div class="hero-fade mt-6 inline-flex rounded-full bg-white p-1 shadow-soft ring-1 ring-line" role="group" aria-label="Show services for">
        <button type="button" data-audience-btn="business" aria-pressed="true" class="min-h-11 rounded-full px-5 font-semibold aria-pressed:bg-ink aria-pressed:text-white">{icon('building', 'size-4 inline -mt-0.5')} For business</button>
        <button type="button" data-audience-btn="home" aria-pressed="false" class="min-h-11 rounded-full px-5 font-semibold aria-pressed:bg-ink aria-pressed:text-white">{icon('home', 'size-4 inline -mt-0.5')} For home</button>
      </div>
      <div class="hero-fade mt-6 flex flex-col gap-3 sm:flex-row lg:hidden"><a href="#estimator" class="btn-primary">Get a price range</a><a href="tel:{TEL}" data-call class="btn-ghost">{icon('phone')} Call {PHONE}</a></div>
      <div class="hero-fade mt-6">{trust_strip()}</div>
    </div>
    {estimator}
  </div>
</section>'''

    truths = section(f'''<ul class="grid gap-4 text-center sm:grid-cols-4">
<li class="rounded-2xl bg-white p-4 ring-1 ring-line"><p class="font-display text-3xl text-ink">$39</p><p class="text-sm">carpet steam per room <span class="ph">[[CONFIRM]]</span></p></li>
<li class="rounded-2xl bg-white p-4 ring-1 ring-line"><p class="font-display text-3xl text-ink">7 or 14</p><p class="text-sm">day invoice terms for business</p></li>
<li class="rounded-2xl bg-white p-4 ring-1 ring-line"><p class="font-display text-3xl text-ink">24 hr</p><p class="text-sm">no-obligation quote reply <span class="ph">[[CONFIRM]]</span></p></li>
<li class="rounded-2xl bg-white p-4 ring-1 ring-line"><p class="font-display text-3xl text-ink">0</p><p class="text-sm">harsh chemicals: steam &amp; plant-based</p></li></ul>''', 'bg-mist !py-8')

    who = section(f'''{eyebrow('Who are you cleaning for?')}<h2 class="mt-2 text-3xl sm:text-4xl">Pick your path. We’ll keep it simple.</h2>
<div class="mt-8 grid gap-5 md:grid-cols-3">
  <a href="business.html" class="card card-lift group block"><span class="grid size-12 place-items-center rounded-2xl bg-ink text-white">{icon('building', 'size-6')}</span><h3 class="mt-4 text-xl">Businesses &amp; facilities</h3><p class="mt-1 text-sm">Offices, building sites, retail, gyms, childcare and schools. After-hours, on invoice terms.</p><span class="mt-4 inline-flex items-center gap-1 font-semibold text-action">For business {icon('arrow', 'size-4')}</span></a>
  <a href="end-of-lease-cleaning.html" class="card card-lift group block" data-order-home="1"><span class="grid size-12 place-items-center rounded-2xl bg-action text-white">{icon('home', 'size-6')}</span><h3 class="mt-4 text-xl">Homes &amp; rentals</h3><p class="mt-1 text-sm">End of lease, deep cleans, regular cleans, carpets and sofas. Child- and pet-safe.</p><span class="mt-4 inline-flex items-center gap-1 font-semibold text-action">For home {icon('arrow', 'size-4')}</span></a>
  <a href="ndis-aged-care.html" class="card card-lift group block"><span class="grid size-12 place-items-center rounded-2xl bg-saffron text-ink">{icon('heart', 'size-6')}</span><h3 class="mt-4 text-xl">NDIS &amp; aged care</h3><p class="mt-1 text-sm">Respectful, consistent team members and transparent billing.</p><span class="mt-4 inline-flex items-center gap-1 font-semibold text-action">NDIS &amp; aged care {icon('arrow', 'size-4')}</span></a>
</div>''')

    biz_cards = ''.join([
        service_card('office', 'Office cleaning', 'Small and medium offices, co-working, professional services', ['After-hours, secure access', 'Desks and tech sanitised', 'Kitchenette deep cleans'], 'office-cleaning-sydney.html', 'building'),
        service_card('construction', 'Construction &amp; builders clean', 'Builders, renovators, developers', ['Handover-ready detailing', 'Industrial steam &amp; dust extraction', 'Paint and cement removal'], 'construction-cleaning-sydney.html', 'hardhat'),
        service_card('commercial', 'Retail, gyms &amp; studios', 'Shops, showrooms, gyms, studios', ['High-touch surface sanitising', 'Commercial floor care', 'Custom frequency'], 'commercial-cleaning-sydney.html', 'store'),
        service_card('childcare', 'Childcare &amp; schools', 'Centres and schools', ['Police and WWC cleared', 'Chemical-free hygiene', 'Toys, mats, sleep rooms'], 'childcare-school-cleaning.html', 'baby'),
    ])
    home_cards = ''.join([
        service_card('end-of-lease', 'End of lease clean', 'Tenants, landlords, sellers', ['Bond-ready detail clean', 'Steam-cleaned windows and floors', 'Approx. 4 hours'], 'end-of-lease-cleaning.html', 'key', True),
        service_card('home-regular', 'Regular home clean', 'Busy households', ['Kitchen benches and splashbacks', 'Bathroom tiles and grout', 'Child- and pet-safe'], 'services.html#home-regular', 'home'),
        service_card('deep-clean', 'One-off deep clean', 'Hit reset on the whole home', ['Top-to-bottom eco steam clean'], 'services.html#deep-clean', 'spark'),
        service_card('carpet', 'Carpet steam cleaning', 'Homes and rentals', ['Per-room steam clean'], 'services.html#carpet', 'drop'),
    ])
    popular = section(f'''<div class="flex flex-wrap items-end justify-between gap-4"><div>{eyebrow('Popular services')}<h2 class="mt-2 text-3xl sm:text-4xl"><span class="aud-only-business">What Sydney businesses book</span><span class="aud-only-home">What households book</span></h2></div><a href="services.html" class="font-semibold text-action underline-offset-4 hover:underline">See all 13 services</a></div>
<div class="flex flex-col gap-10">
  <div class="aud-only-business mt-8"><h3 class="sr-only">For business</h3><div class="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">{biz_cards}</div></div>
  <div class="aud-only-home mt-8" data-order-home="1"><h3 class="sr-only">For home</h3><div class="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">{home_cards}</div></div>
</div>
<p class="mt-6 text-sm">* “From” prices are taken from the current website, which lists different figures on different pages. They’re waiting on owner confirmation {ph('CONFIRM: one from-price per service, GST')}.</p>''', 'bg-white')

    steam = section(f'''<div class="grid gap-10 lg:grid-cols-2 lg:items-center"><div>{eyebrow('Why steam')}<h2 class="mt-2 text-3xl sm:text-4xl">Steam-clean power. Zero nasties.</h2><p class="mt-3 max-w-lg">Heat and plant-based soaps do the heavy lifting, so your team, tenants, kids and pets breathe easier.</p>
<ul class="mt-6 grid gap-4 sm:grid-cols-2">
<li class="flex gap-3"><span class="grid size-11 shrink-0 place-items-center rounded-xl bg-white text-action ring-1 ring-line">{icon('thermo')}</span><span><strong class="text-ink">Heat, not harsh chemicals</strong><br><span class="text-sm">Steam lifts grime and germs.</span></span></li>
<li class="flex gap-3"><span class="grid size-11 shrink-0 place-items-center rounded-xl bg-white text-action ring-1 ring-line">{icon('leaf')}</span><span><strong class="text-ink">Plant-based, non-toxic</strong><br><span class="text-sm">Low-waste practices.</span></span></li>
<li class="flex gap-3"><span class="grid size-11 shrink-0 place-items-center rounded-xl bg-white text-action ring-1 ring-line">{icon('drop')}</span><span><strong class="text-ink">Water-efficient</strong><br><span class="text-sm">Steam uses less water.</span></span></li>
<li class="flex gap-3"><span class="grid size-11 shrink-0 place-items-center rounded-xl bg-white text-action ring-1 ring-line">{icon('heart')}</span><span><strong class="text-ink">Kid, pet &amp; allergy friendly</strong><br><span class="text-sm">Allergen-free finish.</span></span></li>
</ul></div>{photo_slot('steam equipment in action', 'drop')}</div>''', 'bg-mist')

    how = section(f'''{eyebrow('How it works')}<h2 class="mt-2 text-3xl sm:text-4xl">Three steps to spotless</h2>
<ol class="mt-8 grid gap-6 md:grid-cols-3">
<li class="card"><span class="font-display text-4xl text-saffron">1</span><h3 class="mt-2 text-xl">Describe it, see a range</h3><p class="mt-1 text-sm">Type or say what you need. You’ll see an indicative price range straight away.</p></li>
<li class="card"><span class="font-display text-4xl text-saffron">2</span><h3 class="mt-2 text-xl">Talk to the team</h3><p class="mt-1 text-sm">Call now and they’ll already have your details, or get a no-obligation written quote.</p></li>
<li class="card"><span class="font-display text-4xl text-saffron">3</span><h3 class="mt-2 text-xl">Relax and breathe</h3><p class="mt-1 text-sm">Vetted experts arrive on time with toxin-free steam tools. You come back to a polished, allergen-free space.</p></li>
</ol>''', 'bg-white')

    reviews = section(f'''{eyebrow('Local reviews')}<h2 class="mt-2 text-3xl sm:text-4xl">Families trust us in their homes</h2>
<div class="snap-row mt-8 md:grid md:grid-cols-3 md:overflow-visible">{''.join(f'<div>{review_card(r)}</div>' for r in REVIEWS)}</div>
<p class="mt-4 text-sm">Reviews from our Whyalla customers. Sydney reviews to come. <a class="font-semibold text-action underline" href="#">Leave us a Google review</a> {ph('ADD: Google Business Profile review link')}</p>''', 'bg-mist')

    areas = section(f'''<div class="grid gap-8 lg:grid-cols-[1fr_2fr]"><div>{eyebrow('Areas')}<h2 class="mt-2 text-3xl sm:text-4xl">Sydney first. Adelaide and Whyalla too.</h2><p class="mt-3">Not sure we cover you? <a class="font-semibold text-action underline" href="{SMS_BODY}">Text us your suburb</a>.</p></div>
<div class="grid gap-4 sm:grid-cols-3">
<a href="areas.html#sydney" class="card card-lift block ring-2 ring-action"><p class="flex items-center gap-2 font-display text-xl text-ink">{icon('pin', 'size-5 text-action')} Sydney, NSW</p><p class="mt-1 text-sm">Lead market for business cleaning. Regions {ph('ADD: Sydney regions served')}</p></a>
<a href="areas.html#adelaide" class="card card-lift block"><p class="flex items-center gap-2 font-display text-xl text-ink">{icon('pin', 'size-5 text-action')} Adelaide, SA</p><p class="mt-1 text-sm">Across Adelaide suburbs {ph('ADD: suburbs')}</p></a>
<a href="areas.html#whyalla" class="card card-lift block"><p class="flex items-center gap-2 font-display text-xl text-ink">{icon('pin', 'size-5 text-action')} Whyalla, SA</p><p class="mt-1 text-sm">The heart of our family-owned business.</p></a>
</div></div>''', 'bg-white')

    faqs = section(f'''{eyebrow('FAQ')}<h2 class="mt-2 text-3xl sm:text-4xl">Quick answers</h2>{faq([
        ('Do you clean after hours?', 'Yes, office cleans can be done after hours with secure access protocols. Exact availability: ' + ph('CONFIRM: after-hours and weekend availability')),
        ('How do business clients pay?', 'Business clients can have 7 or 14-day invoice terms. We take bank transfer and all major cards.'),
        ('Are your cleaners police-checked?', 'Yes. Our team is police-cleared, and staff on childcare work hold Working With Children clearances.'),
        ('What products do you use?', 'Steam and plant-based, non-toxic products only. Safe for kids, pets and people with allergies.'),
        ('Do I need to be there?', 'No. Arrange keys or a code. If we can’t get in, a small call-out fee applies.'),
        ('What if I need to reschedule?', 'Give us 24 hours’ notice, free. Later changes cost 50%, and same-day cancellations are charged in full.'),
        ('Is the price range a quote?', 'No. It’s an indicative range from our current website prices, which are being confirmed. The team confirms your exact price after a quick chat or a site walk-through.'),
    ])}''', 'bg-mist')
    page('index.html', 'Eco Steam Cleaning Sydney for Offices, Sites & Homes | Namaste Aussie Cleaners',
         'Family-owned, police-cleared eco steam cleaners for Sydney offices, building sites and homes. Describe the job, get an indicative price range, call the team.',
         hero + truths + who + popular + steam + how + reviews + areas + faqs + cta_band())


def build_business():
    tiles = [('office-cleaning-sydney.html', 'building', 'Offices', 'office'), ('construction-cleaning-sydney.html', 'hardhat', 'Sites', 'construction'),
             ('commercial-cleaning-sydney.html', 'store', 'Retail &amp; gyms', 'commercial'), ('childcare-school-cleaning.html', 'baby', 'Childcare &amp; schools', 'childcare'),
             ('end-of-lease-cleaning.html', 'key', 'Agents &amp; rentals', 'end-of-lease')]
    t = ''.join(f'<a href="{h}" class="card card-lift flex flex-col items-start"><span class="grid size-12 place-items-center rounded-2xl bg-ink text-white">{icon(i, "size-6")}</span><span class="mt-3 font-display text-xl text-ink">{l}</span><span class="mt-2">{price_chip(s)}</span></a>' for h, i, l, s in tiles)
    body = page_hero('Commercial cleaning Sydney', 'Clean offices. Handover-ready sites. Happy tenants.',
                     'Reliable, police-cleared eco steam cleaning for Sydney small and medium businesses, on a schedule that suits you and invoice terms that suit your books.', aside=BIZ_TRUST)
    body += section(f'''{eyebrow('Sectors')}<h2 class="mt-2 text-3xl sm:text-4xl">What do you need cleaned?</h2><div class="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-5">{t}</div>
<p class="mt-5 text-sm">Strata common areas, medical and dental clinics, Airbnb turnovers and warehouses are built but hidden until the owner confirms they’re offered {ph('CONFIRM: offered?')}.</p>''')
    body += section(f'''{eyebrow('How contracts work')}<h2 class="mt-2 text-3xl sm:text-4xl">From first call to clean, in four steps</h2>
<ol class="mt-8 grid gap-5 md:grid-cols-4">
<li class="card"><span class="font-display text-3xl text-saffron">1</span><h3 class="mt-1 text-lg">Tell us the job</h3><p class="text-sm">Use the estimator or call. Get an indicative range on the spot.</p></li>
<li class="card"><span class="font-display text-3xl text-saffron">2</span><h3 class="mt-1 text-lg">Site walk-through</h3><p class="text-sm">We look at the space and agree the scope {ph('CONFIRM: free walk-throughs')}</p></li>
<li class="card"><span class="font-display text-3xl text-saffron">3</span><h3 class="mt-1 text-lg">Tailored scope &amp; price</h3><p class="text-sm">Daily, weekly, fortnightly or one-off. Clear written quote.</p></li>
<li class="card"><span class="font-display text-3xl text-saffron">4</span><h3 class="mt-1 text-lg">Regular schedule</h3><p class="text-sm">Same reliable team, tax invoices on 7 or 14-day terms.</p></li></ol>
<div class="mt-8 flex flex-col gap-3 sm:flex-row"><a href="contact.html?type=walkthrough" class="btn-primary">Book a site walk-through</a><a href="tel:{TEL}" data-call class="btn-ghost">{icon('phone')} Call the team now</a></div>''', 'bg-mist')
    body += section(f'''{eyebrow('Business FAQ')}<h2 class="mt-2 text-3xl">What Sydney business buyers ask</h2>{faq([
        ('Do you clean after hours?', 'Yes. After-hours office cleaning with secure access protocols. ' + ph('CONFIRM: hours and weekends')),
        ('Can you work around our trades?', 'Yes, builders’ cleans are planned around your trades and deadlines. ' + ph('CONFIRM: wording')),
        ('Do you invoice monthly?', 'Business clients get tax invoices on 7 or 14-day terms. Monthly invoicing: ' + ph('CONFIRM')),
        ('Are your staff police-checked?', 'Yes, police-cleared, and WWC-cleared for childcare work.'),
        ('Do you bring your own equipment and products?', 'Yes: steam equipment, eco products, and industrial steam and dust extraction for builders’ cleans.'),
    ])}''')
    body += cta_band('Get your business a price range in seconds')
    page('business.html', 'Commercial Cleaning Sydney for Small & Medium Businesses | Namaste Aussie Cleaners',
         'Office, construction, retail and gym cleaning across Sydney. Police-cleared eco steam cleaners, 7 or 14-day invoice terms, after-hours service.', body)


def sector_page(fn, title, desc, eb, h1, sub, sid, scope, extras, faqs, aside_extra=''):
    aside = f'''<div class="card"><p class="text-sm font-semibold text-eucalypt">Indicative starting price</p><p class="mt-1 font-display text-4xl text-ink">{from_price(sid)}<span class="text-lg text-amber-900">*</span></p>
<p class="mt-1 text-xs">* Current site shows {' / '.join(aud(x) for x in sorted(SV[sid]['site_figures']))}. {ph('CONFIRM')}</p>
<div class="mt-4 grid gap-2"><button type="button" data-open-chat class="btn-primary">{icon('chat')} Describe it for a price range</button><button type="button" data-call class="btn-ghost">{icon('phone')} Call a team member now</button></div>{aside_extra}</div>'''
    body = page_hero(eb, h1, sub, service=sid, aside=aside)
    body += section(f'''<div class="grid gap-10 lg:grid-cols-2"><div>{eyebrow('Scope')}<h2 class="mt-2 text-3xl">What’s included</h2>{checklist(scope, 1)}</div><div>{extras}</div></div>''')
    body += section(BIZ_TRUST, 'bg-mist')
    body += section(f'''{eyebrow('FAQ')}<h2 class="mt-2 text-3xl">Common questions</h2>{faq(faqs)}''')
    body += cta_band(service=sid)
    page(fn, title, desc, body)


def build_office():
    sector_page('office-cleaning-sydney.html', 'Office Cleaning Sydney | Eco Steam Cleaners | Namaste Aussie Cleaners',
                'After-hours office cleaning for Sydney small and medium businesses. Police-cleared team, tech-safe eco cleaning, 7 or 14-day invoice terms.',
                'Office cleaning Sydney', 'We clean while Sydney sleeps.', 'After-hours, tech-safe office cleaning for small and medium offices, co-working spaces and professional services.', 'office',
                ['Desks and tech sanitised (tech-safe cleaning)', 'Meeting rooms reset and ready', 'Kitchenette deep cleans', 'Rubbish and recycling out', 'After-hours, with secure access protocols', 'Keys and alarm handling ' + ph('CONFIRM: process'), 'Consistent cleaner each visit ' + ph('CONFIRM')],
                f'''{eyebrow('Frequency')}<h2 class="mt-2 text-3xl">Daily, weekly, fortnightly or one-off</h2><p class="mt-3">Pick what fits your office. The team tailors the scope after a quick walk-through.</p>
<div class="mt-5 flex flex-wrap gap-2"><span class="chip">Daily</span><span class="chip">Weekly</span><span class="chip">Fortnightly</span><span class="chip">One-off</span></div>
<p class="mt-6 text-sm">Accreditations: {ph('CONFIRM: any industry accreditation, e.g. Cleaning Accountability Framework')}</p>''',
                [('Can you clean after hours?', 'Yes, that’s our default for offices. ' + ph('CONFIRM: hours')), ('How do you handle keys and alarms?', 'Secure access protocols. ' + ph('CONFIRM: process detail')), ('How do we pay?', 'Tax invoices on 7 or 14-day terms; bank transfer or card.'), ('Will it disturb our IT gear?', 'We use tech-safe cleaning methods on desks and equipment.')])


def build_construction():
    sector_page('construction-cleaning-sydney.html', 'Builders & Construction Cleaning Sydney | Namaste Aussie Cleaners',
                'Builders and post-construction cleans across Sydney: handover-ready detailing with industrial steam and dust extraction.',
                'Construction cleaning Sydney', 'From dusty site to handover-ready.', 'Post-build detailing with industrial steam and dust extraction. We work around your trades and deadlines.', 'construction',
                ['Window tracks detailed', 'Paint and cement removal', 'Cabinetry detailing', 'Polished-floor scrubbing', 'Site offices and amenities', 'Debris removal', 'Handover-ready finish'],
                f'''{eyebrow('Stages')}<h2 class="mt-2 text-3xl">Every stage of the build</h2>
<ol class="mt-5 space-y-3"><li class="card !p-4"><strong class="text-ink">Rough / builders clean</strong></li><li class="card !p-4"><strong class="text-ink">Final clean</strong></li><li class="card !p-4"><strong class="text-ink">Pre-handover detail</strong></li><li class="card !p-4"><strong class="text-ink">Post-occupancy touch-up</strong></li></ol>
<p class="mt-5 text-sm">Site safety: White Card {ph('CONFIRM: team holds NSW White Card')}, SWMS on request {ph('CONFIRM')}, public liability {ph('CONFIRM: amount')}</p>''',
                [('Can you work around our trades?', 'Yes, we plan around your trades and deadlines.'), ('What do you bring?', 'Industrial steam and dust extraction, plus our eco products.'), ('Can you supply safety documents?', ph('CONFIRM: SWMS and White Cards on request')), ('How is it invoiced?', 'Tax invoices on 7 or 14-day terms.')])


def build_eol():
    sector_page('end-of-lease-cleaning.html', 'End of Lease Cleaning Sydney | Bond-Ready Steam Clean | Namaste Aussie Cleaners',
                'Bond-ready end of lease and move-out cleans in Sydney, Adelaide and Whyalla. Eco steam cleaning, approx. 4 hours, add carpet steam from $39/room.',
                'For home · End of lease', 'Get your bond back. Minus the stress.', 'A detailed, real-estate-ready clean using safe steam methods. Approx. 4 hours for an empty home.', 'end-of-lease',
                ['Kitchens: benches, splashbacks, cupboards', 'Bathrooms: tiles and grout', 'Floors steam-cleaned', 'Baseboards wiped', 'Windows steam-cleaned', 'Empty-home deep clean, approx. 4 hr'],
                f'''{eyebrow('Add-ons')}<h2 class="mt-2 text-3xl">Make it a full move-out</h2>
<ul class="mt-5 space-y-3"><li class="card flex items-center justify-between !p-4"><span>Carpet steam</span>{price_chip('carpet')}</li><li class="card flex items-center justify-between !p-4"><span>Upholstery steam</span>{price_chip('upholstery')}</li><li class="card flex items-center justify-between !p-4"><span>Window cleaning</span>{price_chip('windows')}</li></ul>
<div class="mt-6">{review_card(REVIEWS[2])}</div><p class="mt-3 text-sm">Bond-back guarantee: {ph('CONFIRM: offered? terms?')}</p>''',
                [('How long does it take?', 'About 4 hours for an empty home.'), ('Do I need to be there?', 'No, just arrange keys or a code.'), ('Is it real-estate ready?', 'Yes, it’s a detailed clean designed for inspections.'), ('Can I add carpets?', 'Yes, carpet steam is ' + from_price('carpet') + '* per room.')])


def build_ndis():
    body = f'''<section class="bg-mist px-4 pb-14 pt-12"><div class="mx-auto max-w-3xl">
<div class="flex items-center justify-between gap-4">{eyebrow('NDIS &amp; aged care')}<button id="aplus" type="button" aria-pressed="false" class="btn-ghost !min-h-11 !px-4">A+ Larger text</button></div>
<h1 class="mt-3 text-4xl sm:text-5xl">Respectful, reliable cleaning at home</h1>
<p class="mt-4 text-xl">We clean for NDIS participants and older Australians. The same friendly team each time. Clear prices. Safe products.</p>
<div class="mt-7 flex flex-col gap-3 sm:flex-row"><a href="contact.html?service=ndis" class="btn-primary">Ask for a quote</a><a href="tel:{TEL}" data-call class="btn-ghost">{icon('phone')} Call {PHONE}</a></div></div></section>'''
    body += section(f'''<div class="mx-auto max-w-3xl space-y-10">
<div><h2 class="text-3xl">NDIS cleaning support</h2><p class="mt-2">About 2 hours. {price_chip('ndis')}</p>{checklist(['Kitchen and bathroom sanitising', 'Laundry and ironing', 'Tidying living spaces', 'Appliance care', 'Transparent billing', 'Consistent team members'], 1)}
<p class="mt-4">Are we a registered NDIS provider? {ph('CONFIRM: NDIS registered, or self/plan-managed only; registration number')}</p></div>
<div><h2 class="text-3xl">Aged care cleaning</h2><p class="mt-2">About 2 hours. {price_chip('aged-care')}</p>{checklist(['Infection control', 'Bedroom sanitising', 'Common-area hygiene', 'Waste management'], 1)}</div>
<div class="card"><h2 class="text-2xl">Why families trust us</h2>{checklist(['Police-cleared team', 'Non-toxic, plant-based products only', 'Family-owned business', 'Please tell us about any health risks or illness, so we can plan safely'], 1)}</div>
{review_card(REVIEWS[1])}
<div><h2 class="text-3xl">How to book</h2><ol class="mt-4 list-decimal space-y-2 pl-6"><li>Call or text us on {PHONE}, or fill in the quote form.</li><li>Tell us what help you need and when.</li><li>We confirm the price and the team who will come.</li></ol></div>
</div>''')
    body += cta_band('Talk to a real person', 'Call or text us. We’ll take our time and answer your questions.', 'ndis')
    page('ndis-aged-care.html', 'NDIS Cleaning & Aged Care Cleaning | Police-Cleared Eco Cleaners | Namaste Aussie Cleaners',
         'Respectful NDIS cleaning support and aged care cleaning. Consistent team, transparent billing, non-toxic products.', body)


SERVICE_DETAIL = [
    ('Business & facilities', [
        ('office', 'Office cleaning', 'Offices', ['After-hours, secure access protocols, tech-safe cleaning', 'Desks and tech sanitising', 'Meeting-room readiness', 'Kitchenette deep cleans', 'Rubbish and recycling'], 'office-cleaning-sydney.html'),
        ('construction', 'Construction & builders clean', 'Builders, renovators', ['Industrial steam and dust extraction', 'Window tracks, paint and cement removal', 'Cabinetry detailing, polished-floor scrubbing', 'Site offices and amenities, debris removal', 'Handover-ready'], 'construction-cleaning-sydney.html'),
        ('commercial', 'Commercial cleaning', 'Retail, gyms, commercial hubs', ['High-touch surface sanitising', 'Commercial floor care', 'Window and glass', 'Staff breakout areas', 'Custom frequency'], 'commercial-cleaning-sydney.html'),
        ('childcare', 'Childcare centre cleaning', 'Childcare centres', ['Chemical-free, hospital-grade hygiene', 'Police and WWC cleared', 'High chairs, play mats and toys', 'Nappy-change areas and sleep rooms'], 'childcare-school-cleaning.html'),
        ('school', 'School cleaning', 'Schools', ['Safe, hygienic learning spaces'], 'childcare-school-cleaning.html'),
    ]),
    ('Home', [
        ('end-of-lease', 'Move-in / move-out & end of lease', 'Tenants, landlords, sellers', ['Real-estate-ready detail clean', 'Kitchens, bathrooms, floors, baseboards', 'Steam-cleaned windows and floors'], 'end-of-lease-cleaning.html'),
        ('home-regular', 'Regular home cleaning', 'Households', ['Child- and pet-safe, flexible weekly bookings', 'Kitchen benches and splashbacks', 'Bathroom tiles and grout', 'Dusting, vacuuming, mopping hard floors'], None),
        ('deep-clean', 'One-off deep clean', 'Households', ['A deep eco steam clean from top to bottom'], None),
    ]),
    ('NDIS & aged care', [
        ('ndis', 'NDIS cleaning support', 'NDIS participants and carers', ['Kitchen and bathroom sanitising', 'Laundry and ironing', 'Living-space organisation, appliance care', 'Transparent billing, consistent team'], 'ndis-aged-care.html'),
        ('aged-care', 'Aged care cleaning', 'Seniors, aged care settings', ['Infection control', 'Bedroom sanitisation', 'Common-area hygiene, waste management'], 'ndis-aged-care.html'),
    ]),
    ('Specialist', [
        ('carpet', 'Carpet steam cleaning', 'Homes, rentals, businesses', ['Per-room steam clean'], None),
        ('upholstery', 'Upholstery steam cleaning', 'Homes, businesses', ['Per-sofa steam clean'], None),
        ('windows', 'Window cleaning', 'Homes and businesses', ['Interior and exterior, streak-free', 'Plant-derived cleaning agents'], None),
    ]),
]


def build_services():
    groups = ''
    for g, items in SERVICE_DETAIL:
        cards = ''
        for sid, name, who, inc, link in items:
            dur = SV[sid]['duration']
            cards += f'''<article id="{sid}" class="card flex flex-col scroll-mt-24"><div class="flex flex-wrap items-start justify-between gap-2"><h3 class="text-xl">{html.escape(name)}</h3>{price_chip(sid)}</div>
<p class="mt-1 text-sm">For: {who}{' · ' + dur if dur else ''}</p><ul class="mt-3 space-y-1.5 text-sm">{''.join(f'<li class="flex gap-2"><span class="text-action">{icon("check", "size-4 mt-1")}</span>{html.escape(i)}</li>' for i in inc)}</ul>
<div class="mt-auto flex gap-4 pt-5">{f'<a href="{link}" class="font-semibold text-action hover:underline">More</a>' if link else ''}<a href="contact.html?service={sid}" class="ml-auto inline-flex items-center gap-1 font-semibold text-ink hover:text-action">Get a quote for this {icon("arrow", "size-4")}</a></div></article>'''
        groups += f'<h2 class="mt-14 text-3xl first:mt-0">{html.escape(g)}</h2><div class="mt-6 grid gap-6 md:grid-cols-2 lg:grid-cols-3">{cards}</div>'
    chips = ''.join(f'<a class="chip shrink-0" href="#{items[0][0]}">{html.escape(g)}</a>' for g, items in SERVICE_DETAIL)
    body = f'''<section class="bg-mist px-4 py-12"><div class="mx-auto max-w-6xl">{eyebrow('Services')}<h1 class="mt-2 text-4xl sm:text-5xl">All 13 services, one eco team</h1><p class="mt-3 max-w-2xl text-lg">Steam-clean power for Sydney businesses and homes, plus Adelaide and Whyalla.</p><nav aria-label="Service groups" class="mt-6 flex gap-2 overflow-x-auto">{chips}</nav></div></section>'''
    body += section(groups + f'<p class="mt-8 text-sm">* Unconfirmed “from” prices from the current website {ph("CONFIRM")}</p>')
    body += cta_band()
    page('services.html', 'Cleaning Services Sydney: Office, Construction, End of Lease, NDIS | Namaste Aussie Cleaners',
         'All 13 eco steam cleaning services: office, construction, commercial, childcare, schools, end of lease, home, NDIS, aged care, carpet, upholstery and windows.', body)


def price_rows():
    rows = ''
    for s in P['services']:
        if not s['offered']:
            continue
        f = sorted(s['site_figures'])
        unit = '' if s['unit'] == 'visit' else f' per {s["unit"]}'
        conflict = f'<span class="block text-xs text-amber-800">Site shows {" / ".join(aud(x) for x in f)} [[CONFIRM]]</span>' if len(f) > 1 else '<span class="block text-xs text-slate-500">[[CONFIRM]]</span>'
        dur = f'<span class="block text-xs font-normal text-slate-500">{s["duration"]}</span>' if s['duration'] else ''
        rows += f'<tr class="border-b border-line"><th scope="row" class="py-3 pr-3 text-left font-semibold text-ink">{html.escape(s["name"])}{dur}</th><td class="py-3 text-right whitespace-nowrap"><span class="font-semibold text-ink">From {aud(f[0])}{unit}</span>{conflict}</td></tr>'
    return rows


def build_prices():
    body = f'''<section class="bg-mist px-4 py-12"><div class="mx-auto max-w-3xl">{eyebrow('Prices')}<h1 class="mt-2 text-4xl sm:text-5xl">Clear “from” prices</h1><p class="mt-3 text-lg">Prices are a guide. Your exact quote depends on size, condition and frequency.</p>
<p class="mt-4 rounded-xl border border-saffron/60 bg-saffron/10 p-4 text-sm text-ink"><strong>Owner review needed.</strong> The current website lists different prices for the same service on different pages. This table shows the lowest figure and every figure found, all unconfirmed. All prices AUD; GST {ph('CONFIRM: included?')}.</p></div></section>'''
    body += section(f'''<div class="mx-auto max-w-3xl"><table class="w-full text-left"><caption class="sr-only">Starting prices by service</caption><thead><tr class="border-b-2 border-ink text-sm"><th scope="col" class="py-2">Service</th><th scope="col" class="py-2 text-right">Starting price</th></tr></thead><tbody data-price-table>{price_rows()}</tbody></table>
<p class="mt-6 text-sm">Extras (oven, inside fridge, balcony): {ph('CONFIRM: list of extras and prices')}. Recurring plans: {ph('CONFIRM: wanted? names, prices')}</p>
<div class="mt-8 flex flex-col gap-3 sm:flex-row"><a href="index.html#estimator" class="btn-primary">{icon('calc')} Estimate my job</a><a href="tel:{TEL}" data-call class="btn-ghost">{icon('phone')} Call the team</a></div></div>''')
    page('prices.html', 'Cleaning Prices | Namaste Aussie Cleaners', 'Starting prices for office, construction, end of lease, home, NDIS, carpet and window cleaning. AUD.', body)


def build_areas():
    regions = ['CBD and North Sydney', 'Inner West', 'Eastern Suburbs', 'North Shore and Northern Beaches', 'Hills District and Norwest', 'Parramatta and Western Sydney', 'Sutherland Shire and South West']
    body = f'''<section class="bg-mist px-4 py-12"><div class="mx-auto max-w-6xl">{eyebrow('Areas')}<h1 class="mt-2 text-4xl sm:text-5xl">Where we clean</h1><p class="mt-3 max-w-2xl text-lg">Sydney leads for business cleaning. Our family’s home base is Whyalla, and we work across Adelaide too.</p></div></section>'''
    body += section(f'''<div id="sydney" class="scroll-mt-24"><h2 class="text-3xl">Sydney, NSW</h2><p class="mt-2">{ph('CONFIRM: the owner has a team and capacity for Sydney commercial clients, and which regions')}</p>
<ul class="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">{''.join(f'<li class="card !p-4"><p class="font-semibold text-ink">{r}</p><p class="mt-1 text-xs">{ph("CONFIRM: served?")}</p></li>' for r in regions)}</ul></div>
<div id="adelaide" class="mt-14 scroll-mt-24"><h2 class="text-3xl">Adelaide, SA</h2><p class="mt-2">Across Adelaide suburbs. {ph('ADD: suburbs served')}</p></div>
<div id="whyalla" class="mt-14 scroll-mt-24"><h2 class="text-3xl">Whyalla, SA</h2><p class="mt-2">The heart of our family-owned business. Customers in Whyalla Norrie, Whyalla Playford and Whyalla Stuart. {ph('ADD: full suburb list')}</p></div>
<p class="mt-10 card">Not sure we cover you? <a class="font-semibold text-action underline" href="{SMS_BODY}">Text us your suburb</a> on {PHONE}.</p>''')
    page('areas.html', 'Cleaning Areas: Sydney, Adelaide & Whyalla | Namaste Aussie Cleaners', 'Eco steam cleaning across Sydney NSW, Adelaide SA and Whyalla SA.', body)


def tile(name, value, label, ic, req=False):
    r = ' required aria-describedby="err-' + name + '"' if req else ''
    return f'<label class="tile relative"><input type="radio" name="{name}" value="{value}"{r}><span>{icon(ic, "size-5 text-action")}{label}</span></label>'


def build_contact():
    svc_tiles = ''.join(tile('service', s['id'], html.escape(s['name']), {'business': 'building', 'home': 'home', 'care': 'heart', 'specialist': 'spark'}[s['group']], i == 0) for i, s in enumerate(P['services']))
    prop = ''.join(tile('property', v, v, ic) for v, ic in [('House', 'home'), ('Unit', 'home'), ('Office', 'building'), ('Centre', 'baby'), ('Site', 'hardhat'), ('Shop / gym', 'store')])
    freq = ''.join(tile('frequency', v, v, 'clock') for v in ['One-off', 'Weekly', 'Fortnightly', 'Monthly', 'Daily'])
    form = f'''<form id="quote-form" action="mailto:{EMAIL}" method="post" enctype="text/plain" novalidate class="card !p-5 sm:!p-8">
<div class="q-step-only mb-6"><div class="flex justify-between text-sm font-semibold"><span id="q-step-label">Step 1 of 3</span><span class="text-slate">about 60–90 seconds</span></div><div class="mt-2 h-2 rounded-full bg-mist"><div id="q-progress" class="h-2 rounded-full bg-action transition-all" style="width:33%"></div></div></div>
<div id="q-errors" class="mb-4 rounded-xl border border-alert bg-red-50 p-3 text-sm text-alert" tabindex="-1" hidden role="alert"></div>
<input type="text" name="_gotcha" class="hidden" tabindex="-1" autocomplete="off" aria-hidden="true">
<fieldset data-step class="space-y-6"><h2 class="text-2xl">What do you need?</h2>
  <div><legend class="font-semibold text-ink">Service <span class="text-alert">*</span></legend><div class="mt-2 grid gap-2 sm:grid-cols-2">{svc_tiles}</div><p id="err-service" class="field-err mt-1 text-sm text-alert" hidden>Pick a service.</p></div>
  <div><p class="font-semibold text-ink">Property type</p><div class="mt-2 grid grid-cols-2 gap-2 sm:grid-cols-3">{prop}</div></div>
  <label class="block font-semibold text-ink">Suburb <span class="text-alert">*</span><input id="q-suburb" name="suburb" class="field mt-1" required autocomplete="address-level2" aria-describedby="err-suburb"><span id="err-suburb" class="field-err mt-1 block text-sm font-normal text-alert" hidden>Enter your suburb.</span></label>
  <div class="grid gap-4 sm:grid-cols-2"><label class="block font-semibold text-ink">Preferred date<input name="date" type="date" class="field mt-1"></label></div>
  <div><p class="font-semibold text-ink">How often?</p><div class="mt-2 grid grid-cols-2 gap-2 sm:grid-cols-5">{freq}</div></div>
</fieldset>
<fieldset data-step class="space-y-6"><h2 class="text-2xl">About the space</h2>
  <div class="grid grid-cols-2 gap-4 sm:grid-cols-4">
    <label class="block font-semibold text-ink">Bedrooms<input name="bedrooms" type="number" min="0" inputmode="numeric" class="field mt-1"></label>
    <label class="block font-semibold text-ink">Bathrooms<input name="bathrooms" type="number" min="0" inputmode="numeric" class="field mt-1"></label>
    <label class="block font-semibold text-ink">Storeys<input name="storeys" type="number" min="1" inputmode="numeric" class="field mt-1"></label>
    <label class="block font-semibold text-ink">Approx. m²<input name="size_m2" type="number" min="0" inputmode="numeric" class="field mt-1"></label>
  </div>
  <div><p class="font-semibold text-ink">Extras {ph('CONFIRM: extras list and prices')}</p><div class="mt-2 flex flex-wrap gap-3">{''.join(f'<label class="flex items-center gap-2"><input type="checkbox" name="extras" value="{x}" class="size-5 accent-action">{x}</label>' for x in ['Oven', 'Inside fridge', 'Windows', 'Carpets', 'Balcony'])}</div></div>
  <label class="flex items-center gap-2 font-semibold text-ink"><input type="checkbox" name="pets" value="yes" class="size-5 accent-action"> Pets on site</label>
  <label class="block font-semibold text-ink">Access (keys, code, someone home)<input name="access" class="field mt-1"></label>
  <label class="block font-semibold text-ink">Anything else?<textarea id="q-notes" name="notes" rows="4" class="field mt-1"></textarea></label>
  <p class="text-sm">Photo upload: {ph('ADD: form endpoint first; images only, max 5 MB')}</p>
</fieldset>
<fieldset data-step class="space-y-5"><h2 class="text-2xl">Your details</h2>
  <div class="grid gap-4 sm:grid-cols-2">
    <label class="block font-semibold text-ink">First name <span class="text-alert">*</span><input name="first_name" class="field mt-1" required autocomplete="given-name" aria-describedby="err-fn"><span id="err-fn" class="field-err mt-1 block text-sm font-normal text-alert" hidden>Enter your first name.</span></label>
    <label class="block font-semibold text-ink">Last name <span class="text-alert">*</span><input name="last_name" class="field mt-1" required autocomplete="family-name" aria-describedby="err-ln"><span id="err-ln" class="field-err mt-1 block text-sm font-normal text-alert" hidden>Enter your last name.</span></label>
    <label class="block font-semibold text-ink">Mobile <span class="text-alert">*</span><input name="phone" type="tel" inputmode="tel" class="field mt-1" required autocomplete="tel" aria-describedby="err-ph"><span id="err-ph" class="field-err mt-1 block text-sm font-normal text-alert" hidden>Enter a phone number.</span></label>
    <label class="block font-semibold text-ink">Email <span class="text-alert">*</span><input name="email" type="email" class="field mt-1" required autocomplete="email" aria-describedby="err-em"><span id="err-em" class="field-err mt-1 block text-sm font-normal text-alert" hidden>Enter a valid email.</span></label>
  </div>
  <div><p class="font-semibold text-ink">Best way to reach you</p><div class="mt-2 grid grid-cols-3 gap-2">{tile('contact_pref', 'Call', 'Call', 'phone')}{tile('contact_pref', 'Text', 'Text', 'msg')}{tile('contact_pref', 'Email', 'Email', 'send')}</div></div>
  <label class="block font-semibold text-ink">How did you hear about us?<select name="source" class="field mt-1"><option value="">Choose…</option><option>Facebook</option><option>Google Search</option><option>Google Map</option><option>Friend</option><option>Other</option></select></label>
  <label class="flex items-start gap-3"><input type="checkbox" name="consent" value="yes" required class="mt-1 size-5 accent-action" aria-describedby="err-consent"><span>I agree to Namaste Aussie Cleaners using these details to reply to my quote. <a href="privacy.html" class="text-action underline">Privacy</a> <span class="text-alert">*</span><span id="err-consent" class="field-err block text-sm text-alert" hidden>Please tick to continue.</span></span></label>
</fieldset>
<div class="mt-8 flex gap-3"><button id="q-back" type="button" class="btn-ghost" hidden>Back</button><button id="q-next" type="button" class="btn-primary ml-auto">Next</button><button id="q-submit" type="submit" class="btn-primary ml-auto">{icon('send')} Send my quote request</button></div>
<p class="mt-4 text-xs text-slate">Prototype: no form inbox is connected yet {ph('ADD: form endpoint')}, so requests are saved on this device only. Offline? We’ll keep it and send when you’re back online.</p>
</form>
<div id="q-success" class="card text-center" hidden role="status"><svg viewBox="0 0 52 52" class="mx-auto size-16 text-action" aria-hidden="true"><circle cx="26" cy="26" r="24" fill="#EEF6F5"/><path class="tick" d="M15 27l7 7 15-15" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round"/></svg>
<h2 class="mt-3 text-3xl" tabindex="-1">Thanks, <span data-fname></span>.</h2><p class="mt-2">We’ll be in touch within 24 hours {ph('CONFIRM')}. Need us sooner? Call or text {PHONE}.</p>
<p data-offline class="mt-2 font-semibold text-ink" hidden>Saved. We’ll send it as soon as you’re back online.</p>
<div class="mt-5 flex flex-col justify-center gap-3 sm:flex-row"><button type="button" data-call class="btn-primary">{icon('phone')} Call a team member now</button><a data-mailto href="mailto:{EMAIL}" class="btn-ghost">Also email it to us</a></div></div>'''
    body = f'''<section class="bg-mist px-4 py-12"><div class="mx-auto max-w-3xl">{eyebrow('Free quote')}<h1 class="mt-2 text-4xl sm:text-5xl">Tell us about your space</h1><p class="mt-3 text-lg">We’ll send a no-obligation quote within 24 hours {ph('CONFIRM')}. In a hurry? <button type="button" data-call class="font-semibold text-action underline">Call a team member now</button>.</p></div></section>'''
    body += section(f'''<div class="mx-auto max-w-3xl">{form}
<details class="mt-6 rounded-2xl border border-line bg-white px-5"><summary class="min-h-14 cursor-pointer py-4 font-semibold text-ink">Payment and cancellation, in plain words</summary><div class="pb-5 text-sm">{POLICY_SHORT}</div></details>
<div class="mt-6 grid gap-3 sm:grid-cols-3"><a href="tel:{TEL}" data-call class="card flex items-center gap-3 !p-4 font-semibold text-ink">{icon('phone', 'size-5 text-action')} Call</a><a href="{SMS_BODY}" class="card flex items-center gap-3 !p-4 font-semibold text-ink">{icon('msg', 'size-5 text-action')} Text</a><a href="mailto:{EMAIL}" class="card flex items-center gap-3 !p-4 font-semibold text-ink">{icon('send', 'size-5 text-action')} Email</a></div></div>''', '!pt-8')
    page('contact.html', 'Get a Free Cleaning Quote | Namaste Aussie Cleaners', 'Request a no-obligation cleaning quote for your Sydney office, site or home. Reply within 24 hours.', body)


POLICY_SHORT = '<ul class="list-disc space-y-1 pl-5"><li>Home visits pay on the day. Business clients can have 7 or 14-day terms. Bank transfer and all major cards.</li><li>Reschedule free with 24 hours’ notice. Later changes: 50% fee. Same-day cancellation: full fee.</li><li>Arrange keys or a code. If we can’t get in, a small call-out fee applies.</li></ul>'


def build_policies():
    body = section(f'''<div class="mx-auto max-w-3xl">{eyebrow('Policies')}<h1 class="mt-2 text-4xl sm:text-5xl">Our service promise, in plain words</h1>
<h2 class="mt-10 text-2xl">Booking and payment</h2><p class="mt-2">Home visits pay on the day. Business clients can have 7 or 14-day invoice terms. We accept bank transfer and all major cards.</p>
<h2 class="mt-8 text-2xl">Changes and cancellations</h2><p class="mt-2">Need to reschedule? Give us 24 hours’ notice. Changes with less notice cost 50% of the booking. Same-day cancellations are charged in full.</p>
<h2 class="mt-8 text-2xl">Access</h2><p class="mt-2">Please arrange keys or access codes. If our team can’t get in, a small call-out fee applies {ph('CONFIRM: amount')}.</p>
<h2 class="mt-8 text-2xl">Safety and pets</h2><p class="mt-2">We use non-toxic supplies only. Please secure pets, and tell us about maintenance issues, health risks or illness before we arrive.</p>
<h2 class="mt-8 text-2xl">Privacy</h2><p class="mt-2">See our <a href="privacy.html" class="text-action underline">privacy policy</a>. We never store card details locally.</p></div>''')
    page('policies.html', 'Service Policies: Payment, Cancellation, Access | Namaste Aussie Cleaners', 'Plain-language booking, payment, cancellation, access and safety policies.', body)


def stub(fn, title, h1, para, sid=None):
    q = f'contact.html?service={sid}' if sid else 'contact.html'
    body = section(f'''<div class="mx-auto max-w-3xl"><p class="inline-block rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-900">Draft page · coming in the full build</p><h1 class="mt-4 text-4xl sm:text-5xl">{h1}</h1><div class="mt-4 space-y-3 text-lg">{para}</div>
<div class="mt-8 flex flex-col gap-3 sm:flex-row"><a href="{q}" class="btn-primary">Get a free quote</a><a href="tel:{TEL}" data-call class="btn-ghost">{icon('phone')} Call {PHONE}</a></div></div>''')
    page(fn, title + ' | Namaste Aussie Cleaners', re_strip(para)[:150], body)


def re_strip(s):
    import re
    return re.sub('<[^>]+>', '', s)


def build_stubs():
    stub('commercial-cleaning-sydney.html', 'Commercial Cleaning Sydney: Retail, Gyms, Studios', 'Retail, gym and studio cleaning, Sydney',
         f'<p>High-touch surface sanitising, commercial floor care, window and glass, staff breakout areas, at a frequency that suits you. {price_chip("commercial")}</p>', 'commercial')
    stub('childcare-school-cleaning.html', 'Childcare & School Cleaning', 'Childcare and school cleaning',
         f'<p>Chemical-free, hospital-grade hygiene by police and WWC-cleared staff: high chairs, play mats and toys, nappy-change areas and sleep rooms. Schools: safe, hygienic learning spaces. Childcare {price_chip("childcare")} · Schools {price_chip("school")}</p>', 'childcare')
    stub('about.html', 'About Us', 'Family-owned. Eco-first. Trusted in your space.',
         f'<p>Namaste Aussie Cleaners is a family-owned eco steam cleaning business with its home base in Whyalla, serving Adelaide and Sydney.</p><p>{ph("ADD: founder story, year started, team photo")} {ph("CONFIRM: feature Jitendra Gautam as founder?")} {ph("CONFIRM: brand name spelling, Namaste Aussie Cleaners or Namaste Aussie Clean")}</p>')
    stub('blog.html', 'Blog', 'Cleaning tips and news',
         '<p>Our three existing posts by Jitendra Gautam move here in the full build:</p><ul class="list-disc pl-6"><li>Eco-Friendly Steam Cleaning Tips for Your Space</li><li>Why Steam Cleaning Works for Homes and Businesses</li><li>Cleaning Solutions Tailored for Business Schools and Apartment Complexes</li></ul><p><span class="ph">[[CONFIRM: post years]]</span></p>')
    stub('privacy.html', 'Privacy', 'Privacy policy (draft)',
         f'<p>We collect your name, phone, email, address, cleaning preferences and feedback. We use them for visits, reminders, tax invoices and quality checks. We share them only with our vetted cleaners, payment partners, or officials when the law requires. We use encryption and never store card details locally. You can ask to see, correct or delete your details, or opt out, by calling {PHONE} or emailing {EMAIL}.</p><p>{ph("ADD: form provider, analytics, data location, retention; legal review")}</p>')
    stub('accessibility.html', 'Accessibility', 'Accessibility statement (draft)',
         f'<p>We aim to meet WCAG 2.2 AA. If something is hard to use, call {PHONE} or email {EMAIL} and we’ll help and fix it.</p><p>{ph("CONFIRM: final statement after the accessibility audit")}</p>')


def build_misc():
    body = section(f'''<div class="mx-auto max-w-xl text-center"><p class="font-display text-7xl text-saffron">404</p><h1 class="mt-2 text-4xl">This page has been cleaned away</h1><p class="mt-3">Let’s get you somewhere useful.</p><div class="mt-6 flex flex-col justify-center gap-3 sm:flex-row"><a href="index.html" class="btn-primary">Go home</a><a href="contact.html" class="btn-ghost">Get a quote</a></div></div>''')
    page('404.html', 'Page not found | Namaste Aussie Cleaners', 'Page not found.', body)
    body = section(f'''<div class="mx-auto max-w-xl text-center"><h1 class="text-4xl">You’re offline</h1><p class="mt-3 text-lg">Call or text us on {PHONE} and we’ll sort your quote.</p><div class="mt-6 flex flex-col justify-center gap-3 sm:flex-row"><a href="tel:{TEL}" class="btn-primary">{icon('phone')} Call</a><a href="{SMS_BODY}" class="btn-ghost">{icon('msg')} Text</a></div></div>''')
    page('offline.html', 'Offline | Namaste Aussie Cleaners', 'You are offline.', body)
    body = section(f'''<div class="mx-auto max-w-3xl">{eyebrow('Prototype tool')}<h1 class="mt-2 text-4xl">Test outbox</h1>
<p class="mt-3">Every “Call a team member” in this prototype creates the text the team’s mobile ({PHONE}) would receive. <strong>Nothing is actually sent.</strong> Messages are stored only in this browser so you can check the wording.</p>
<ul id="outbox-list" class="mt-8 space-y-4"></ul><button id="outbox-clear" type="button" class="btn-ghost mt-6">Clear test messages</button></div>''')
    page('test-outbox.html', 'Test outbox (prototype) | Namaste Aussie Cleaners', 'Simulated lead texts from the prototype.', body)
    open(os.path.join(SITE, 'call.html'), 'w').write(f'<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Calling Namaste Aussie Cleaners</title><meta http-equiv="refresh" content="0; url=tel:{TEL}"></head><body><p>Calling <a href="tel:{TEL}">{PHONE}</a>…</p></body></html>\n')


def build_data():
    os.makedirs(os.path.join(SITE, 'assets', 'data'), exist_ok=True)
    json.dump(P, open(os.path.join(SITE, 'assets', 'data', 'prices.json'), 'w'), indent=2, ensure_ascii=False)
    open(os.path.join(SITE, 'assets', 'data', 'prices.js'), 'w').write('/* Generated from prices.json by build.py. Used when the site is opened from a file. */\nwindow.NAMASTE_PRICES=' + json.dumps(P, ensure_ascii=False) + ';\n')
    services = {'_note': 'Service and sector flags. offered:false entries are built but hidden until the owner confirms.', 'sectors': [
        {'id': s['id'], 'name': s['name'], 'group': s['group'], 'offered': True} for s in P['services']] + [
        {'id': 'strata', 'name': 'Strata and common-area cleaning', 'group': 'business', 'offered': False},
        {'id': 'medical', 'name': 'Medical and dental clinic cleaning', 'group': 'business', 'offered': False},
        {'id': 'airbnb', 'name': 'Airbnb / short-stay turnovers', 'group': 'home', 'offered': False},
        {'id': 'warehouse', 'name': 'Warehouse and light industrial', 'group': 'business', 'offered': False}]}
    json.dump(services, open(os.path.join(SITE, 'assets', 'data', 'services.json'), 'w'), indent=2)


if __name__ == '__main__':
    build_data()
    build_index(); build_business(); build_office(); build_construction(); build_eol(); build_ndis()
    build_services(); build_prices(); build_areas(); build_contact(); build_policies(); build_stubs(); build_misc()
    print('built')
