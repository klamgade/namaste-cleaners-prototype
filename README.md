# Namaste Aussie Cleaners: Phase 1 prototype

Static site, no server needed. Open `index.html` in a browser, or upload the folder to any static host
(Vercel, Netlify, Cloudflare Pages, GitHub Pages). Phase 2 (full-stack) has NOT started: it waits for the
owner's written "Phase 1 confirmed, start Phase 2".

## What's real and what's mocked
| Feature | Status |
|---|---|
| Price range estimator (hero + chat) | Real logic in the browser. Uses ONLY `assets/data/prices.json` figures (the "from" prices on the current Wix site). All flagged indicative and unconfirmed. Lowest to highest site figure per service, times rooms/sofas for per-unit services. No invented multipliers. |
| "Call a team member now" | Real: opens the phone dialler (`tel:+61452517812`). |
| Text of the lead details to the team mobile | **MOCK.** Nothing is sent. The message is saved in this browser and shown on `test-outbox.html`. Search `MOCK` in `assets/js/app.js`. Phase 2: server endpoint + SMS provider [[CONFIRM: provider and cost]]. |
| "Text it from my phone instead" | Real: opens the visitor's SMS app with the details pre-filled; the visitor sends it. |
| Chat assistant | Real but rule-based (keyword matching + the same estimator). No AI service, no live person; labelled as such. |
| Voice | Real browser features: speech-to-text (Web Speech API, Chrome/Edge/Safari; hidden on Firefox) and read-aloud replies (speech synthesis). Typed input always works. Speech recognition in Chrome sends audio to Google's service. |
| Quote form | 3 steps, validation and offline queue are real. **Submit is MOCK** until a form endpoint is added (saved on the device; offers an email fallback). |
| PWA | Manifest, icons, service worker, offline page, install card. Works when served over https. |

## Common edits
- **Prices:** edit `assets/data/prices.json` (`site_figures`, `confirmed`). On a web server the site reads it directly. Then run `python3 src/build.py` (from the build folder) to refresh `prices.js` and the no-JS tables.
- **Phone / lead mobile / form endpoint:** `CONFIG` at the top of `assets/js/app.js`.
- **Chat answers:** the `FAQ` list in `assets/js/app.js`.
- **Styles:** Tailwind CSS v4, compiled to `assets/css/styles.css` from `src/input.css`:
  `npx @tailwindcss/cli -i src/input.css -o site/assets/css/styles.css --minify`

## Old Wix URLs to redirect (301) at launch
/get-a-quote → /contact.html · /book-online → /contact.html · /legal-information → /policies.html ·
/privacy-policy → /privacy.html · /areas-we-service → /areas.html · /service-page/* → matching service page · /post/* → /blog.html (Phase 2 migrates posts)

## Launch checklist (later)
robots.txt is set to block search while this is a preview. Claim a Sydney Google Business Profile. Fill every placeholder in PLACEHOLDERS.md.
