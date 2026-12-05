# Decisions (Phase 1 prototype, 5 Dec 2026)

## Owner/requester overrides of the build prompt
- **Tailwind CSS** used at the requester's request (the prompt said native CSS only for Phase 1). Tailwind v4.3.5 (npm, checked 5 Dec 2026), compiled once to one static CSS file, so the site still ships zero npm dependencies and no build step to host it.
- **Hero estimate is shown now** (the prompt said hide estimates until prices are confirmed). The requester asked for it as the hero highlight. Every estimate is labelled indicative and unconfirmed; the flag `show_unconfirmed_estimates` in prices.json documents it.
- **Lead text on call** added as a clearly labelled test example (mock). No SMS provider or account created.

## Colour
Kept the brief's palette and tuned its roles for small and medium businesses:
- Deep ink green `#14302B` for headings and dark bands: steady and businesslike, without the cold corporate blue or luxury black/gold that signal "expensive".
- Eucalyptus action green `#1F6B4A` for every button and link: reads as clean, eco and "go"; white text passes WCAG AA.
- Saffron `#E8A33D` only on price chips, the estimate box and small highlights: a warm "good value" cue that also nods to Namaste. Never used as text on white.
- Mist `#EEF6F5` backgrounds: feels freshly cleaned and keeps pages light.

## Type
Fraunces (headings, warm and a bit premium) + Inter (body, very legible for older and NDIS users). Self-hosted variable WOFF2 (Fontsource 5.3.0).

## Tech
- Classic deferred script instead of ES modules so the prototype also works opened straight from a file.
- Pages share header/footer through a small Python generator (`src/build.py`); output is plain HTML.
- Hero headline: "Sydney's spotless. Minus the chemicals." (from the brief's options). Hero animation: fog wipe ("steam clears the glass"), rising steam wisps and word reveal, all off with reduced motion.
- No photos or logo supplied: leaf mark + wordmark and labelled photo slots.
- Dark mode, View Transitions polish, Background Sync, blog migration and screenshots in the manifest are deferred.
- Chat: rule-based helper reusing the estimator; can be swapped for a real AI agent in Phase 2 [[CONFIRM: wanted? cost]].
- Strata, medical, Airbnb and warehouse sectors are in services.json with offered:false and not shown.
