# Regenerates the shared header, mobile drawer and footer on every page, and the
# case-study links on Home and Industries. The markup is duplicated by design
# (no build step), so it comes from one source here rather than seven hand edits.
#
# The publisher (HQ tools/publish.py) runs this script when it creates the first
# case study, then checks that the only lines it changed on existing pages are
# ADDED lines containing "case-studies.html". So every piece that depends on the
# case studies must be exactly one line, and must mention case-studies.html.
#
# Run: python tools/build-nav.py   (from anywhere)

import glob, io, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAS_CASES = os.path.exists(os.path.join(ROOT, "case-studies.html"))
DRONE = "case-study-drone-bond-xps.html"
HAS_DRONE = HAS_CASES and os.path.exists(os.path.join(ROOT, DRONE))

DB_URL = "https://data.greenchemx.com/"
NEWTAB = '<span class="sr-only"> (opens in a new tab)</span>'

INDUSTRIES = [
    ("industries.html#batteries",  "Batteries &amp; energy storage",     "Capacity fade, gas, coatings, safety"),
    ("industries.html#chemicals",  "Specialty chemicals",                "Impurities, crystal form, stability"),
    ("industries.html#adhesives",  "Adhesives, sealants &amp; coatings", "Surfaces, cure, durability"),
    ("industries.html#composites", "Composites",                         "Porosity, cure, joints"),
]
CAPABILITIES = [
    ("capabilities.html#root-cause",       "Root-cause analysis",                      "Identify possible mechanisms, then test them"),
    ("capabilities.html#characterisation", "Materials characterisation &amp; testing", "Identify the material and assess how it may age"),
    ("capabilities.html#ip-support",       "IP support &amp; expert witness",          "Technical evidence for patents and disputes"),
]

MARK = ('<svg class="brand__mark" viewBox="0 0 32 32" fill="none" aria-hidden="true">'
        '<path d="M16 3 28 10v14L16 31 4 24V10z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>'
        '<path d="M16 3v10M28 10l-12 7M4 10l12 7M16 17v14" stroke="currentColor" stroke-width="1.1" stroke-opacity=".45"/>'
        '<circle cx="16" cy="17" r="3.4" fill="currentColor"/></svg>')
NAME = '<span class="brand__name">GreenChem<em>X</em></span>'
CHEV = ('<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>')


def cur(page, target):
    return ' aria-current="page"' if page == target else ""


def dropdown(page, key, href, label, rows):
    s  = '        <li class="nav__item nav__item--sub">\n'
    s += '          <a class="nav__link" href="%s"%s>%s</a>\n' % (href, cur(page, href), label)
    s += ('          <button class="nav__sub-toggle" type="button" aria-expanded="false" aria-controls="menu-%s">'
          '<span class="sr-only">Show %s pages</span>%s</button>\n' % (key, label, CHEV))
    s += '          <ul class="nav__menu" id="menu-%s" hidden>\n' % key
    for h, t, d in rows:
        s += '            <li><a href="%s"><b>%s</b><span>%s</span></a></li>\n' % (h, t, d)
    s += '          </ul>\n        </li>\n'
    return s


# Resources dropdown: (href, title, description, indent level, only-with-case-studies)
RESOURCES = [
    ("case-studies.html",            "Case Studies",                   "Investigations written up in full", 0, True),
    ("insights.html",                "Market Insight",                 "Materials and chemicals markets",   0, False),
    ("news.html",                    "Daily News",                     "Short summaries, each weekday",     0, False),
    ("technical-notes.html",         "Technical Notes",                "Two series of notes",               0, False),
    ("library-notes.html",           "Library Notes",                  "Concepts from reference books",     1, False),
    ("technology-developments.html", "Latest Technology Developments", "Weekly publications and patents",   1, False),
]


def section(page):
    """The Resources entry a page belongs to (index or item page), or None."""
    if page.startswith("case-stud"):
        return "case-studies.html"
    if page == "insights.html" or page.startswith("insight-"):
        return "insights.html"
    if page == "news.html" or page.startswith("news-"):
        return "news.html"
    if page.startswith("library-note"):
        return "library-notes.html"
    if page == "technology-developments.html" or page.startswith("tech-developments-"):
        return "technology-developments.html"
    if page == "technical-notes.html":
        return "technical-notes.html"
    return None


def res_cur(page, href):
    sec = section(page)
    if page == href:
        return ' aria-current="page"'
    if sec == href or (href == "technical-notes.html" and sec in ("library-notes.html", "technology-developments.html")):
        return ' aria-current="true"'
    return ""


def resources_menu(page):
    open_cls = " is-current" if section(page) else ""
    s  = '        <li class="nav__item nav__item--sub">\n'
    s += ('          <button class="nav__link nav__sub-toggle nav__sub-toggle--label%s" type="button" aria-expanded="false" '
          'aria-controls="menu-resources">Resources %s</button>\n' % (open_cls, CHEV))
    s += '          <ul class="nav__menu nav__menu--resources" id="menu-resources" hidden>\n'
    for href, t, d, lvl, cond in RESOURCES:
        if cond and not HAS_CASES:
            continue
        cls = ' class="nav__menu-sub"' if lvl else ""
        s += '            <li%s><a href="%s"%s><b>%s</b><span>%s</span></a></li>\n' % (cls, href, res_cur(page, href), t, d)
    s += ('            <li><a href="%s" target="_blank" rel="noopener"><b class="ext">Chemical Database%s</b>'
          '<span>Free, searchable chemical data</span></a></li>\n' % (DB_URL, NEWTAB))
    s += '          </ul>\n        </li>\n'
    return s


def header(page):
    h  = '<header class="site-header">\n'
    h += '  <div class="container">\n'
    h += '    <nav class="nav" aria-label="Main">\n'
    h += '      <a class="brand" href="index.html">%s%s</a>\n' % (MARK, NAME)
    h += '      <ul class="nav__links">\n'
    h += '        <li><a class="nav__link" href="index.html"%s>Home</a></li>\n' % cur(page, "index.html")
    h += dropdown(page, "industries", "industries.html", "Industries", INDUSTRIES)
    h += dropdown(page, "capabilities", "capabilities.html", "Capabilities", CAPABILITIES)
    h += resources_menu(page)
    h += '        <li><a class="nav__link" href="about.html"%s>About</a></li>\n' % cur(page, "about.html")
    h += '      </ul>\n'
    h += '      <div class="nav__actions">\n'
    h += '        <a class="btn btn--primary nav__cta" href="contact.html"%s>Start an enquiry</a>\n' % cur(page, "contact.html")
    h += ('        <button class="nav__toggle" type="button" data-nav-open aria-expanded="false" aria-controls="mobile-nav">'
          '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
          'stroke-linecap="round" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg>Menu</button>\n')
    h += '      </div>\n'
    h += '    </nav>\n'
    h += '  </div>\n'
    h += '</header>\n\n'

    # ------------------------------------------------------------- drawer
    d  = '<div class="drawer-backdrop" hidden></div>\n'
    d += '<div class="mobile-nav" id="mobile-nav" role="dialog" aria-modal="true" aria-label="Menu" hidden>\n'
    d += '  <div class="mobile-nav__head">\n'
    d += '    <a class="brand" href="index.html">%s%s</a>\n' % (MARK, NAME)
    d += ('    <button class="mobile-nav__close" type="button" data-nav-close><span class="sr-only">Close menu</span>'
          '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
          'stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></button>\n')
    d += '  </div>\n'
    d += '  <nav class="mobile-nav__body" aria-label="Mobile">\n'
    d += '    <ul class="mobile-nav__list">\n'
    d += '      <li><a class="mobile-nav__link" href="index.html"%s>Home</a></li>\n' % cur(page, "index.html")
    for href, label, rows in (("industries.html", "Industries", INDUSTRIES),
                              ("capabilities.html", "Capabilities", CAPABILITIES)):
        d += '      <li>\n'
        d += '        <a class="mobile-nav__link" href="%s"%s>%s</a>\n' % (href, cur(page, href), label)
        d += '        <ul class="mobile-nav__sub">\n'
        for h2, t, _ in rows:
            d += '          <li><a href="%s">%s</a></li>\n' % (h2, t)
        d += '        </ul>\n'
        d += '      </li>\n'
    d += '      <li>\n'
    d += '        <p class="mobile-nav__link mobile-nav__label%s" id="mnav-resources">Resources</p>\n' % (" is-current" if section(page) else "")
    d += '        <ul class="mobile-nav__sub" aria-labelledby="mnav-resources">\n'
    for href, t, _, lvl, cond in RESOURCES:
        if cond and not HAS_CASES:
            continue
        cls = ' class="mobile-nav__deep"' if lvl else ""
        d += '          <li%s><a href="%s"%s>%s</a></li>\n' % (cls, href, res_cur(page, href), t)
    d += ('          <li><a class="ext" href="%s" target="_blank" rel="noopener">Chemical Database%s</a></li>\n'
          % (DB_URL, NEWTAB))
    d += '        </ul>\n'
    d += '      </li>\n'
    d += '      <li><a class="mobile-nav__link" href="about.html"%s>About</a></li>\n' % cur(page, "about.html")
    d += '    </ul>\n'
    d += '    <a class="btn btn--primary btn--lg" href="contact.html">Start an enquiry</a>\n'
    d += '  </nav>\n'
    d += '</div>\n\n'
    return h + d


def footer():
    f  = '<footer class="site-footer">\n'
    f += '  <div class="container">\n'
    f += '    <div class="footer__grid">\n'
    f += '      <div class="footer__about">\n'
    f += '        <a class="brand" href="index.html">%s%s</a>\n' % (MARK, NAME)
    f += '        <p>Materials engineering consultancy led by Majid Sharifi. Investigation, evidence and decisions on materials.</p>\n'
    f += '        <p><a class="link" href="mailto:info@greenchemx.com">info@greenchemx.com</a></p>\n'
    f += '      </div>\n'
    f += '      <div class="footer__col">\n'
    f += '        <h2>Capabilities</h2>\n'
    f += '        <ul>\n'
    for h, t, _ in CAPABILITIES:
        f += '          <li><a href="%s">%s</a></li>\n' % (h, t)
    f += '        </ul>\n'
    f += '      </div>\n'
    f += '      <div class="footer__col">\n'
    f += '        <h2>Industries</h2>\n'
    f += '        <ul>\n'
    for h, t, _ in INDUSTRIES:
        f += '          <li><a href="%s">%s</a></li>\n' % (h, t)
    f += '        </ul>\n'
    f += '      </div>\n'
    f += '      <div class="footer__col">\n'
    f += '        <h2>Resources</h2>\n'
    f += '        <ul>\n'
    if HAS_CASES:
        f += '          <li><a href="case-studies.html">Case Studies</a></li>\n'
    f += '          <li><a href="insights.html">Market Insight</a></li>\n'
    f += '          <li><a href="news.html">Daily News</a></li>\n'
    f += '          <li><a href="technical-notes.html">Technical Notes</a></li>\n'
    f += '          <li><a class="ext" href="%s" target="_blank" rel="noopener">Chemical Database%s</a></li>\n' % (DB_URL, NEWTAB)
    f += '        </ul>\n'
    f += '      </div>\n'
    f += '      <div class="footer__col">\n'
    f += '        <h2>GreenChemX</h2>\n'
    f += '        <ul>\n'
    f += '          <li><a href="about.html">About</a></li>\n'
    f += '          <li><a href="contact.html">Contact</a></li>\n'
    f += '        </ul>\n'
    f += '      </div>\n'
    f += '    </div>\n'
    f += '    <div class="footer__bottom">\n'
    f += '      <span>&copy; <span data-year>2026</span> GreenChemX. All rights reserved.</span>\n'
    f += ('      <span>Confidential enquiries. Mutual NDA available before any technical discussion. '
          '<span class="confirm-tag">CONFIRM: NDA</span></span>\n')
    f += '      <span>Privacy notice <span class="confirm-tag">CONFIRM: enquiry-data handling and privacy notice</span></span>\n'
    f += '    </div>\n'
    f += '  </div>\n'
    f += '</footer>'
    return f


# One-line case-study links, shown once the drone case study is live. Each line
# names case-studies.html (in a comment) so the publisher's menu check accepts it.
NOTE = '<!-- shown by tools/build-nav.py once case-studies.html and %s exist -->' % DRONE
SLOTS = {
    "home": ('<li><a class="tile" href="%s"><h3>Case study</h3><p>Drone bonded joints: how surface analysis narrowed down '
             'the most likely cause of adhesive separation in carbon-fibre joints.</p><span class="more">Read the case study</span></a></li> %s'
             % (DRONE, NOTE)),
    "industries": '<a class="more" href="%s">Read the drone bonded joints case study</a> %s' % (DRONE, NOTE),
}
SLOT_RE = re.compile(r'([ \t]*)<!-- cs-slot:(\w+) -->\n(?:.*\n)??([ \t]*<!-- /cs-slot -->)')


def fill_slots(s):
    def rep(m):
        indent, key, end = m.group(1), m.group(2), m.group(3)
        body = (indent + SLOTS[key] + "\n") if HAS_DRONE else ""
        return "%s<!-- cs-slot:%s -->\n%s%s" % (indent, key, body, end)
    return SLOT_RE.sub(rep, s)


HEAD_RE = re.compile(r'<header class="site-header".*?(?=<main id="main">)', re.S)
FOOT_RE = re.compile(r'<footer class="site-footer".*?</footer>', re.S)

pages = ["index.html", "industries.html", "capabilities.html", "about.html", "insights.html", "contact.html",
         "news.html", "technical-notes.html", "library-notes.html", "technology-developments.html"]
pages = [p for p in pages if os.path.exists(os.path.join(ROOT, p))]
pages += sorted(os.path.basename(f) for f in glob.glob(os.path.join(ROOT, "case-stud*.html")))
for pat in ("insight-*.html", "news-*.html", "library-note-*.html", "tech-developments-*.html"):
    pages += sorted(os.path.basename(f) for f in glob.glob(os.path.join(ROOT, pat)))

for p in pages:
    path = os.path.join(ROOT, p)
    s = io.open(path, encoding="utf-8").read()   # universal newlines
    if not HEAD_RE.search(s) or not FOOT_RE.search(s):
        print("NO MATCH", p)
        continue
    s2 = HEAD_RE.sub(lambda m: header(p), s, count=1)
    s2 = FOOT_RE.sub(lambda m: footer(), s2, count=1)
    s2 = fill_slots(s2)
    if s2 != s:
        io.open(path, "w", encoding="utf-8", newline="\n").write(s2)
    print("ok", p, len(s), "->", len(s2))
