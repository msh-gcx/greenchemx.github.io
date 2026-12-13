# GreenChemX website

Static site. No build step, no dependencies, no framework. Open `index.html` directly
or serve the folder — both work, because every path is relative.

```bash
python -m http.server 4321
```

## Pages

| File | Purpose |
| --- | --- |
| `index.html` | Home: hero, capability pillars, six-sector grid, engagement process, metrics, insights |
| `capabilities.html` | The four capabilities in depth, engagement models, FAQ |
| `industries.html` | The six sectors in depth, with the standards each is audited against |
| `about.html` | Principles, team model, engagement terms, work we decline |
| `insights.html` | Article index |
| `contact.html` | Engagement brief form |

## Structure

```
assets/css/main.css   Design tokens + all component styles
assets/js/main.js     Hero canvas, scroll reveal, nav, theme, form validation
assets/img/*.svg      Eight scientific artworks
```

Header and footer markup is duplicated across the six pages. That is the cost of
having no build step; if the site grows past ~10 pages, move to a static generator
rather than maintaining the duplication by hand.

## Homepage: hard 2-screen budget — don't let this drift back

The homepage has an explicit length constraint: hero through the closing CTA
should fit in roughly **two 900px-tall screens** (~1800px), measured with the
sticky header but *excluding* the site footer (the footer is identical chrome on
all six pages, not homepage content, and is not part of the budget). As of the
last measurement, real content height is **~1854px / 2.06 screens** at 1280px
viewport width — verified with the method in the next section, not eyeballed.

The homepage is **only**: hero → sectors-served strip → a four-item capability
row → closing CTA. Nothing else. If you're about to add a section back, it almost
certainly belongs on a detail page instead, with at most a one-line teaser + link
left on the homepage:

- **Industries** ("Six sectors") lives entirely on `industries.html` — there is
  **no industries content on the homepage at all**, not even a teaser. Reachable
  only via the Industries dropdown or the sectors-served strip.
- **Insights** ("Notes from the laboratory") lives entirely on `insights.html` —
  same treatment, no homepage teaser. Reachable via the top-nav link.
- **Capabilities**: the one exception. `index.html` keeps a compact four-card row
  (`.card.card--link.card--compact`), one clause per card, each linking to its
  `capabilities.html#anchor`. This is the one piece of "what we do" preview judged
  important enough to survive on the homepage; full detail is still on
  `capabilities.html`.
- **Metrics + client quote** (140+, 18yrs, 92%, £0, the process-engineering quote)
  moved to `about.html`, right after the page head and before "Six commitments" —
  it's proof-of-work content, and belongs beside the commitments it backs up.
- **"Evidence first. Opinion last."** (the method/epistemics pitch) is the first
  section on `capabilities.html`, right after the page head and before the four
  capability details — it explains how those four are actually carried out. No
  image panel there: the same `art--characterisation` graphic already appears in
  the failure-analysis detail immediately below it.
- **"How an engagement actually runs"** (the four-stage process) is on
  `capabilities.html` between the capability details and "Engagement models".
  Complementary, not duplicate: Process is the *sequence of stages* inside a
  scoped investigation; Engagement models are the *commercial formats* (opinion /
  investigation / embedded) you buy that sequence in. Keep them adjacent but
  distinct — don't merge them.

Two homepage-only density modifiers exist purely to hit the 2-screen budget —
don't apply them elsewhere without reconsidering the rhythm on that page:

- `.section--tight` on the capability row (`padding-block: var(--section-y) * 0.6`
  — this class already existed, just wasn't used on the homepage before).
- `.cta-band--tight` on the closing CTA (same 0.6× treatment; added for this,
  since no tight variant of `.cta-band__inner` existed).

If a future change needs to claw back space, the honest levers left are: drop the
one-line capability descriptions to icon+title only, or revisit whether the
sectors-served strip earns its 73px. Don't silently shrink the hero or the CTA
copy to make room — ask first, the same way this constraint was agreed.

## A caching trap when verifying changes in a live preview

This project has no build step, so nothing fingerprints any asset, and the local
dev server (Python's `http.server`) sends no `Cache-Control` header — only
`Last-Modified`. The browser's own heuristic-freshness caching can then serve a
**stale copy with zero network request**, not even a conditional GET, once that
timestamp is more than a few days old relative to now. This is **not limited to
CSS/JS** — it happens to the HTML documents themselves on a plain navigation, and
it is per browser-profile, not per tab: opening a fresh tab does not bypass it.

Two symptoms, same root cause:

- You edit a CSS rule, reload, and the page looks unchanged — but
  `fetch('assets/css/main.css', {cache:'reload'})` returns the new content.
- You edit an HTML file, `navigate()` to it, and a section you added or reordered
  is silently missing from the live DOM — but fetching the same URL directly
  returns the correct markup.

Fixes, both required (do the first for CSS/JS, the second for HTML):

```js
// CSS/JS: swap the <link> at runtime rather than relying on reload.
const old = document.querySelector('link[rel=stylesheet]');
const fresh = document.createElement('link');
fresh.rel = 'stylesheet';
fresh.href = 'assets/css/main.css?v=' + Date.now();
fresh.onload = () => old.remove();
document.head.appendChild(fresh);
```

```js
// HTML: append a cache-busting query string to the navigate() URL itself,
// e.g. navigate to 'about.html?nocache=' + Date.now() instead of 'about.html'.
// A unique query string is a URL the cache has never seen, so it cannot be
// served stale — this also works for the iframe-based sweep checks below.
```

Also wait for `document.fonts.ready` (plus a short settle delay) before measuring
any layout that depends on text — Instrument Sans/Serif load async, and a
measurement taken between the CSS swap and font load will report the fallback
font's metrics, not the real ones. And a `data-count-to` stat (the metrics block)
mid-animation will render a truncated intermediate value (`"ll+"` instead of
`"140+"`) for up to 1400ms after becoming visible — that's the count-up easing,
not a bug; wait it out before trusting what a counter shows.

None of this affects real visitors, who have no prior cached copy on first visit.
It's worth revisiting if the site ever moves behind a real web server: either set
an explicit short `Cache-Control` on the static assets, or adopt a `?v=` /
content-hash convention on the `<link>`/`<script>` tags (six files to update by
hand, same as any other site-wide asset change here).

## Navigation

Capabilities and Industries are mega-menu panels; Home, About and Insights are
plain links.

**Do not hand-edit the header in six files.** It is generated by
`tools/build-nav.py`, which rewrites everything between `<header class="site-header">`
and `<main id="main">` on every page. Change the `CAPS`, `ENGAGE` or `IND` tables at
the top of that script, then:

```bash
python tools/build-nav.py
```

Points worth knowing if you change it:

- Triggers are real `<button>`s carrying `aria-expanded` and `aria-controls`. Click
  is the primary interaction; hover (90 ms intent delay) is an accelerator on fine
  pointers only, so touch and keyboard users are never locked out.
- `Escape` is bound to `document`, not the header — a hover-opened panel leaves focus
  outside the header, and a header-bound listener would never see the key.
- `ArrowDown` on a trigger opens the panel and moves focus to its first item.
- Panels are `display:none` below `64rem`, and `open()` refuses to run there, so
  `aria-expanded` never claims something is open that isn't.
- The drawer carries the same content below `64rem` as native `<details>` groups —
  keyboard operable with no JS — and the group matching the current page starts open.
- The drawer is `inert` while closed, so its links are not reachable by tab.

Every panel link points at a real section id. `capabilities.html#engagement-models`,
`capabilities.html#practicalities` and `about.html#terms` exist only because the menu
references them — do not remove those ids without updating the nav tables.

## The three capabilities — this list is referenced in six places, not one

There used to be four: Failure & root-cause analysis, Formulation & materials
selection, Process & scale-up engineering, Reliability & qualification. It is now
**three**: DOE, SPC and raw-material substitution (formerly Formulation's content)
were folded into Process engineering & scale-up, since they're process-engineering
activities; Reliability & qualification was renamed and widened into **Advanced
characterization & materials testing** — qualification testing and analytical
characterization are treated as one discipline there, not two.

```
capabilities.html#failure-analysis   Failure & root-cause analysis
capabilities.html#scale-up           Process engineering & scale-up
capabilities.html#characterization   Advanced characterization & materials testing
```

Changing this list again means touching **all** of the following — missing one
leaves a stale link or a page that still claims four:

- `tools/build-nav.py`'s `CAPS` table, then re-run it (regenerates the mega-menu
  and mobile drawer on all six pages in one pass — see above).
- `capabilities.html`'s three `<article class="detail" id="...">` sections —
  the actual content (lede, typical problems, methods, deliverables).
- `index.html`'s three homepage teaser cards (`.grid--4` in the "kind of problem"
  section) — one-line versions of the same three, each linking to its anchor.
- The footer's "Capabilities" `<ul>` — **hand-duplicated on all six pages**,
  `build-nav.py` does not touch it. Find it by searching for
  `href="capabilities.html#failure-analysis"` across the repo.
- `contact.html`'s "What kind of help do you need?" checkbox fieldset.
- `index.html`'s `<title>`, meta description, `og:description`, and the JSON-LD
  `knowsAbout` array — these name-check the capabilities in prose, not just links.
- `capabilities.html`'s own `<title>`, meta description, `og:description`, and its
  page-head lede ("Three capabilities, deliberately narrow...").

None of this touches `industries.html` — industry pain-point copy there (e.g. "PFAS,
biocide and restricted-substance reformulation") describes what a sector struggles
with, independent of which capability handles it. Don't "fix" those mentions of
formulation-adjacent language; they're not stale, they're industry description.

## Things you will want to change

**All figures and quotes are placeholders.** Specifically:

- `index.html` — the four metrics (`140+`, `18 yrs`, `92%`) and both client quotes
- The hero response times (48 h / 10 days / 6–14 wks)
- `enquiries@greenchemx.com` throughout
- `https://greenchemx.com/` in the `canonical` and `og:url` tags on every page
- `insights.html` — eight article summaries, no article pages behind them yet

**The contact form does not submit anywhere.** It validates fully client-side, then
shows a confirmation telling the visitor to email instead. Wire `initForm()` in
`assets/js/main.js` to a real endpoint (Formspree, Netlify Forms, your own handler)
before launch.

## Type and colour decisions

**Body is Instrument Sans, not Inter.** Same foundry as Instrument Serif, so the
pairing is a system rather than a coincidence — and Inter is the single most
common tell of a templated site. Don't swap it back for convenience.

**The six sector colours are deliberately low-chroma.** Seen together in the
industries grid they must read as one tonal family, not a rainbow; full saturation
is a hover reward (`filter: saturate(1.85)` on `.industry__figure`), not the resting
state. If you brighten the `--sig-*` tokens you lose the restraint and, in light
mode, the AA margin on the 10px tag chips.

**Card ordinals are ornament.** `.card__index` is set as an oversized italic serif
figure in the corner at 14% opacity and is `aria-hidden` — the heading carries the
meaning. It is intentionally exempt from contrast checks.

**Dark surfaces carry a film grain** (`--grain`, an inline SVG turbulence at under
4%). It stops large flat fields reading as flat digital black. It is composited as
an extra `background-image` layer rather than a pseudo-element, to avoid stacking
conflicts with the hero scrim.

## The hero photograph

`assets/img/hero-molecule.webp` (1600×873, 27 KB) sits behind the hero at
`z-index: -3`, under the animated lattice canvas. It is decorative — `alt=""` and
`aria-hidden="true"`, because the `h1` carries the meaning.

Three things about it are load-bearing:

- **The scrim is calibrated, not eyeballed.** The source render peaks at luminance
  0.74 on specular highlights. `.hero::after` holds ≥0.92 coverage across the text
  side because at the previous 0.86 the 18px lede measured 4.39:1 — under AA. Don't
  lighten those stops without re-measuring.
- **`.hero__aside` is 0.92 opaque, not 0.55.** Over a flat colour the glass was fine;
  over a photograph, a highlight behind an 11px label drops it to ~4.1:1. The
  backdrop blur is what still makes it read as glass.
- **`.hero__photo` carries a `transform: scale(1.22) translate(6%, 2%)`.** That is
  cropping a generator watermark out of the lower-right corner of the source.
  Re-crop the asset properly and remove the transform.

The canvas opacity dropped from 0.85 to 0.30 — the lattice and the molecule are the
same visual language, and at full strength they compete rather than layer.

**Re-encoding without an image toolchain.** There is no ImageMagick, ffmpeg or
Pillow on this machine (and `convert.exe` on Windows is the filesystem converter,
not ImageMagick — do not call it). The WebP was produced by having Chromium encode
it via canvas and POSTing the result to `tools/asset-receiver.py`, a localhost-only
dev helper that base64-decodes into `assets/img/`. Start it only when you need it,
stop it after, and never deploy it:

```bash
python tools/asset-receiver.py 4322
```

The original 5.5 MB PNG was deleted once the 27 KB WebP was verified (RIFF header,
declared payload length matching actual bytes).

## Rejected assets

`Gemini_Generated_Image_pvbe78pvbe78pvbe.png` (the chalkboard lab scene) is **not
used, deliberately.** Its text does not survive a technical reader: "ANALYSIS" is
duplicated on the monitor, the green formula reads CH₃–C–CH₆ (carbon cannot take six
hydrogens), "Green Metrics" is a label with no value, the monitor body copy is
illegible pseudo-text, and it pairs a lithium cobalt oxide cathode with "Cycle Life:
Excellent" — LCO is the chemistry known for *limited* cycle life. On a site whose
core claim is "every claim traced to a specific measurement", invented chemistry in
the hero argues against the copy. If you want that composition, regenerate it with
no legible text.

## The artwork

The eight SVGs in `assets/img/` are rendered as **CSS masks**, not images:

```html
<span class="art art--batteries" role="img" aria-label="..."></span>
```

The SVG supplies the shape and opacity; the theme supplies the colour, via the
`--sector` custom property on the parent figure. This is why the illustrations
recolour correctly in dark mode and per sector.

A relative `url()` inside a custom property resolves against the *stylesheet* that
consumes it, not the element that declares it. That is why the paths live in
`main.css` as `.art--*` classes rather than inline on each element.

**To swap in photographs**, replace the `<span class="art art--x">` with a plain
`<img>` inside the same figure element:

```html
<div class="industry__figure">
  <img src="assets/img/battery-line.jpg" alt="..." loading="lazy" width="1600" height="1000">
</div>
```

The figure already sets `aspect-ratio`, `object-fit: cover` and the hover scale, so
no CSS changes are needed. Keep `width`/`height` on the `<img>` to avoid layout shift.

Do not source these from Pinterest — pinimg.com blocks hotlinking, so the images
would break for visitors, and the pins are third-party copyrighted work. Buy a
licence (Getty, Adobe Stock) or commission photography.

## Verified

Checked in-browser at 375 / 768 / 1024 / 1440 px, in both themes:

- No horizontal overflow on any page at any breakpoint
- WCAG AA contrast (4.5:1 body, 3:1 large) passes on all six pages, light and dark
- Sequential heading hierarchy, one `h1` per page, skip links, labelled controls
- Form: blocks empty submit, validates on blur, errors beside each field with
  `aria-live`, focus moves to the first invalid field
- `prefers-reduced-motion` disables the hero animation, scroll reveals and counters
- Content is never hidden when JavaScript is unavailable (reveals are gated on `.has-js`)
