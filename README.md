# GreenChemX website

Static site. No build step, no dependencies, no framework. Every path is relative,
so open `index.html` directly or serve the folder:

```bash
python -m http.server 4321
```

## Pages

| File | Purpose |
| --- | --- |
| `index.html` | Home: hero, capabilities (3), industries (4), reading and reference, closing band |
| `industries.html` | The four industries: example questions and standards |
| `capabilities.html` | The three capabilities: questions, methods, deliverables; working arrangements |
| `about.html` | Lead, specialists and laboratories, profile, principles |
| `contact.html` | Enquiry form (Web3Forms) and what happens next |
| `insights.html` | Market Insight index; also the template the publisher uses for article pages |

Article pages (`insight-*.html`), `case-studies.html` and `case-study-*.html` are generated
by the HQ publisher (`tools/publish.py` in GreenChemX-HQ). It copies everything outside
`<main id="main">…</main>` from `insights.html`, and inserts cards after
`<div class="article-list" data-reveal>`. Keep both in `insights.html`.

## Shared header, drawer and footer

`tools/build-nav.py` writes the header, the mobile drawer and the footer into every page,
plus the one-line case-study links on Home and Industries (`<!-- cs-slot:… -->`). Edit the
menu there, never by hand, then run:

```bash
python tools/build-nav.py
```

"Case Studies" appears in the menu and footer only when `case-studies.html` exists. The
publisher runs build-nav when it creates the first case study and accepts only added lines
that contain `case-studies.html`, so each conditional piece must stay on one line.

## Design

Direction A, "calm dark" (approved mockup). Tokens are at the top of `assets/css/main.css`.
Display face: Iowan Old Style / Palatino (headings only); body: Segoe UI / system-ui.
`[CONFIRM: …]` and `[MAJID: …]` review markers are shown as `.confirm-tag` and must be
resolved or removed before launch.

## Motion

`assets/js/main.js` adds scroll reveals (`data-reveal`, `data-stagger`) with
IntersectionObserver. Elements are hidden only when `<html>` has the `js` class (set inline
in each page head) and the reader has not asked for reduced motion. Only opacity and
transform animate.

## Responsive

Checked at 360, 390, 414, 768, 1024, 1280 and 1440 px. The full menu shows from 1280 px;
below that the "Menu" button opens a drawer (modal dialog, focus trapped, Escape closes).
