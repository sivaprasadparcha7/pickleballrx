#!/usr/bin/env python3
"""Builds the PickleballRx static site.

Usage:  python3 build.py            (writes into ./site next to this file)

Edit data/paddles.json to add or change paddles, then run this and zip site/.
Edit VIDEOS, LAB and CODES below for the Videos, Paddle lab and Discount codes pages.
"""
import json, os, html, re

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "site")
DATA = json.load(open(os.path.join(ROOT, "data", "paddles.json")))
PADDLES = DATA["paddles"]
HAS_REAL = any(not p.get("placeholder") for p in PADDLES)  # Compare only runs on full reviews
LABS = json.load(open(os.path.join(ROOT, "data", "labs.json")))
SPECS = json.load(open(os.path.join(ROOT, "data", "specs.json")))["paddles"]
VIB = json.load(open(os.path.join(ROOT, "data", "vibration.json")))
XRAY = json.load(open(os.path.join(ROOT, "data", "xray.json")))["paddles"]

YOUTUBE = "https://www.youtube.com/@picklebrx"
INSTAGRAM = "https://www.instagram.com/picklebrx/"

# YouTube videos for the Videos page. id = the part after watch?v=
VIDEOS = [
    # dict(id="XXXXXXXXXXX", title="Paddle name review", paddle="slug-of-paddle"),
]

# Lab images: put files in site/assets/lab/ and list them here.
LAB = {
    "xray": [],   # dict(src="assets/lab/name.jpg", paddle="Paddle name", caption="What it shows")
    "micro": [],
    "other": [],
}

# Discount codes. Leave empty until you have real codes from brands.
CODES = [  # confirmed by Siva 2026-11-17
    dict(brand="Arronax", code="PBRX", offer="15% off", url="https://arronaxpickleball.com/"),
    dict(brand="Bread & Butter", code="PBRX", offer="10% off", url="https://www.bnbpickleball.com/"),  # Siva 2026-12-28; pays commission
    dict(brand="Evolv", code="PBRX", offer="15% off", url="https://evolvpickleball.com/"),
    dict(brand="Holbrook", code="PBRX", offer="15% off", url="https://holbrookpickleball.com/"),
    dict(brand="Luzz", code="PBRX", offer="15% off", url="https://luzzpickleball.com/"),
    dict(brand="RPM", code="PBRX", offer="15% off", url="https://rpmpb.com/"),
    dict(brand="MARK", code="PBRX", offer="10% off", url="https://markpickleball.com/"),
    dict(brand="Pakle", code="PBRX", offer="10% off", url="https://paklepickleball.com/"),
    dict(brand="Speedup", code="PBRX", offer="10% off", url="https://speeduppickle.com/"),
    dict(brand="Grit", code="PBRX", offer="10% off", url="https://www.grit-shop.com/", no_disc=True),
    dict(brand="Pickle Poppers", code="PBRX", offer="10% off", url="https://www.pickle-poppers.com/", no_disc=True),  # Siva 2026-11-19
    dict(brand="Mehau", code="PBRX", offer="15% off", url="https://mehaupickleball.com/", via="Fermiha"),  # Siva 2026-11-22
    dict(brand="Gearbox", code="PBRX", offer="10% off", url="https://gearboxsports.com/"),  # Siva 2026-11-24; pays commission (Siva 2026-11-25)
    # Siva 2026-11-28: both pay commission. 15% is Siva's best recollection, not yet verified at checkout.
    dict(brand="Honolulu", code="PBRX", offer="15% off", url="https://808pickle.com/", unverified=True),
    dict(brand="PACT", code="PBRX", offer="15% off", url="https://pactpaddles.com/", unverified=True),
    # Both tested in the stores' carts 2026-12-25. note = optional small print.
    dict(brand="FLiK", code="PBRX", offer="10% off non-sale items", url="https://flikpickleball.com/", no_disc=True, note="FLiK's paddles are on sale as of Dec 25, so the sale price applies instead."),
    dict(brand="Witness", code="PBRX", offer="$35 off the Rival", url="https://witnesspickleball.com/", no_disc=True, note="The $239 Rival comes to $204."),
]



# Paddle names whose photo is filed under a shorter slug.
PHOTO_ALIAS = {"spartus-p1-with-permagrit": "spartus-p1"}


def product_photo(slug):
    """Brand product photo supplied by Siva, keyed by X-ray slug (assets/paddles/product/<slug>.jpg)."""
    slug = PHOTO_ALIAS.get(slug, slug)
    rel = f"assets/paddles/product/{slug}.jpg"
    return rel if slug and os.path.exists(os.path.join(OUT, rel)) else ""


# Product photos keyed by the paddle name used in the lab data.
NAME_PHOTO = {"Gearbox Pressure XE": "gearbox-pressure-x-8e", "Gearbox Pressure X 8E": "gearbox-pressure-x-8e", "Gearbox Pressure X M": "gearbox-pressure-xm", "RPM Friction Pro V2": "rpm-v2", "Evolv Origin (CarbonSkyn)": "evolv-origin", "Luzz Cannon XPP": "luzz-cannon-xpp",
              "Grit E2CF": "grit-e2-cf", "Grit Pickleball E2CF": "grit-e2-cf", "RPM Q2 (16mm)": "rpm-q2", "Grit E1 CW": "grit-e1-cw", "Grit E1 TW": "grit-e1-tw",
              "Holbrook Fuze": "holbrook-fuze", "Holbrook Fuze VantaGrit": "holbrook-fuze", "Mark Unmarked 2026": "mark-unmarked-2026",
              "MARK unMARKed 2026": "mark-unmarked-2026", "Luzz Inferno M2": "luzz-inferno-2", "Luzz Inferno2": "luzz-inferno-2",
              "CPX Hyper+": "cpx-hyper-plus", "E6 Ignis": "e6-ignis",
              "RPM Jade": "rpm-jade", "Mehau S5": "mehau-s5", "Proton Project Coyote": "proton-project-coyote",
              "VANWIN Alpha Control": "vanwin-alpha-control", "Luzz Glider 2026": "luzz-glider-2026",
              "Selkirk LABS Project Boomstik": "selkirk-labs-project-boomstik", "Zcebra Gazelle": "zcebra-gazelle",
              "Diadem Edge BluCore": "diadem-edge-blucore-pro-14"}
# Extra colorways shown on a paddle's own page (assets/paddles/product/<slug>-<color>.jpg).
COLORWAYS = {"grit-e2-cf": [("", "Green, Launch Edition"), ("pink", "Pink"), ("white", "White")]}


LINKS = {  # X-ray slug -> (grit collection name, spin table name)
    "11six24-hurache-jelly-bean-2": (None, "Jelly Bean Hurache 2"),
    "crush-covert": ("Crush Covert", None), "cpx-hyper-plus": ("CPX Hyper+", None), "e6-ignis": ("E6 Ignis", None),
    "evolv-origin": ("Evolv", "Evolv Origin"), "friday-aura-pro-tour": ("Friday Aura Pro Tour (beta)", "Friday Aura Pro Tour (Beta)"),
    "gearbox-pressure-x-8e": ("Gearbox Pressure X 8E", "Gearbox Pressure XE"), "gearbox-pressure-xm": (None, "Gearbox Pressure X M"),
    "grit-e2-cf": ("Grit Pickleball E2CF", "Grit E2CF"), "holbrook-fuze": ("Holbrook Fuze VantaGrit", "Holbrook Fuze"),
    "honolulu-j6cr": ("Honolulu J6CR", "Honolulu J6CR"), "luzz-inferno-2": ("Luzz Inferno2", None),
    "pickle-poppers-pop-n-treasure": ("Pickle Poppers Pop n Treasure", None), "pickle-poppers-pop-n-rush": ("Pickle Poppers Pop N Rush", "Pop N Rush"),
    "pact-teflon": ("PACT Teflon Evolve", None), "rpm-jade": ("RPM Jade", "RPM Jade"), "rpm-q2": ("RPM Q2 (16mm)", None), "mark-unmarked-2026": ("MARK unMARKed 2026", "Mark Unmarked 2026"),
    "zcebra-gazelle": ("Zcebra Gazelle", "Zcebra Gazelle"),
    "luzz-cannon-xpp": ("Luzz Cannon XPP M1", "Luzz Cannon XPP"), "luzz-glider-2026": ("Luzz Glider 2026", None),
    "mehau-e5": ("Mehau E5", None), "mehau-s5": ("Mehau S5", None), "sypik-triton-5": ("Sypik Triton 5", None),
    "vanwin-alpha-control": ("VANWIN Alpha Control", None), "proton-project-coyote": ("Proton Project Coyote", None), "spartus-spitfire": ("Spartus Spitfire", "Spartus Spitfire"),
    "arronax-boost-1": ("Arronax Boost-1", "Arronax Boost"), "selkirk-labs-project-boomstik": ("Selkirk LABS Project Boomstik", None),
    "speedup-tide": ("Speed Up Tide", "Speed Up Tide"), "vanwin-alpha-power": ("VANWIN Alpha Power", None), "mehau-e4": ("Mehau E4", None),
    "gearbox-gbx-power-v2": ("Gearbox GBX Power", None), "slapp-sho-x-hybrid": ("Slapp Sho", None),
    "engage-axiom-elongated": ("Engage Axiom", None), "luzz-inferno-2-m3": ("Luzz Inferno2 M3", None),
    "luzz-glider-m1": ("Luzz Glider M1 Gen 3", None), "mehau-s6": ("Mehau S6", None),
}


import hashlib
def _asset_ver():
    h = hashlib.md5()
    for f in ("style.css", "app.js", "rx.js", "logo.svg", "logo-white.svg"):
        fp = os.path.join(OUT, "assets", f)
        if os.path.exists(fp): h.update(open(fp, "rb").read())
    return h.hexdigest()[:8]
ASSET_V = _asset_ver()  # cache-busting query string so browsers fetch new CSS/JS/logo after each change


def code_box(brand, depth=0):
    c = next((c for c in CODES if c["brand"].lower() == brand.lower() and c["code"]), None)
    if not c:
        return ""
    r = "../" * depth
    return (f'<div class="deal" style="text-align:left;margin:18px 0"><strong>Get {e(c["offer"])} at {e(c["brand"])}</strong> with code'
            f'<code style="display:inline-block;margin:0 6px">{e(c["code"])}</code>{f"(via {e(c['via'])}) " if c.get("via") else ""}{f'<a href="{e(c["url"])}" rel="sponsored noopener">Shop {e(c["brand"])} &rarr;</a>' if c["url"] else ""}'
            + (f'<div style="font-size:.9rem;margin-top:4px">{e(c["note"])}</div>' if c.get("note") else "")
            + f'<div class="muted" style="font-size:.82rem;margin-top:4px">{"Brands have no input into our results." if c.get("no_disc") else "We earn a commission on code purchases. It never changes our results."} <a href="{r}disclaimers.html">Disclaimers</a></div></div>')


def code_page(brand):
    """Page for one brand's code: its own page when we have X-rayed the brand, otherwise the full list."""
    if any(c["brand"].lower() == brand.lower() and not c.get("unverified") for c in CODES) and any(x["brand"].lower() == brand.lower() for x in XRAY):
        return re.sub(r"[^a-z0-9]+", "-", brand.lower()).strip("-") + "-discount-code.html"
    return "codes.html"

STYLES = [
    ("power", "Power", "Drives, put-aways, pop"),
    ("spin", "Spin", "Grit and dwell for heavy topspin"),
    ("control", "Control", "Soft hands at the kitchen"),
    ("all-court", "All-court", "A bit of everything"),
    ("beginner", "Beginner", "Forgiving and affordable"),
]

e = html.escape


def overall(p):
    return round((p["power"] + p["spin"] + p["control"] + p["forgiveness"]) / 4, 1)


SITE_URL = "https://pickleballrx.org"
SITE_NAME = "Pickleball Rx"
TAGLINE = "The Wikipedia of Pickleball Paddles. X-rays, Ratings, and Honest Reviews"
SITE_DESC = TAGLINE + ". Pickleball paddle reviews backed by X-ray, microscope, spin and swing weight tests."
OG_IMAGE = "assets/og-image.jpg"  # 1200x630 share card
SITEMAP = []  # filled by write() with every indexable page
SITEMAP_IMAGES = {}  # page path -> [absolute image URLs] for the image sitemap (X-rays)
# Search engine verification. Paste only the content="..." value Google / Bing give you for the
# "HTML tag" method, e.g. GOOGLE_SITE_VERIFICATION = "abc123". Leave "" when verifying by DNS instead.
GOOGLE_SITE_VERIFICATION = ""
BING_SITE_VERIFICATION = ""
# Visitor counter: the site code from goatcounter.com (free, no cookies). "" = counter off.
GOATCOUNTER_CODE = "pickleballrx"
# IndexNow key: proves to Bing and other search engines that page-change notices come from this site. Meant to be public.
INDEXNOW_KEY = "17038352f9e797e0e3e831d37ea1a545"


def _abs(src):
    """Absolute URL for an asset path like '../assets/x.jpg' or 'assets/x.jpg'."""
    if src.startswith("http"):
        return src
    while src.startswith("../"):
        src = src[3:]
    return f"{SITE_URL}/{src.lstrip('/')}"


def _ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"


def page(title, body, depth=0, current="", desc=SITE_DESC, image=None, image_alt=None, schema=None, noindex=False, og_type="website", crumbs=None, root=None):
    r = "../" * depth if root is None else root
    img = _abs(image or OG_IMAGE)
    img_alt = image_alt or ("Pickleball Rx: " + TAGLINE)
    img_dims = '' if image else '\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">'
    graph = [{"@type": "WebPage", "@id": "__PAGE_URL__#webpage", "url": "__PAGE_URL__", "name": title, "description": desc,
              "isPartOf": {"@id": f"{SITE_URL}/#website"}, "publisher": {"@id": f"{SITE_URL}/#organization"},
              "primaryImageOfPage": {"@type": "ImageObject", "url": img}, "inLanguage": "en"}]
    if crumbs:  # [(name, path-from-root or None for this page)]
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": (f"{SITE_URL}/{u}" if u is not None else "__PAGE_URL__")}
            for i, (n, u) in enumerate([("Home", "")] + crumbs)]})
        graph[0]["breadcrumb"] = {"@id": "__PAGE_URL__#breadcrumb"}
        graph[-1]["@id"] = "__PAGE_URL__#breadcrumb"
    graph += schema or []
    seo = f'''<link rel="canonical" href="__PAGE_URL__">
{'<meta name="robots" content="noindex, follow">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'}
{f'<meta name="google-site-verification" content="{e(GOOGLE_SITE_VERIFICATION)}">' + chr(10) if GOOGLE_SITE_VERIFICATION and depth == 0 else ""}{f'<meta name="msvalidate.01" content="{e(BING_SITE_VERIFICATION)}">' + chr(10) if BING_SITE_VERIFICATION and depth == 0 else ""}<meta name="theme-color" content="#112240">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:locale" content="en_US">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="__PAGE_URL__">
<meta property="og:image" content="{e(img)}">{img_dims}
<meta property="og:image:alt" content="{e(img_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{e(img)}">
<meta name="twitter:image:alt" content="{e(img_alt)}">
{_ld({"@context": "https://schema.org", "@graph": graph})}'''

    def nav(href, label, key, cls=""):
        cur = ' aria-current="page"' if key == current else ""
        c = f' class="{cls}"' if cls else ""
        return f'<a href="{r}{href}"{cur}{c}>{label}</a>'

    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{seo}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="{r}assets/style.css?v={ASSET_V}">
<link rel="icon" href="{r}assets/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="{r}assets/apple-touch-icon.png">
</head>
<body>
<header class="site-header"><div class="wrap">
  <a class="logo" href="/"><img src="{r}assets/logo-white.svg?v={ASSET_V}" alt="Pickleball Rx" width="149" height="58"></a>
  <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Menu"><span></span><span></span><span></span></button>
  <nav class="nav" id="site-nav" aria-label="Main">
    {nav("paddles.html", "Paddle database", "paddles")}
    {nav("best.html", "Top picks", "best")}
    {nav("pros.html", "Pro paddles", "pros")}
    {nav("compare.html", "Compare", "compare") if HAS_REAL else ""}
    {nav("lab.html", "X-Ray Rx", "lab")}
    {nav("grit.html", "Grit Lab", "grit")}
    {nav("spin.html", "Spin Lab", "spin")}
    {nav("specs.html", "Spec Lab", "specs")}
    {nav("arm-score.html", "Arm Score", "arm")}
    {nav("videos.html", "Videos", "videos")}
    {nav("codes.html", "Deals", "codes")}
    {nav("finder.html", "Get your paddle Rx", "finder", "nav-cta")}
  </nav>
</div></header>
<main>
{body}
</main>
<footer class="site-footer"><div class="wrap">
  <div class="cols">
    <div><img src="{r}assets/logo.svg?v={ASSET_V}" alt="Pickleball Rx" width="129" height="50" style="height:50px;width:auto;margin-bottom:10px">
      <p style="margin:0"><strong>{e(TAGLINE)}.</strong> Paddle reviews that look inside the paddle: X-rays, microscope images, measured specs and on-court video.</p><p style="margin:8px 0 0">Built by Siva.</p></div>
    <div><h4>Tools</h4><ul><li><a href="{r}finder.html">Paddle finder</a></li>{f'<li><a href="{r}compare.html">Compare</a></li>' if HAS_REAL else ""}<li><a href="{r}paddles.html">Database</a></li></ul></div>
    <div><h4>Learn</h4><ul><li><a href="{r}guide.html">Buying guide</a></li><li><a href="{r}lab.html">X-Ray Rx</a></li><li><a href="{r}grit.html">Grit Lab</a></li><li><a href="{r}spin.html">Spin Lab</a></li><li><a href="{r}specs.html">Spec Lab</a></li><li><a href="{r}arm-score.html">Arm &amp; Elbow Score</a></li><li><a href="{r}best-pickleball-paddles-for-tennis-elbow.html">Paddles for tennis elbow</a></li><li><a href="{r}best.html">Our top picks</a></li><li><a href="{r}paddle-comparisons.html">Paddle comparisons</a></li><li><a href="{r}pros.html">What the pros play</a></li><li><a href="{r}grit-pickleball.html">Brand spotlight: Grit</a></li><li><a href="{r}evolv-pickleball.html">Brand spotlight: Evolv</a></li><li><a href="{r}gearbox-pickleball.html">Brand spotlight: Gearbox</a></li><li><a href="{r}flik-pickleball.html">Brand spotlight: FLiK</a></li><li><a href="{r}witness-pickleball.html">Brand spotlight: Witness</a></li><li><a href="{r}about.html">How we test</a></li><li><a href="{r}disclaimers.html">Disclaimers</a></li></ul></div>
    <div><h4>Follow</h4><ul><li><a href="{YOUTUBE}" rel="noopener">YouTube</a></li><li><a href="{INSTAGRAM}" rel="noopener">Instagram</a></li><li><a href="{r}about.html#contact">Contact</a></li></ul></div>
  </div>
  <p class="legal">&copy; 2026 PickleballRx.org &middot; <a href="{r}disclaimers.html">Disclaimers</a> &middot; Pickleball RX earns commission on some discount codes. Brands have no input into results.</p>
</div></footer>
<script src="{r}assets/paddles.js?v={ASSET_V}"></script>
<script src="{r}assets/app.js?v={ASSET_V}"></script>{f'''
<script data-goatcounter="https://{GOATCOUNTER_CODE}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>''' if GOATCOUNTER_CODE else ""}
</body>
</html>
'''


def badges(p):
    b = []
    if p.get("xray"): b.append('<span class="badge">X-ray</span>')
    if p.get("micro"): b.append('<span class="badge">Microscope</span>')
    if p.get("video"): b.append('<span class="badge">Video</span>')
    if p.get("placeholder"): b.append('<span class="tag ph">Placeholder</span>')
    return '<div class="badges">' + "".join(b) + "</div>"


def card(p, depth):
    r = "../" * depth
    return f'''<article class="card">
  <div class="paddle-art" aria-hidden="true">{e(p["name"][-1])}</div>
  {badges(p)}
  <h3><a href="{r}reviews/{p["slug"]}.html">{e(p["name"])}</a></h3>
  <div class="meta">{e(p["brand"])} &middot; {e(p["shape"])} &middot; {p["core_mm"]} mm &middot; ${p["price"]}</div>
  <div class="mini-scores">
    <div><b>{p["power"]}</b><span>Power</span></div><div><b>{p["spin"]}</b><span>Spin</span></div>
    <div><b>{p["control"]}</b><span>Control</span></div><div><b>{p["forgiveness"]}</b><span>Forgive</span></div>
  </div>
  <a class="more" href="{r}reviews/{p["slug"]}.html">Read review &rarr;</a>
</article>'''


def embed(vid, title):
    return f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{e(vid)}" title="{e(title)}" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>'


def _fmt_date(s):
    import datetime
    d = datetime.date.fromisoformat(s)
    return f'{d.strftime("%B")} {d.day}, {d.year}'


def _feed(name, key):
    try:
        return json.load(open(os.path.join(ROOT, "data", name))).get(key, [])
    except (OSError, ValueError):
        return []


# Filled in automatically by data/fetch_feeds.py (runs every few hours on GitHub).
YT_FEED = _feed("youtube.json", "videos")
IG_FEED = _feed("instagram.json", "posts")


def yt_card(v):
    """Thumbnail that turns into the YouTube player when tapped (fast pages, no 15 iframes)."""
    vid = v["id"]
    url = f"https://www.youtube.com/{'shorts/' + vid if v.get('short') else 'watch?v=' + vid}"
    date = f'<span class="meta">{_fmt_date(v["published"])}</span>' if v.get("published") else ""
    return (f'<article class="card"><a class="video yt" href="{e(url)}" data-yt="{e(vid)}" rel="noopener" aria-label="Play {e(v["title"])}">'
            f'<img src="https://i.ytimg.com/vi/{e(vid)}/hqdefault.jpg" alt="" loading="lazy"><span class="play" aria-hidden="true"></span></a>'
            f'<h3><a href="{e(url)}" rel="noopener">{e(v["title"])}</a></h3>{date}</article>')


def ig_grid(posts):
    return '<div class="ig-grid">' + "".join(
        f'<a href="{e(p["link"])}" rel="noopener" title="{e(p.get("caption", "")[:120])}">'
        f'<img src="{e(p["image"])}" alt="{e(p.get("caption", "")[:120] or "Instagram post by @picklebrx")}" loading="lazy">'
        f'{"<span class=play aria-hidden=true></span>" if p.get("video") else ""}</a>' for p in posts) + '</div>'


def video_ph(label="Video coming soon"):
    return f'<div class="video ph"><span>&#9654; {label}</span></div>'


def lab_fig(src, alt, caption, ph_label):
    if src:
        return f'<figure class="lab-item"><a href="{src}"><img src="{src}" alt="{e(alt)}" loading="lazy"></a><figcaption>{caption}</figcaption></figure>'
    return f'<figure class="lab-item"><div class="lab-ph">{ph_label} coming soon</div><figcaption>{caption}</figcaption></figure>'


import re as _re_seo


def _lazy_imgs(text):
    """Lazy-load every content image except the first one in <main> (likely the largest visible image)."""
    head, sep, rest = text.partition("<main>")
    if not sep:
        return text
    seen = [0]

    def fix(m):
        tag = m.group(0)
        # Paddle photos: say what they are ("RPM Jade" -> "RPM Jade pickleball paddle") for image search.
        if "assets/paddles/" in tag:
            tag = _re_seo.sub(r'alt="([^"]+)"', lambda a: a.group(0) if "paddle" in a.group(1).lower() else f'alt="{a.group(1)} pickleball paddle"', tag, count=1)
        if "loading=" in tag:
            return tag
        seen[0] += 1
        if seen[0] == 1:
            return tag.replace("<img ", '<img fetchpriority="high" ', 1)
        return tag.replace("<img ", '<img loading="lazy" decoding="async" ', 1)
    main, sep2, tail = rest.partition("</main>")
    return head + sep + _re_seo.sub(r"<img\b[^>]*>", fix, main) + sep2 + tail


def page_url(path):
    if path == "index.html":
        return SITE_URL + "/"
    if path.endswith("/index.html"):
        return f"{SITE_URL}/{path[:-len('index.html')]}"
    return f"{SITE_URL}/{path}"


CHANGED = set()  # pages whose content changed in this build (sitemap lastmod = today for these)
_norm = lambda t: _re_seo.sub(r"\?v=[0-9a-f]+", "", t)  # ignore cache-busting strings when comparing


def write(path, text):
    full = os.path.join(OUT, path)
    if path.endswith(".html") and "__PAGE_URL__" in text:
        text = _lazy_imgs(text.replace("__PAGE_URL__", page_url(path)))
        if 'content="noindex' not in text and path not in SITEMAP:
            SITEMAP.append(path)
        try:
            if _norm(open(full).read()) != _norm(text):
                CHANGED.add(path)
        except OSError:
            CHANGED.add(path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        f.write(text)


# ---------- data for the browser ----------
write("assets/paddles.js", "window.PADDLES = " + json.dumps(PADDLES, indent=1) + ";\n")

# ---------- Leader Board (Siva's top 10, top spot first) ----------
import re as _re
_slug = lambda t: _re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
# (brand, model, X-ray slug, spin table name, grit collection name, spec card id, note)
LEADERBOARD = [
    ("Mehau", "S6", "mehau-s6", None, "Mehau S6", "mehau-s6", ""),
    ("Gearbox", "GBX Power V2", "gearbox-gbx-power-v2", None, "Gearbox GBX Power", "gearbox-gbx-power", ""),
    ("Luzz", "Inferno 2 M3", "luzz-inferno-2-m3", None, "Luzz Inferno2 M3", "luzz-inferno-2-m3", ""),
    ("Luzz", "Glider M1", "luzz-glider-m1", None, "Luzz Glider M1 Gen 3", "luzz-glider-m1", ""),
    ("Gearbox", "Pressure X 8E Flat Top Hybrid", "gearbox-pressure-x-8e", "Gearbox Pressure XE", "Gearbox Pressure X 8E", "gearbox-8e-flat-top", "Specs are for the Flat Top Hybrid. Photo, X-ray, spin and grit are from the earlier 8E."),
    ("Arronax", "KVL 005 Starry Series", "arronax-kvl-005", None, "Arronax KVL 005 Starry Series", None, "Grit is the Starry Series. X-ray and Arm Score are listed under the standard KVL 005."),
    ("Gearbox", "Pressure X 8M Flat Top Hybrid", "gearbox-pressure-xm", "Gearbox Pressure X M", None, "gearbox-8m-flat-top", "Specs are for the Flat Top Hybrid. Photo, X-ray and spin are from the earlier 8M."),
    ("Grit", "E2-CF", "grit-e2-cf", "Grit E2CF", "Grit Pickleball E2CF", None, ""),
    ("Pickle Poppers", "Pop N Rush Elongated", "pickle-poppers-pop-n-rush", "Pop N Rush", "Pickle Poppers Pop N Rush", "pop-n-rush", ""),
    ("Mehau", "E5", "mehau-e5", None, "Mehau E5", None, ""),
]


def _arm_for(slug):
    """The Arm Score row for an X-ray slug: a new paddle's row wins over a used one."""
    rows = [a for a in VIB["arm"] if a.get("xray") == slug]
    return sorted(rows, key=lambda a: (bool(a.get("used")), not a.get("reference")))[0] if rows else None


SPEC_ARM = {  # spec card id -> Arm Score row, for paddles with no X-ray
    "gearbox-gbx-power": "Gearbox GBX Power V2 (Pressure X v2.0)",
    "engage-axiom": "Engage Axiom",
}


def _arm_for_spec(sc):
    return next((a for a in VIB["arm"] if a["paddle"] == SPEC_ARM.get(sc)), None)


def arm_anchor(a):
    """Stable per-paddle anchor on arm-score.html (one per Arm Score row)."""
    return "arm-" + re.sub(r"[^a-z0-9]+", "-", a["paddle"].lower()).strip("-")


def _cannon_for(slug):
    """Ball cannon spin result for an X-ray slug. Not comparable with the ball machine table, so always label it."""
    return next((c for c in LABS["cannon"] if c["xray"] == slug), None) if slug else None


def lb_card(i, row, star=True):
    brand, model, xs, sp, gr, sc, note = row
    # Thumbnail: prefer a real paddle photo (assets/paddles/<brand-model>.jpg), else the X-ray, else the grit scan.
    photo = product_photo(xs or _slug(brand + " " + model)) or f"assets/paddles/{_slug(brand + ' ' + model)}.jpg"
    if xs and not os.path.exists(os.path.join(OUT, photo)):
        photo = f"assets/paddles/{xs}.jpg"
    if os.path.exists(os.path.join(OUT, photo)):
        thumb, fit = photo, "contain"
    elif xs and os.path.exists(os.path.join(OUT, f"assets/xray/{xs}-labeled.jpg")):
        thumb, fit = f"assets/xray/{xs}-labeled.jpg", "cover"
    else:
        thumb, fit = (f"assets/grit/{_slug(gr)}.jpg" if gr else ""), "cover"
    img = (f'<img class="lb-thumb" src="{thumb}" alt="{e(brand)} {e(model)}" loading="lazy" style="object-fit:{fit}">' if thumb
           else '<div class="lb-thumb"></div>')
    links = []
    if xs: links.append(f'<a class="badge" href="xray/{xs}.html">X-ray</a>')
    if sp:
        r = next((x for x in LABS["spin"] + LABS["spin_extra"] if x["paddle"] == sp), None)
        if r: links.append(f'<a class="badge" href="spin.html#{_slug(sp)}">{r["avg"]:,} RPM</a>')
    cn = _cannon_for(xs)
    if cn: links.append(f'<a class="badge" href="spin.html#{_slug(cn["paddle"])}">~{cn["adj_avg"]:,} RPM (cannon)</a>')
    if gr: links.append(f'<a class="badge" href="grit.html#{_slug(gr)}">Grit</a>')
    if sc: links.append(f'<a class="badge" href="specs.html#{sc}">Specs</a>')
    arm = _arm_for(xs) if xs else _arm_for_spec(sc)
    if arm: links.append(f'<a class="badge" href="arm-score.html#{arm_anchor(arm)}">Arm Score</a>')
    code = next((c for c in CODES if c["brand"].lower() == brand.lower() and c["code"]), None)
    code_html = f'<div style="font-size:.82rem;margin-top:6px">Code <strong>{e(code["code"])}</strong> &middot; {e(code["offer"])} at {f'<a href="{e(code["url"])}" rel="sponsored noopener">{e(brand)}</a>' if code["url"] else e(brand)}</div>' if code else ""
    if brand in ("Grit", "Evolv", "Gearbox"):
        code_html += f'<div style="font-size:.82rem;margin-top:4px"><a href="{brand.lower()}-pickleball.html">Brand spotlight</a></div>'
    top = star and i == 0
    return (f'<div class="lb-item{" lb-top" if top else ""}"><div class="lb-rank">{"&#9733;" if top else i + 1}</div>{img}<div style="min-width:0">'
            f'<div class="muted" style="font-size:.75rem;text-transform:uppercase;letter-spacing:.06em;font-weight:700">{e(brand)}{" &middot; top spot" if top else ""}</div>'
            f'<div style="font-weight:800;font-size:1.05rem;line-height:1.25">{e(model)}</div>'
            f'<div class="badges" style="margin-top:6px">{"".join(links)}</div>'
            + (f'<div class="muted" style="font-size:.78rem;margin-top:4px">{e(note)}</div>' if note else "") + code_html + '</div></div>')


lb_html = "".join(lb_card(i, r) for i, r in enumerate(LEADERBOARD))


# ---------- home ----------
n_x = len(XRAY)
COMPARE_TILE = '<a class="tool" href="compare.html"><div class="ico">VS</div><h3>Compare paddles</h3><p>Put up to four paddles side by side: scores, measured specs and price.</p><span class="go">Compare &rarr;</span></a>' if HAS_REAL else ""
n_m = sum(1 for p in PADDLES if p.get("micro"))
n_v = len({v["id"] for v in VIDEOS} | {p["video"] for p in PADDLES if p.get("video")})
style_tiles = "".join(f'<a class="style-tile" href="best.html#{k}"><b>{l}</b><span>{d}</span></a>' for k, l, d in STYLES)
style_tiles += '<a class="style-tile" href="codes.html"><b>Deals</b><span>Discount codes</span></a>'
style_tiles += '<a class="style-tile" href="pros.html"><b>Pro paddles</b><span>What the top pros play</span></a>'
latest = "\n".join(card(p, 0) for p in PADDLES[:3])
# Reviewers we like and learn from. Links go to each reviewer's own public page.
REVIEWERS = [
    ("John Kew", "Johnkew Pickleball", "Detailed paddle reviews and spin testing, plus The KewCast podcast.",
     "https://www.johnkewpickleball.com/paddle-reviews", "Paddle reviews"),
    ("Pickleball Studio", "Chris Olson", "In-depth paddle reviews, a newsletter and the Pickleball Studio podcast.",
     "https://www.youtube.com/@PickleballStudio", "YouTube"),
    ("Pickleball Pursuit", "Louis Kobetz", "Independent paddle reviews, a paddle finder, a swing weight tool and the Pickleball Pursuit Podcast.",
     "https://www.pbpursuit.com/", "Website"),
    ("Supasenpai", "Pickleball Senpai", "Paddle reviews and pickleball videos.",
     "https://supasenpai.com/", "Website"),
    ("Ed", "Pickleball Freak Show", "Paddle reviews and gear talk.",
     "https://www.youtube.com/@pickleballfreakshow", "YouTube"),
    ("PB on Call", "Pickleball On Call", "Paddle reviews and gear videos.",
     "https://www.youtube.com/@PickleballOnCall", "YouTube"),
]
# Supasenpai's links, supplied by Siva (2026-11-18). Shown wherever Supasenpai appears.
SENPAI_LINKS = [
    ("Website", "https://supasenpai.com/"),
    ("Paddle discounts", "https://supasenpai.com/pickleball-paddle-discount-codes"),
    ("Submit a paddle to review", "https://pickleballsenpai.com/"),
    ("YouTube", "https://www.youtube.com/@SupaSenpai"),
    ("Instagram", "https://www.instagram.com/supasenpaiofficial"),
    ("Facebook", "https://www.facebook.com/SupaSenpai"),
]
# Pickleball Studio's links, from their YouTube channel page (Siva, 2026-11-18).
STUDIO_LINKS = [
    ("Website", "https://thepickleballstudio.com/"),
    ("YouTube", "https://www.youtube.com/@PickleballStudio"),
    ("Instagram", "https://www.instagram.com/thepickleballstudio"),
]
# Johnkew Pickleball's links, from their YouTube channel page (Siva, 2026-11-18).
KEW_LINKS = [
    ("Website", "https://www.johnkewpickleball.com/"),
    ("YouTube", "https://www.youtube.com/@johnkewpickleball"),
]
# Pickleball On Call's links, from their YouTube channel page (Siva, 2026-11-18).
ONCALL_LINKS = [
    ("YouTube", "https://www.youtube.com/@PickleballOnCall"),
    ("Discount codes", "https://linktr.ee/pickleballoncall"),
    ("Instagram", "https://www.instagram.com/pboncall"),
]
# Pickleball Freak Show's links, from their Instagram profile (Siva, 2026-11-18).
FREAKSHOW_LINKS = [
    ("YouTube", "https://www.youtube.com/@pickleballfreakshow"),
    ("Website", "https://www.freakshow.com/"),
    ("Instagram", "https://www.instagram.com/pickleballfreakshow"),
    ("Facebook", "https://www.facebook.com/pickleballfreakshow"),
]
# Pickleball Pursuit's links: website and YouTube from Siva (2026-11-19), the rest from pbpursuit.com.
PURSUIT_LINKS = [
    ("Website", "https://www.pbpursuit.com/"),
    ("Paddle reviews", "https://www.pbpursuit.com/paddle-reviews"),
    ("Discount codes", "https://www.pbpursuit.com/discount-codes"),
    ("Paddle finder", "https://www.pbpursuit.com/paddle-finder"),
    ("Swing weight tool", "https://www.pbpursuit.com/swing-weight-tool"),
    ("YouTube", "https://www.youtube.com/@pickleballpursuit"),
    ("Instagram", "https://www.instagram.com/pickleballpursuit"),
]
REVIEWER_LINKS = {"Pickleball Pursuit": PURSUIT_LINKS, "John Kew": KEW_LINKS, "Ed": FREAKSHOW_LINKS, "PB on Call": ONCALL_LINKS, "Supasenpai": SENPAI_LINKS, "Pickleball Studio": STUDIO_LINKS}

def _link_row(links, skip=()):
    return ('<div class="badges" style="margin:8px 0 4px">'
        + "".join(f'<a class="badge" href="{e(h)}" target="_blank" rel="noopener">{e(t)}</a>' for t, h in links if t not in skip) + '</div>')
senpai_links_html = _link_row(SENPAI_LINKS)

reviewers_html = "".join(
    f'<div class="card" style="padding:18px"><div class="muted" style="font-size:.75rem;text-transform:uppercase;letter-spacing:.06em;font-weight:700">#{i}</div>'
    + (f'<div class="rev-head"><img class="rev-avatar" src="assets/reviewers/{_slug(n)}.jpg" alt="{e(n if n == sub else n + ", " + sub)}, pickleball paddle reviewer" width="64" height="64" loading="lazy"><div>' if os.path.exists(os.path.join(OUT, f"assets/reviewers/{_slug(n)}.jpg")) else "<div><div>")
    + f'<h3 style="margin:4px 0 2px">{e(n)}</h3><div class="muted" style="font-size:.88rem;margin-bottom:8px">{e(sub)}</div></div></div>'
    f'<p style="font-size:.95rem">{e(d)}</p><a class="btn ghost" style="align-self:flex-start" href="{e(h)}" rel="noopener" target="_blank">{e(lbl)} &rarr;</a>'
    + (_link_row(REVIEWER_LINKS[n], skip=(lbl,)) if n in REVIEWER_LINKS else "")
    + (f'<a style="font-size:.88rem;margin-top:8px" href="best.html#supa-senpai">See Supasenpai\'s top picks &rarr;</a>' if n == "Supasenpai" else "")
    + (f'<a style="font-size:.88rem;margin-top:8px" href="best.html#pb-on-call">See PB on Call\'s favorite picks &rarr;</a>' if n == "PB on Call" else "")
    + (f'<a style="font-size:.88rem;margin-top:8px" href="best.html#ed">See Ed\'s favorite picks &rarr;</a>' if n == "Ed" else "") + '</div>'
    for i, (n, sub, d, h, lbl) in enumerate(REVIEWERS, 1))

# Latest reviews only show on the home page once at least one real (non-placeholder) review exists.
_real = [p for p in PADDLES if not p.get("placeholder")]
latest_section = (f'''<section>
  <div class="section-head"><div><h2>Latest reviews</h2><p class="section-lead">Our newest full reviews.</p></div><a class="btn ghost" href="reviews/">All reviews</a></div>
  <div class="grid">{"".join(card(p, 0) for p in _real[:3])}</div>
</section>
''') if _real else ""
_long = [v for v in YT_FEED if not v.get("short")] or YT_FEED
home_videos = (f'''<section id="latest-videos">
  <div class="section-head"><div><span class="tag">New on YouTube</span><h2 style="margin-top:8px">Latest videos</h2>
  <p class="section-lead">Our newest videos from <a href="{YOUTUBE}" rel="noopener">YouTube @picklebrx</a>. This updates on its own when we post.</p></div><a class="btn ghost" href="videos.html">All videos</a></div>
  <div class="grid">{"".join(yt_card(v) for v in _long[:3])}</div>
</section>
''') if YT_FEED else ""
home_ig = (f'''<section id="instagram" style="padding-top:0">
  <div class="section-head"><div><span class="tag">On Instagram</span><h2 style="margin-top:8px">Latest from @picklebrx</h2></div><a class="btn ghost" href="{INSTAGRAM}" rel="noopener">Follow on Instagram</a></div>
  {ig_grid(IG_FEED[:6])}
</section>
''') if IG_FEED else ""
# ---------- Christmas deals ----------
# The site rebuilds every 3 hours, so a deal drops off after its "until" date and the whole section after XMAS_UNTIL.
# Checked on each brand's own store. partner deals use our PBRX code. No end date published -> ends="No end date listed".
XMAS_CHECKED = "Dec 23, 2026"
XMAS_UNTIL = "2026-12-31"
XMAS = [
    dict(brand="Evolv", deal="Holiday sale: 15% off, plus an extra 15% off with our code.", featured=True, url="https://www.evolvpickleball.com/paddles",
         tested=[("Evolv Origin", "xray/evolv-origin.html")]),
    dict(brand="Honolulu", deal="Christmas bundles: three paddles for $195 (J2CR, J2K+ and J2NFT, was $523.50), or two for $150 (J6NF and J2K, was $315).",
         url="https://808pickle.com/pages/christmas-bundles", tested=[("Honolulu J6CR", "xray/honolulu-j6cr.html")]),
    dict(brand="Holbrook", deal="Arma T and Arma X Metallic 14mm for $99.99 (was $199.99). Pro Aero T for $69.99 (was $169.99). Free stocking stuffer bundle on orders of $175 or more.",
         ends="Dec 25, per The Kitchen", until="2026-12-25", url="https://holbrookpickleball.com/", tested=[("Holbrook Fuze", "xray/holbrook-fuze.html")]),
    dict(brand="Speedup", deal="Tide 14 for $149.99 (was $169.99) with a free $50 gift card. Pyro 16mm and Cryo 16mm for $49.99 (was $129.99), while supplies last.",
         url="https://speeduppickle.com/", tested=[("Speedup Tide", "xray/speedup-tide.html")]),
    dict(brand="Grit", deal="E2-CF for $135 (was $175), including the Launch Edition and Pink.", url="https://www.grit-shop.com/",
         tested=[("Grit E2-CF", "xray/grit-e2-cf.html")]),
    dict(brand="Luzz", deal="Inferno Frozen for $219 (was $249).", url="https://luzzpickleball.com/", tested=[("Luzz Inferno", "xray/luzz-inferno.html")]),
    dict(brand="Pakle", deal="Infinity Gen 4.5 for $84 (was $105).", url="https://paklepickleball.com/", tested=[("Pakle Infinity", "xray/pakle-infinity.html")]),
    dict(brand="JOOLA", deal="Pro V paddles for $199.95 (was $299.95). Pro IV paddles for $99.95 (was $229.95 to $249.95).", ends="Dec 31, per The Kitchen",
         url="https://joola.com/collections/holiday-deals", tested=[("Perseus Pro V", "xray/joola-perseus-pro-v.html"), ("Perseus Pro IV", "xray/joola-perseus-pro-iv.html"), ("Scorpeus Pro IV", "xray/joola-scorpeus-pro-iv.html")]),
    dict(brand="CRBN", deal="TruFoam Genesis and Waves for $199.99, TruFoam Barrage for $229.99 (all were $279.99). X Series for $149.99 (was $229.99).",
         url="https://crbnpickleball.com/collections/black-friday", tested=[("TruFoam Barrage", "xray/crbn-trufoam-barrage.html")]),
    dict(brand="Friday", deal="Two Friday Originals for $89 (was $138). Aura Pro Terra for $135.20 (was $169).", url="https://fridaypickle.com/pages/holiday-deals",
         tested=[("Friday Aura Pro", "xray/friday-aura-pro.html")]),
    dict(brand="Enhance", deal="Two MPP Turbo paddles for $159.99 (was $239.98), or two DUO paddles for $239.99 (was $399.98).",
         url="https://enhancepickleball.com/collections/holiday-sale", tested=[]),
]


def _deal_live(day):
    """True through the end of that day in US Pacific time."""
    import datetime
    return datetime.datetime.now(datetime.timezone.utc) < datetime.datetime.fromisoformat(day + "T08:00:00+00:00") + datetime.timedelta(days=1)


XMAS_LIVE = [d for d in XMAS if _deal_live(d.get("until", XMAS_UNTIL))] if _deal_live(XMAS_UNTIL) else []


def xmas_card(d):
    c = next((c for c in CODES if c["brand"] == d["brand"]), None)
    tested = " &middot; ".join(f'<a href="{u}">{e(n)}</a>' for n, u in d["tested"])
    if d.get("featured") and c:  # code confirmed by Siva to work on top of the sale
        top = ('<div class="code-card" style="border:2px solid var(--yellow)"><span class="tag" style="align-self:flex-start">Best with our code</span>'
               f'<h3>{e(d["brand"])}</h3><p style="margin:0;font-weight:700">{e(d["deal"])}</p><code>{e(c["code"])}</code>')
    else:
        top = f'<div class="code-card"><h3>{e(d["brand"])}</h3><p style="margin:0">{e(d["deal"])}</p>'
    return (top
            + (f'<p style="margin:0;font-size:.88rem"><span class="tag" style="background:#e6f4ea;color:#1e6b35">Our code</span> Try <strong>PBRX</strong> at checkout ({e(c["offer"])}). It may not stack with the sale.</p>' if c and not d.get("featured") else "")
            + (f'<p style="margin:0;font-size:.88rem">Our X-rays: {tested}</p>' if tested else "")
            + f'<p class="muted" style="margin:auto 0 0;font-size:.85rem">{"Ends " + e(d["ends"]) if d.get("ends") else "No end date listed"}</p>'
            + f'<a href="{e(d["url"])}" rel="{"sponsored " if c else ""}noopener">Shop {e(d["brand"])} &rarr;</a></div>')


xmas_section = f'''<section id="christmas" style="padding-top:0">
  <h2>Christmas deals</h2>
  <p class="section-lead">Paddle sales we found on the brands&rsquo; own stores on {XMAS_CHECKED}. Several brands&rsquo; Christmas shipping cutoffs have passed, so expect delivery after the 25th. Prices can change at any time, so check the store before you buy.</p>
  <div class="codes">{"".join(xmas_card(d) for d in XMAS_LIVE)}</div>
</section>''' if XMAS_LIVE else ""
xmas_home = '''<section id="christmas-deals" style="padding-bottom:0">
  <a class="spotlight-band" href="codes.html#christmas">
    <div><span class="tag">Christmas deals</span><h2 style="margin:8px 0 6px">Paddle sales worth a look this Christmas</h2>
    <p>Evolv is 15% off, and code <strong style="color:#fcb92d">PBRX</strong> takes an extra 15% off. Plus holiday prices from ''' + ", ".join(d["brand"] for d in [x for x in XMAS_LIVE if not x.get("featured")][:3]) + ''' and more, checked on the brands&rsquo; own stores.</p>
    <span class="go">See the deals &rarr;</span></div>
  </a>
</section>
''' if XMAS_LIVE else ""

# ---------- Newly approved paddles ----------
# Picked from the official USA Pickleball and UPA-A lists. A scheduled refresh edits data/approvals.json only.
APPROVALS = json.load(open(os.path.join(ROOT, "data", "approvals.json")))


def _appr_day(iso, year=False):
    import datetime
    d = datetime.date.fromisoformat(iso)
    return f"{d:%b} {d.day}" + (f", {d.year}" if year else "")


def approval_card(p):
    tags = "".join(f'<a class="appr {k}" href="{e(p.get(k + "_url") or APPROVALS["sources"][k]["url"])}" target="_blank" rel="noopener">{e(APPROVALS["sources"][k]["label"])} &middot; {_appr_day(p[k])}</a>'
                   for k in ("usap", "upaa") if p.get(k))
    img = f'<img src="{e(p["image"])}" alt="{e(p["brand"] + " " + p["model"])}" loading="lazy">' if p.get("image") else ""
    link = f'<a class="go" href="{e(p["link"][1])}">{e(p["link"][0])} &rarr;</a>' if p.get("link") else ""
    return f'<div class="tool appr-card">{img}<div class="appr-tags">{tags}</div><h3>{e(p["brand"])} {e(p["model"])}</h3><p>{e(p["why"])}</p>{link}</div>'


_appr_sorted = sorted(APPROVALS["paddles"], key=lambda p: max(p.get("usap", ""), p.get("upaa", "")), reverse=True)
approvals_home = f'''<section id="new-approvals" style="padding-top:0">
  <div class="section-head"><div><span class="tag">Just approved</span><h2 style="margin-top:8px">Newly approved paddles</h2>
  <p class="section-lead">The new approvals we find most interesting, from the official <a href="{e(APPROVALS["sources"]["usap"]["url"])}" target="_blank" rel="noopener">USA Pickleball</a> and <a href="{e(APPROVALS["sources"]["upaa"]["url"])}" target="_blank" rel="noopener">UPA-A</a> lists. Each badge shows the date that list added the paddle.</p></div></div>
  <div class="appr-grid">{"".join(approval_card(p) for p in _appr_sorted)}</div>
  <p class="muted" style="font-size:.88rem;margin:14px 0 0">Lists checked {_appr_day(APPROVALS["checked"], True)}. If a badge is missing, we haven&rsquo;t confirmed the paddle on that list. Being here doesn&rsquo;t mean we&rsquo;ve tested it. Approvals can change, so check the official list before a tournament.</p>
</section>
''' if _appr_sorted else ""

# New Year greeting at the top of the home page. Drops off by itself after NEW_YEAR_UNTIL.
NEW_YEAR_UNTIL = "2027-01-31"
new_year_home = '''<div class="new-year"><div class="wrap">Happy New Year 2027!</div></div>
''' if _deal_live(NEW_YEAR_UNTIL) else ""

write("index.html", page("Pickleball Rx | The Wikipedia of Pickleball Paddles", f'''
{new_year_home}<section class="hero"><div class="wrap">
  <div>
    <span class="tag">The Wikipedia of Pickleball Paddles</span>
    <h1>See what's <em>inside</em> your next pickleball paddle.</h1>
    <p><strong>X-rays, Ratings, and Honest Reviews.</strong> We X-ray paddles, put their faces under a 4K microscope and measure spin at 960 frames per second. Then we play them, and test them again.</p>
    <div class="btn-row"><a class="btn yellow" href="spin.html">See the spin results</a><a class="btn ghost" href="lab.html">Inside {n_x} paddles</a></div>
  </div>
  <figure class="hero-art"><a href="#leaderboard"><img src="assets/leaderboard-top-10.jpg" alt="The Pickleball RX Leader Board top 10, with the Mehau S6 at number 1" style="border-radius:12px;width:100%;height:auto"></a><figcaption>The Pickleball RX Leader Board. <a href="#leaderboard" style="color:#fcb92d">See the paddles</a>.</figcaption></figure>
</div></section>
<div class="stats"><div class="wrap">
  <div class="stat"><b>{n_x}</b><span>paddles X-rayed</span></div>
  <div class="stat"><b>{len(LABS["grit"])}</b><span>paddle faces under the microscope</span></div>
  <div class="stat"><b>{len(LABS["spin"]) + len(LABS["spin_extra"]) + len(LABS["cannon"])}</b><span>paddles spin-tested at 960 fps</span></div>
  <div class="stat"><b>{len(LABS["durability"])}</b><span>spin durability re-tests</span></div>
</div></div>
<div class="wrap">
{xmas_home}<section id="coming-soon" style="padding-bottom:0">
  <a class="spotlight-band" href="gearbox-pickleball.html#gbx-power-v2">
    <img src="assets/news/gearbox-gbx-power-v2-promo.jpg" alt="Gearbox GBX Power V2: best Gen 3 I've tried this year. Five stars from Siva, Pickleball RX. $149.99, code PBRX for 10% off" width="135" height="240" loading="lazy" style="height:240px">
    <div><span class="tag">Siva's pick &#9733;&#9733;&#9733;&#9733;&#9733;</span><h2 style="margin:8px 0 6px">Gearbox GBX Power V2: the best Gen 3 I've tried this year</h2>
    <p>&ldquo;Such a great paddle. Gearbox hit it out of the park. I usually never say this, but it's one of the best in the current market, especially for the price.&rdquo; &mdash; Siva</p>
    <p>A Flat Top 16 mm paddle from Gearbox, number 2 on our Leader Board. It's $149.99, and code <strong style="color:#fcb92d">PBRX</strong> takes 10% off, so you pay $134.99. Order at gearboxsports.com.</p>
    <span class="go">See the GBX Power V2 &rarr;</span></div>
  </a>
</section>
<section id="leaderboard">
  <div class="section-head"><div><span class="tag">Rx top picks</span><h2 style="margin-top:8px">The Leader Board: top 10</h2>
  <p class="section-lead">The 10 paddles that earned a spot after X-rays, microscope scans, spin tests and a lot of games. One paddle holds the top spot. Tap any badge to see the lab results behind it. <a href="best.html">See our top picks by core type &rarr;</a></p></div></div>
  <div class="lb-grid">{lb_html}</div>
</section>
{approvals_home}<section id="arm-feature" style="padding-top:0">
  <a class="spotlight-band arm-band" href="arm-score.html">
    <div class="arm-band-score"><b>{max(p["score"] for p in VIB["arm"])}</b><span>top Arm Score</span></div>
    <div><span class="tag">New lab &middot; Arm Score</span><h2 style="margin:8px 0 6px">Which paddles are easiest on your arm?</h2>
    <p>We measured the shock, buzz and twist that reach the wrist on {len(VIB["arm"])} paddles, all with the factory grip and no added weight. {e(VIB["headline"].split(";")[0])}.</p>
    <span class="go">See the Arm Scores &rarr;</span></div>
  </a>
</section>
<section id="spotlight" style="padding-top:0">
  <a class="spotlight-band" href="grit-pickleball.html">
    <img src="assets/paddles/product/grit-e2-cf.jpg" alt="Grit E2-CF Launch Edition" width="120" height="180" loading="lazy">
    <div><span class="tag">Brand spotlight</span><h2 style="margin:8px 0 6px">Grit: the most passionate owners in pickleball</h2>
    <p>Grit is a paddle brand from Baton Rouge, Louisiana. Their E1 paddles top our spin chart, and the E2-CF kept its spin after 50+ hours of play. Use code PBRX for 10% off.</p>
    <span class="go">Meet Grit &rarr;</span></div>
  </a>
  <a class="spotlight-band" href="evolv-pickleball.html" style="margin-top:16px">
    <img src="assets/paddles/product/evolv-origin.jpg" alt="Evolv Origin" width="120" height="180" loading="lazy">
    <div><span class="tag">Brand spotlight</span><h2 style="margin:8px 0 6px">Evolv: the spin that doesn't fade</h2>
    <p>We tested three Evolv Origins at new, one month and six months of play. The CarbonSkyn face kept its spin with no measurable loss. Use code PBRX for 15% off.</p>
    <span class="go">Meet Evolv &rarr;</span></div>
  </a>
  <a class="spotlight-band" href="gearbox-pickleball.html" style="margin-top:16px">
    <img src="assets/paddles/product/gearbox-pressure-x-8e.jpg" alt="Gearbox Pressure X 8E" width="120" height="180" loading="lazy" style="background:#fff;object-fit:contain">
    <div><span class="tag">Brand spotlight</span><h2 style="margin:8px 0 6px">Gearbox: passion, engineered</h2>
    <p>Founder Rafael Filippini is one of the most passionate people in the paddle business. He went from pro racquetball and the Marines to building paddles with his own patented carbon cores. His GBX Power V2 is number 2 on our Leader Board, with the Pressure X 8E at number 5 and the Pressure X 8M at number 7.</p>
    <span class="go">Meet Gearbox &rarr;</span></div>
  </a>
  <a class="spotlight-band" href="flik-pickleball.html" style="margin-top:16px">
    <img src="assets/paddles/product/flik-fred-robinson.jpg" alt="Fred Robinson, founder of FLiK Pickleball" width="153" height="180" loading="lazy">
    <div><span class="brand-logo"><img src="assets/brands/flik-logo.png" alt="FLiK Pickleball logo" width="484" height="204" style="height:40px;width:auto"></span><br><span class="tag">Brand spotlight</span><h2 style="margin:8px 0 6px">FLiK: athlete, inventor, founder</h2>
    <p>Fred Robinson volunteered for the 101st Airborne out of high school, built Body Helix compression gear after his own tennis injury, then turned to paddles. We've X-rayed two of them, the F1 and the Falcon.</p>
    <span class="go">Meet Fred and FLiK &rarr;</span></div>
  </a>
  <a class="spotlight-band" href="witness-pickleball.html" style="margin-top:16px">
    <img src="assets/paddles/product/witness-thomas-wilson.jpg" alt="Thomas Wilson, founder of Witness Pickleball" width="144" height="180" loading="lazy">
    <div><span class="brand-logo"><img src="assets/brands/witness-logo.png" alt="Witness Pickleball logo" width="392" height="70" style="height:26px;width:auto"></span><br><span class="tag">Brand spotlight</span><h2 style="margin:8px 0 6px">Witness: a different kind of comeback</h2>
    <p>Thomas Wilson won three PPA Tour gold medals before his health took him off the tour. Now he and his wife, Brittany, have their own paddle brand, and its first paddle is the Rival. Use code PBRX for $35 off.</p>
    <span class="go">Meet Thomas and Witness &rarr;</span></div>
  </a>
</section>
<section>
  <h2>Shop by how you play</h2>
  <p class="section-lead">Start with the thing you care about most.</p>
  <div class="styles">{style_tiles}</div>
</section>
<section style="padding-top:0">
  <div class="tools">
    <a class="tool" href="finder.html"><div class="ico">Rx</div><h3>Paddle finder</h3><p>Answer four quick questions and get a short list of paddles that match your game.</p><span class="go">Get your Rx &rarr;</span></a>
    {COMPARE_TILE}
    <a class="tool" href="paddles.html"><div class="ico">DB</div><h3>Paddle database</h3><p>Every paddle from 32 brands, with key specs, prices and links to each model. Filter by brand, shape, thickness and price.</p><span class="go">Open database &rarr;</span></a>
    <a class="tool" href="lab.html"><div class="ico">X</div><h3>X-Ray Rx</h3><p>{n_x} paddles X-rayed and labeled: core, ring, inserts and handle.</p><span class="go">See inside &rarr;</span></a>
  </div>
</section>
<section id="reviewers">
  <div class="section-head"><div><span class="tag">Worth watching</span><h2 style="margin-top:8px">Our favorite reviewers</h2>
  <p class="section-lead">Other paddle reviewers we watch and learn from. We're not affiliated with them, and they don't endorse us.</p></div></div>
  <div class="grid">{reviewers_html}</div>
</section>
{latest_section}
<section>
  <h2>The labs</h2>
  <p class="section-lead">Most reviews stop at "it feels poppy." We look inside, zoom in and measure.</p>
  <div class="tools">
    <a class="tool" href="lab.html"><div class="ico">X</div><h3>X-Ray Rx</h3><p>Core, perimeter ring, inserts and handle, labeled from the X-ray for {n_x} paddles.</p><span class="go">See inside &rarr;</span></a>
    <a class="tool" href="grit.html"><div class="ico">&micro;</div><h3>Grit Lab</h3><p>{len(LABS["grit"])} paddle faces under a 4K microscope, plus wear studies after months of play.</p><span class="go">See the grit &rarr;</span></a>
    <a class="tool" href="spin.html"><div class="ico">RPM</div><h3>Spin Lab</h3><p>Ball machine and ball cannon tests at 960 frames per second. Test, play, then test again.</p><span class="go">See spin results &rarr;</span></a>
    <a class="tool" href="specs.html"><div class="ico">SW</div><h3>Spec Lab</h3><p>Swing weight, twist weight and static weight, measured ourselves for {len(SPECS)} paddles.</p><span class="go">See the specs &rarr;</span></a>
    <a class="tool" href="arm-score.html"><div class="ico">ARM</div><h3>Arm &amp; Elbow Score</h3><p>Sensors on the wrist and elbow measure how much of each hit reaches your arm. {len(VIB["arm"])} paddles scored so far.</p><span class="go">See the Arm Scores &rarr;</span></a>
  </div>
</section>
{home_videos}{home_ig}<section>
  <div class="social-band"><div><h2>Watch the reviews</h2><p>Full video reviews on YouTube, and lab images and quick takes on Instagram.</p></div>
  <div class="btn-row"><a class="btn yellow" href="{YOUTUBE}" rel="noopener">YouTube @picklebrx</a><a class="btn ghost" style="color:#fff;border-color:#3a5182" href="{INSTAGRAM}" rel="noopener">Instagram @picklebrx</a></div></div>
</section>
</div>''', 0, "home", image_alt="The Pickleball Rx Leader Board of top-rated pickleball paddles", schema=[
    {"@type": "WebSite", "@id": f"{SITE_URL}/#website", "url": SITE_URL + "/", "name": SITE_NAME, "alternateName": ["PickleballRx", "Pickleball RX", "PickleballRx.org"],
     "description": SITE_DESC, "slogan": TAGLINE, "inLanguage": "en", "publisher": {"@id": f"{SITE_URL}/#organization"}},
    {"@type": "Organization", "@id": f"{SITE_URL}/#organization", "name": SITE_NAME, "alternateName": "PickleballRx", "url": SITE_URL + "/",
     "logo": {"@type": "ImageObject", "url": f"{SITE_URL}/assets/logo.png", "width": 851, "height": 316}, "image": _abs(OG_IMAGE),
     "slogan": TAGLINE, "description": SITE_DESC, "sameAs": [YOUTUBE, INSTAGRAM],
     "founder": [{"@type": "Person", "name": n} for n in ("Siva",)]},
]))

# ---------- database ----------
# paddles.html is built by catalog_page.py (every paddle by brand).

# ---------- compare ----------
# Compare, the reviews index and review pages are only published once a real (non-placeholder) review exists.
# Placeholder pages ("Sample Paddle A") look empty to Google and get reported as soft 404s.
if HAS_REAL: write("compare.html", page("Compare paddles | Pickleball Rx", '''
<div class="wrap"><section>
  <h1 class="page-title">Compare paddles</h1>
  <p class="section-lead">Pick up to four paddles. The best value in each row is highlighted. Copy the page link to share your comparison.</p>
''' + ('' if HAS_REAL else '<div class="note"><strong>Sample data.</strong> Compare runs on our full paddle reviews, which are on the way. The paddles below are made-up examples, not test results.</div>') + '''
  <div class="compare-pickers" id="cmp-pickers"></div>
  <div class="table-wrap"><table class="cmp" id="cmp"></table></div>
</section></div>''', 0, "compare", desc="Compare pickleball paddles side by side: power, spin, control, forgiveness and specs, from Pickleball Rx, the Wikipedia of pickleball paddles.", noindex=not HAS_REAL, crumbs=[("Compare", None)]))

# ---------- finder ----------
# finder.html is built by rx_page.py (the Rx algorithm), run near the end of this file.

# ---------- best ----------
# Playing-style lists. No scores yet (Siva, 2026-11-17): spin follows measured RPM; the others wait for Siva's picks.
_NO_XRAY = {"Arronax Boost": ("Arronax", "Boost-1", None, "Arronax Boost", "Arronax Boost-1", "arronax-boost-1")}
def _spin_rows(n=10):
    inv = {sp: xs for xs, (g, sp) in LINKS.items() if sp}
    xr = {x["slug"]: x for x in XRAY}
    out = []
    for r in sorted(LABS["spin"] + LABS["spin_extra"], key=lambda r: -r["avg"]):
        if r.get("usap") is False:
            continue
        xs = inv.get(r["paddle"])
        x = xr.get(xs)
        if not x and r["paddle"] in _NO_XRAY:
            out.append(_NO_XRAY[r["paddle"]] + (r["condition"],))
            if len(out) == n:
                break
            continue
        brand = x["brand"] if x else r["paddle"].split()[0]
        model = x["name"][len(x["brand"]):].strip() if x and x["name"].startswith(x["brand"]) else (x["name"] if x else r["paddle"])
        g = LINKS.get(xs, (None, None))[0] if xs else None
        out.append((brand, model, xs, r["paddle"], g, None, r["condition"]))
        if len(out) == n:
            break
    return out
# Siva's lists (2026-11-17). Rows: (brand, model, X-ray slug, spin name, grit name, spec id, note)
_GBX_E = ("Gearbox", "Pressure X 8E", "gearbox-pressure-x-8e", "Gearbox Pressure XE", "Gearbox Pressure X 8E", "gearbox-8e", "")
_GBX_M = ("Gearbox", "Pressure X 8M", "gearbox-pressure-xm", "Gearbox Pressure X M", None, "gearbox-8m", "")
_JADE = ("RPM", "Jade", "rpm-jade", "RPM Jade", "RPM Jade", "rpm-jade", "")
_INF2 = ("Luzz", "Inferno 2", "luzz-inferno-2", "Luzz Inferno M2", "Luzz Inferno2", None, "")
_GLIDER = ("Luzz", "Glider 2026", "luzz-glider-2026", None, "Luzz Glider 2026", "luzz-glider", "")
_ORIGIN = ("Evolv", "Origin Elongated", "evolv-origin", "Evolv Origin", "Evolv", None, "")
_E2CF = ("Grit", "E2-CF", "grit-e2-cf", "Grit E2CF", None, None, "")
_SPITFIRE = ("Spartus", "Spitfire", "spartus-spitfire", "Spartus Spitfire", "Spartus Spitfire", None, "")
STYLE_PICKS = {
    "power": [
        ("MARK", "unMARKed 2026", "mark-unmarked-2026", "Mark Unmarked 2026", "MARK unMARKed 2026", None, ""),
        ("Pakle", "Fuse", "pakle-fuse", None, None, None, ""),
        _GBX_M,
        ("RPM", "Q2", "rpm-q2", None, None, None, ""),
        ("Selkirk", "LABS Project Boomstik", "selkirk-labs-project-boomstik", None, "Selkirk LABS Project Boomstik", None, "The original Boomstik, not the new Boomstik ST."),
        ("CPX", "Hyper+", "cpx-hyper-plus", None, "CPX Hyper+", "cpx-hyper", "Currently delisted by USA Pickleball (Nov 2026)."),
        _SPITFIRE,
    ],
    "spin": [
        ("Holbrook", "Fuze (VantaGrit)", "holbrook-fuze", "Holbrook Fuze", "Holbrook Fuze VantaGrit", None, ""),
        ("Gearbox", "Pressure X 8M or 8E", "gearbox-pressure-x-8e", "Gearbox Pressure XE", "Gearbox Pressure X 8E", "gearbox-8e", "Either one. Badges show the 8E; see the 8M in the Spin Lab."),
        ("Luzz", "Cannon XPP", "luzz-cannon-xpp", "Luzz Cannon XPP", "Luzz Cannon XPP M1", "luzz-cannon", ""),
        _E2CF, _JADE, _SPITFIRE,
    ],
    "control": [
        ("Sypik", "Triton 5", "sypik-triton-5", None, "Sypik Triton 5", "sypik-triton", ""),
        ("Mehau", "S5", "mehau-s5", None, "Mehau S5", None, ""),
        _GLIDER, _INF2, _JADE,
    ],
    "all-court": [_GBX_E, _INF2, _JADE, _ORIGIN, _E2CF],
    "beginner": [_ORIGIN, _GLIDER, ("VANWIN", "Alpha Control", "vanwin-alpha-control", None, "VANWIN Alpha Control", None, "")],
}
sections = []
for key, label, desc in STYLES:
    if key == "spin" and not STYLE_PICKS.get(key):
        rows = _spin_rows()
        sections.append(f'<section id="spin"><h2>Spin paddles</h2><p class="section-lead">No scores yet. This list follows our measured <a href="spin.html">Spin Lab</a> results, highest average RPM first, USA Pickleball approved paddles only. Condition is shown under each paddle, since used paddles were tested as they were.</p><div class="lb-grid">{"".join(lb_card(i, r, star=False) for i, r in enumerate(rows))}</div></section>')
    elif STYLE_PICKS.get(key):
        sections.append(f'<section id="{key}"><h2>{label} paddles</h2><p class="section-lead">{desc}. Picked by the Pickleball RX team, no scores yet.{" More to come." if key == "beginner" else ""}</p><div class="lb-grid">{"".join(lb_card(i, r, star=False) for i, r in enumerate(STYLE_PICKS[key]))}</div></section>')
_soon = [(k, l) for k, l, _ in STYLES if k != "spin" and not STYLE_PICKS.get(k)]
if _soon:
    _names = [l.lower() for _, l in _soon]
    sections.append('<section style="padding-top:0"><h2>More lists coming soon</h2>'
                    + "".join(f'<span id="{k}"></span>' for k, _ in _soon)
                    + '<p class="section-lead">' + (", ".join(_names[:-1]) + " and " + _names[-1] if len(_names) > 1 else _names[0]).capitalize() + ' paddle lists are on the way. Until then, see <a href="#epp">our top picks</a> and the <a href="lab.html">X-ray</a> and <a href="specs.html">Spec Lab</a> data.</p></section>')

# ---------- Our top picks (chosen by Siva, 2026-11-17) ----------
# Same row format as LEADERBOARD: (brand, model, X-ray slug, spin table name, grit name, spec id, note)
TOP_PICKS = [
    ("epp", "EPP foam", "Paddles with an EPP foam core.", [
        ("Gearbox", "Pressure X 8E", "gearbox-pressure-x-8e", "Gearbox Pressure XE", "Gearbox Pressure X 8E", "gearbox-8e", ""),
        ("Grit", "E2-CF", "grit-e2-cf", "Grit E2CF", None, None, ""),
        ("Evolv", "Origin Elongated", "evolv-origin", "Evolv Origin", "Evolv", None, ""),
        ("Honolulu", "J6CR", "honolulu-j6cr", "Honolulu J6CR", "Honolulu J6CR", None, ""),
        ("Spartus", "Spitfire", "spartus-spitfire", "Spartus Spitfire", "Spartus Spitfire", None, ""),
        ("Facolos", "Elite X V2.0", "facolos-elite-x-2-0", None, None, None, ""),
    ]),
    ("mpp", "MPP foam", "Paddles with an MPP foam core.", [
        ("Gearbox", "Pressure X 8M", "gearbox-pressure-xm", "Gearbox Pressure X M", None, "gearbox-8m", ""),
        ("Speedup", "Tide 14 Hybrid", "speedup-tide", "Speed Up Tide", "Speed Up Tide", None, "X-ray is of the Tide Elongated"),
        ("RPM", "Jade", "rpm-jade", "RPM Jade", "RPM Jade", "rpm-jade", ""),
        ("Luzz", "Inferno 2", "luzz-inferno-2", "Luzz Inferno M2", "Luzz Inferno2", None, ""),
        ("E6", "Ignis", "e6-ignis", None, "E6 Ignis", None, ""),
        ("Kamito", "Alpha X", "kamito-alpha-x", None, None, None, ""),
    ]),
    ("gen3", "Gen 3", "Honeycomb core with a foam perimeter.", [
        ("Sypik", "Triton 5", "sypik-triton-5", None, "Sypik Triton 5", "sypik-triton", ""),
        ("PACT", "Teflon Evolve TE16", "pact-teflon", None, "PACT Teflon Evolve", None, ""),
        ("Proton", "Project Coyote", "proton-project-coyote", None, "Proton Project Coyote", "proton-coyote", ""),
        ("RPM", "V2", "rpm-v2", None, None, None, ""),
        ("Mehau", "S5", "mehau-s5", None, "Mehau S5", None, ""),
        ("Zocker", "Aspire", "zocker-aspire", None, None, None, ""),
    ]),
    ("foreign", "Foreign picks", "Five more favorites from the team.", [
        ("Zcebra", "Gazelle", "zcebra-gazelle", "Zcebra Gazelle", "Zcebra Gazelle", None, ""),
        ("PACT", "Teflon Evolve TE16", "pact-teflon", None, "PACT Teflon Evolve", None, ""),
        ("Standout", "CF4 Absolute Black", "standout-cf4", None, None, None, ""),
        ("Kamito", "Alpha X", "kamito-alpha-x", None, None, None, ""),
        ("Sypik", "Triton 5", "sypik-triton-5", None, "Sypik Triton 5", "sypik-triton", ""),
    ]),
]
# Supasenpai's picks, as relayed by Siva (2026-11-17). Names checked against retailer listings.
SENPAI_PICKS = [
    ("Diadem", "Edge BluCore Pro 14", "", None),
    ("Crush", "Pro Force 5G", "", None),
    ("Sypik", "Avatar Pro", "We've X-rayed this one.", ("Avatar Pro X-ray", "xray/sypik-avatar-pro.html")),
    ("Luzz", "Inferno (original)", "We've X-rayed this one.", ("Inferno X-ray", "xray/luzz-inferno.html")),
    ("GRUVN", "MUVN-16HD", "", None),
]
def _ext_card(i, b, m, n, l):
    xs = l[1][5:-5] if l and l[1].startswith("xray/") else ""
    ph = product_photo(_slug(b + " " + m)) or product_photo(_slug(b + " " + _re.sub(r"\s*\(.*?\)", "", m))) or product_photo(xs) or (f"assets/paddles/{xs}.jpg" if xs and os.path.exists(os.path.join(OUT, f"assets/paddles/{xs}.jpg")) else "")
    img = f'<img class="lb-thumb" src="{ph}" alt="{e(b)} {e(m)}" loading="lazy" style="object-fit:contain">' if ph else ""
    return (f'<div class="lb-item"{"" if ph else " style=\'grid-template-columns:auto 1fr\'"}><div class="lb-rank">{i}</div>{img}<div style="min-width:0">'
            f'<div class="muted" style="font-size:.75rem;text-transform:uppercase;letter-spacing:.06em;font-weight:700">{e(b)}</div>'
            f'<div style="font-weight:800;font-size:1.05rem;line-height:1.25">{e(m or b)}</div>'
            + (f'<div class="muted" style="font-size:.82rem;margin-top:4px">{e(n)}</div>' if n else "")
            + (f'<div class="badges" style="margin-top:6px"><a class="badge" href="{l[1]}">{e(l[0])}</a></div>' if l else "")
            + '</div></div>')
senpai_html = "".join(_ext_card(i, *r) for i, r in enumerate(SENPAI_PICKS, 1))

# PB on Call's favorite picks, relayed by Siva (2026-11-19), in their order. Photos supplied by Siva (2026-11-20). Shapes are as PB on Call named them.
ONCALL_PICKS = [
    ("E6", "Ignis (Flat-Top Hybrid)", "We've X-rayed the Ignis Elongated. Photo is the Elongated.", ("Ignis X-ray", "xray/e6-ignis.html")),
    ("Pickleball Apes", "Zen (S+)", "", None),
    ("Gherkin", "Draco OP (Hybrid)", "", ("Gherkin store", "https://www.gherkinusa.com/products/draco-op")),
    ("Spartus", "P1 (Standard)", "Photo is the P1 Hybrid.", ("Spartus store", "https://gospartus.com/products/p1-hybrid")),
    ("11SIX24", "Jelly Bean 2 (Pegasus)", "We've X-rayed the Hurache-X Jelly Bean 2.", ("Jelly Bean 2 X-ray", "xray/11six24-hurache-jelly-bean-2.html")),
]
def _oncall_card(i, b, m, n, l):
    html = _ext_card(i, b, m, n, l)
    if "<img" in html:
        return html
    # No photo yet: a placeholder tile, never another paddle's photo.
    html = html.replace(" style='grid-template-columns:auto 1fr'", "", 1)
    return html.replace('</div><div style="min-width:0">', '</div><div class="lb-thumb" style="display:flex;align-items:center;justify-content:center;font-size:.7rem;color:#777;text-align:center">Photo soon</div><div style="min-width:0">', 1)
oncall_html = "".join(_oncall_card(i, *r) for i, r in enumerate(ONCALL_PICKS, 1))
oncall_links_html = _link_row(ONCALL_LINKS)

# Ed's (Pickleball Freak Show) favorite picks, relayed by Siva (2026-11-20), in Ed's order. We've X-rayed all five.
ED_PICKS = [
    ("Holbrook", "Fuze (Hybrid)", "We've X-rayed the Fuze.", ("Fuze X-ray", "xray/holbrook-fuze.html")),
    ("Kamito", "Alpha X", "We've X-rayed this one.", ("Alpha X X-ray", "xray/kamito-alpha-x.html")),
    ("Proton", "Project Coyote", "We've X-rayed this one.", ("Coyote X-ray", "xray/proton-project-coyote.html")),
    ("Honolulu", "J6CR M105", "We've X-rayed the J6CR. Photo is the J6CR we tested.", ("J6CR X-ray", "xray/honolulu-j6cr.html")),
    ("Sypik", "Triton", "We've X-rayed the Triton 5. Photo is the Triton 5 we tested.", ("Triton 5 X-ray", "xray/sypik-triton-5.html")),
]
ed_html = "".join(_oncall_card(i, *r) for i, r in enumerate(ED_PICKS, 1))
ed_links_html = _link_row(FREAKSHOW_LINKS)

# Supasenpai's top 5 Canadian paddles, relayed by Siva (2026-11-17). Names checked against brand and Canadian retailer listings.
CANADIAN_PICKS = [
    ("GRUVN", "MUVN-16HD", "", None),
    ("Combat", "Titan Foam Pro", "", None),
    ("Apollo", "MK47 Signature Pro", "", None),
    ("NXTGEN", "Hydra", "Comes in standard and elongated shapes. The elongated Hydra E is pictured.", None),
    ("BOOMA", "Aerofoam", "", ("BOOMA store", "https://boomastore.com/en/products/aerofoam-pickleball-paddle")),
]
canadian_html = "".join(_ext_card(i, *r) for i, r in enumerate(CANADIAN_PICKS, 1))

picks_html = "".join(
    f'<section id="{k}" style="padding-top:10px"><h2>{e(t)}</h2><p class="section-lead">{e(d)}</p><div class="lb-grid">{"".join(lb_card(i, r, star=False) for i, r in enumerate(rows))}</div></section>'
    for k, t, d, rows in TOP_PICKS)

write("best.html", page("Best Pickleball Paddles 2026: Lab-Tested Top Picks | Pickleball Rx", f'''
<div class="wrap">
<section style="padding-bottom:0">
  <h1 class="page-title">Our top picks</h1>
  <p class="section-lead">Our favorite paddles by core type, picked by the Pickleball RX team after X-rays, microscope scans, spin tests and a lot of games. Tap any badge to see the lab results behind a pick.</p>
  <div class="chips">{"".join(f'<a href="#{k}">{e(t)}</a>' for k, t, _, _ in TOP_PICKS)}<a href="#canadian">Canadian picks</a><a href="#supa-senpai">Supasenpai's picks</a><a href="#pb-on-call">PB on Call's picks</a><a href="#ed">Ed's picks</a></div>
</section>
{picks_html}
<section id="canadian" style="padding-top:10px">
  <div class="rev-head" style="margin-bottom:6px"><img class="rev-avatar" src="assets/reviewers/supasenpai.jpg" alt="Supasenpai, pickleball paddle reviewer" width="64" height="64" loading="lazy"><h2 style="margin:0">Top 5 Canadian paddles</h2></div>
  <p class="section-lead">We did not test these paddles. These picks come from our Canadian neighbor, reviewer <a href="https://supasenpai.com/" target="_blank" rel="noopener">Supasenpai</a>, one of <a href="/#reviewers">our favorite reviewers</a>.</p>
  {senpai_links_html}
  <div class="lb-grid">{canadian_html}</div>
</section>
<section id="supa-senpai" style="padding-top:10px">
  <div class="rev-head" style="margin-bottom:6px"><img class="rev-avatar" src="assets/reviewers/supasenpai.jpg" alt="Supasenpai, pickleball paddle reviewer" width="64" height="64" loading="lazy"><h2 style="margin:0">Supasenpai's top picks</h2></div>
  <p class="section-lead">Paddle picks from Supasenpai, one of <a href="/#reviewers">our favorite reviewers</a>. These are Supasenpai's choices, not ours, and we haven't lab-tested them yet.</p>
  {senpai_links_html}
  <div class="lb-grid">{senpai_html}</div>
</section>
<section id="pb-on-call" style="padding-top:10px">
  <div class="rev-head" style="margin-bottom:6px"><img class="rev-avatar" src="assets/reviewers/pb-on-call.jpg" alt="PB on Call, pickleball paddle reviewer" width="64" height="64" loading="lazy"><h2 style="margin:0">PB on Call's favorite picks</h2></div>
  <p class="section-lead">Favorite paddles from <a href="https://www.youtube.com/@PickleballOnCall" target="_blank" rel="noopener">PB on Call</a>, one of <a href="/#reviewers">our favorite reviewers</a>. These are PB on Call's choices, not ours, and we haven't lab-tested most of them yet. PB on Call's own discount codes are on their linktree.</p>
  {oncall_links_html}
  <div class="lb-grid">{oncall_html}</div>
</section>
<section id="ed" style="padding-top:10px">
  <div class="rev-head" style="margin-bottom:6px"><img class="rev-avatar" src="assets/reviewers/ed.jpg" alt="Ed, Pickleball Freak Show, pickleball paddle reviewer" width="64" height="64" loading="lazy"><h2 style="margin:0">Ed's favorite picks</h2></div>
  <p class="section-lead">Favorite paddles from Ed of <a href="https://www.youtube.com/@pickleballfreakshow" target="_blank" rel="noopener">Pickleball Freak Show</a>, one of <a href="/#reviewers">our favorite reviewers</a>. These are Ed's choices, not ours. We've X-rayed all five, so tap a badge to see inside.</p>
  {ed_links_html}
  <div class="lb-grid">{ed_html}</div>
</section>
<section style="padding-bottom:0"><h2>By playing style</h2>
  <p class="section-lead">Our picks for each playing style. Paddles only for now, with no scores. Tap any badge to see the lab results behind a pick.</p>
  <div class="chips">{"".join(f'<a href="#{k}">{l}</a>' for k, l, _ in STYLES)}</div>
</section>
{"".join(sections)}
</div>''', 0, "best", desc="The best pickleball paddles of 2026, picked from our X-ray, grit microscope, spin and swing weight lab tests, plus top picks from reviewers we trust.", crumbs=[("Top picks", None)]))

# ---------- reviews index ----------
if _real: write("reviews/index.html", page("All reviews | Pickleball Rx", f'''
<div class="wrap"><section>
  <h1 class="page-title">All paddle reviews</h1>
  <p class="section-lead">Prefer a table? Use the <a href="../paddles.html">paddle database</a>.</p>
  <div class="grid">{"".join(card(p, 1) for p in PADDLES)}</div>
</section></div>''', 1, "paddles", desc="All Pickleball Rx paddle reviews.", noindex=not _real, crumbs=[("Reviews", None)]))

# ---------- review pages ----------
for p in _real:
    ov = overall(p)
    bars = "".join(f'<div class="score"><span>{k}</span><div class="bar"><i style="width:{p[k.lower()]*10}%"></i></div><b>{p[k.lower()]}</b></div>' for k in ["Power", "Spin", "Control", "Forgiveness"])
    vid = p.get("video") or next((v["id"] for v in VIDEOS if v.get("paddle") == p["slug"]), "")
    deal = f'<div class="deal">Discount code<code>{e(p["discount"])}</code></div>' if p.get("discount") else ""
    others = [o for o in PADDLES if o["slug"] != p["slug"]]
    rivals = sorted(others, key=lambda o: abs(o["power"] - p["power"]) + abs(o["control"] - p["control"]) + abs(o["spin"] - p["spin"]))[:2]
    cmp_link = "../compare.html?p=" + ",".join([p["slug"]] + [o["slug"] for o in rivals])
    ph_note = '<div class="note"><strong>Placeholder.</strong> This paddle, its specs and scores are made up to show the review layout. They are not real test results.</div>' if p.get("placeholder") else ""
    write(f"reviews/{p['slug']}.html", page(f"{p['name']} review | Pickleball Rx", f'''
<div class="review-hero"><div class="wrap">
  <div>
    <div class="crumbs"><a href="../paddles.html">Paddles</a> / {e(p["brand"])}</div>
    <h1>{e(p["name"])} review</h1>
    <p class="muted" style="margin:0 0 14px">{e(p["quick"])}</p>
    {badges(p)}
    <div class="btn-row" style="margin-top:16px"><a class="btn" href="#video">Watch the review</a><a class="btn ghost" href="{cmp_link}">Compare with similar</a></div>
  </div>
  <div class="scorecard">
    <div class="overall"><b>{ov}</b><span>/ 10 overall</span></div>
    {bars}
  </div>
</div></div>
<div class="wrap review-body">
  <article>
    {ph_note}
    <h2 id="verdict">Verdict</h2>
    <p>{e(p["verdict"])}</p>
    <div class="proscons">
      <div><h3>What we liked</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in p["pros"])}</ul></div>
      <div><h3>What could be better</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in p["cons"])}</ul></div>
    </div>
    <h2 id="video">Video review</h2>
    {embed(vid, p["name"] + " review") if vid else video_ph("YouTube review will go here")}
    <h2 id="inside">Inside the paddle</h2>
    <p class="muted">What the X-ray and microscope show about how this paddle is built.</p>
    <div class="lab-grid">
      {lab_fig(("../" + p["xray"]) if p.get("xray") else "", p["name"] + " X-ray", "<strong>X-ray</strong> &middot; core, edge and weighting", "X-ray")}
      {lab_fig(("../" + p["micro"]) if p.get("micro") else "", p["name"] + " face under microscope", "<strong>Microscope</strong> &middot; face grit and texture", "Microscope scan")}
    </div>
    <h2 id="specs">Measured specs</h2>
    <table class="specs">
      <tr><th>Weight</th><td>{p["weight_oz"]} oz</td></tr>
      <tr><th>Swing weight</th><td>{p["swing_weight"]}</td></tr>
      <tr><th>Twist weight</th><td>{p["twist_weight"]}</td></tr>
      <tr><th>Core thickness</th><td>{p["core_mm"]} mm</td></tr>
      <tr><th>Face</th><td>{e(p["face"])}</td></tr>
      <tr><th>Shape</th><td>{e(p["shape"])}</td></tr>
      <tr><th>Length x width</th><td>{p["length_in"]} x {p["width_in"]} in</td></tr>
      <tr><th>Grip length</th><td>{p["grip_in"]} in</td></tr>
      <tr><th>Price</th><td>${p["price"]}</td></tr>
    </table>
    <h2 id="similar">Similar paddles</h2>
    <div class="grid">{"".join(card(o, 1) for o in rivals)}</div>
  </article>
  <aside class="toc">
    <strong>On this page</strong>
    <ol><li><a href="#verdict">Verdict</a></li><li><a href="#video">Video review</a></li><li><a href="#inside">Inside the paddle</a></li><li><a href="#specs">Measured specs</a></li><li><a href="#similar">Similar paddles</a></li></ol>
    {deal}
    <p style="margin:14px 0 0"><a class="btn yellow" style="display:block;text-align:center" href="#" aria-disabled="true" onclick="return false">Check price (link coming soon)</a></p>
  </aside>
</div>''', 1, "paddles", desc=f"{p['name']} pickleball paddle review with scores and specs.", noindex=bool(p.get("placeholder")), crumbs=[("Reviews", "reviews/"), (p["name"], None)]))

# ---------- videos ----------
# Videos come from the YouTube feed automatically; VIDEOS (top of file) can add extra ones by hand.
_seen = {v["id"] for v in YT_FEED}
_all_v = YT_FEED + [dict(id=v["id"], title=v["title"]) for v in VIDEOS if v["id"] not in _seen]
_reg = [v for v in _all_v if not v.get("short")]
_shorts = [v for v in _all_v if v.get("short")]
if _all_v:
    vbody = (f'<div class="grid">{"".join(yt_card(v) for v in _reg)}</div>' if _reg else "") + \
        (f'<h2 style="margin-top:34px">Shorts</h2><div class="grid shorts">{"".join(yt_card(v) for v in _shorts)}</div>' if _shorts else "") + \
        f'<p style="margin-top:22px">These are our newest {len(_all_v)} videos. <a href="{YOUTUBE}/videos" rel="noopener">See every video on YouTube &rarr;</a></p>'
else:
    vbody = f'<div class="note">Our latest YouTube videos will show here. <a href="{YOUTUBE}" rel="noopener">Watch them on YouTube @picklebrx</a> for now.</div>'
igbody = ig_grid(IG_FEED[:12]) if IG_FEED else \
    f'<div class="note">Lab images, X-rays and quick takes. <a href="{INSTAGRAM}" rel="noopener">See them on Instagram @picklebrx</a>.</div>'
write("videos.html", page("Pickleball paddle video reviews | Pickleball Rx", f'''
<div class="wrap"><section>
  <h1 class="page-title">Videos</h1>
  <p class="section-lead">Paddle reviews, lab tests and on-court play. New videos show up here on their own a few hours after we post them.</p>
  <div class="btn-row" style="margin-bottom:24px"><a class="btn" href="{YOUTUBE}?sub_confirmation=1" rel="noopener">Subscribe on YouTube</a><a class="btn ghost" href="{INSTAGRAM}" rel="noopener">Follow @picklebrx</a></div>
  {vbody}
</section>
<section id="instagram" style="padding-top:0">
  <div class="section-head"><div><h2>Instagram</h2><p class="section-lead">Our latest posts from <a href="{INSTAGRAM}" rel="noopener">@picklebrx</a>.</p></div></div>
  {igbody}
</section></div>''', 0, "videos", desc="Pickleball paddle video reviews from the Pickleball Rx YouTube channel and Instagram: on-court play, X-ray breakdowns and spin tests.", crumbs=[("Videos", None)]))

# ---------- lab cross-links ----------


def slugify(t):
    import re
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


SPEC_LINKS = {  # spec card id -> (X-ray slug, spin table name, grit collection name)
    "rpm-jade": ("rpm-jade", "RPM Jade", "RPM Jade"),
    "luzz-cannon": ("luzz-cannon-xpp", "Luzz Cannon XPP", "Luzz Cannon XPP M1"),
    "sypik-triton": ("sypik-triton-5", None, "Sypik Triton 5"),
    "cpx-hyper": ("cpx-hyper-plus", None, "CPX Hyper+"),
    "luzz-glider": ("luzz-glider-2026", None, "Luzz Glider 2026"),
    "proton-coyote": ("proton-project-coyote", None, "Proton Project Coyote"),
    "gearbox-8m": ("gearbox-pressure-xm", "Gearbox Pressure X M", None),
    "gearbox-8e": ("gearbox-pressure-x-8e", "Gearbox Pressure XE", "Gearbox Pressure X 8E"),
    "pop-n-rush": ("pickle-poppers-pop-n-rush", "Pop N Rush", "Pickle Poppers Pop N Rush"),
    "bnb-loco": ("bread-butter-loco-2", "Bread & Butter Loco 2 Elongated", "Bread & Butter LOCO 2"),
    "arronax-boost-1": ("arronax-boost-1", "Arronax Boost", "Arronax Boost-1"),
    "gearbox-gbx-power": ("gearbox-gbx-power-v2", None, "Gearbox GBX Power"),
    "franklin-whip": ("franklin-dynasty-whip-16mm", None, None),
    "engage-axiom": ("engage-axiom-elongated", None, "Engage Axiom"),
    "luzz-inferno-2-m3": ("luzz-inferno-2-m3", None, "Luzz Inferno2 M3"),
    "thrive-ignite": ("thrive-ignite-elongated", None, "Thrive Ignite"),
    "pop-n-treasure": ("pickle-poppers-pop-n-treasure", None, "Pickle Poppers Pop n Treasure"),
    "luzz-glider-m1": ("luzz-glider-m1", None, "Luzz Glider M1 Gen 3"),
    "mehau-s6": ("mehau-s6", None, "Mehau S6"),
}


def lab_links(x):
    g, sp = LINKS.get(x["slug"], (None, None))
    out = []
    sc = next((c for c in SPECS if SPEC_LINKS.get(c["id"], (None,))[0] == x["slug"]), None)
    if sc:
        m = sc["measured"]
        out.append(f'<tr><th>Measured (Spec Lab)</th><td><a href="../specs.html#{sc["id"]}">Swing weight {m["swingWeight"]}, twist weight {m["twistWeight"]:.2f}, {m["staticWeightOz"]:.2f} oz</a></td></tr>')
    if g:
        gi = next((i for i in LABS["grit"] if i["name"] == g), None)
        if gi: out.append(f'<tr><th>Face surface (Grit Lab)</th><td><a href="../grit.html#{slugify(g)}">{e(gi["surface"])}</a></td></tr>')
    if sp:
        si = next((i for i in LABS["spin"] + LABS["spin_extra"] if i["paddle"] == sp), None)
        if si: out.append(f'<tr><th>Spin (Spin Lab)</th><td><a href="../spin.html#{slugify(sp)}">{si["avg"]:,} RPM average, {si["top"]:,} highest</a> <span class="muted">({e(si["condition"])})</span></td></tr>')
    cn = _cannon_for(x["slug"])
    if cn: out.append(f'<tr><th>Spin (ball cannon)</th><td><a href="../spin.html#{slugify(cn["paddle"])}">about {cn["adj_avg"]:,} RPM average of best 3, about {cn["adj_top"]:,} highest</a> <span class="muted">(estimate, adjusted to 40 mph and 30&deg;; measured {cn["avg"]:,} and {cn["top"]:,}; not comparable with our ball machine results)</span></td></tr>')
    return "".join(out)


# ---------- X-Ray Rx (lab) ----------
XRAY_DISCLAIMER = "Labels are our read of the X-ray, not a cutaway. Measurements are approximate."


def xray_img(slug, view):
    for ext in ("jpg", "jpeg", "png", "webp"):
        rel = f"assets/xray/{slug}-{view}.{ext}"
        if os.path.exists(os.path.join(OUT, rel)):
            return rel
    return ""


XTAG_LABEL = {"honeycomb": "Honeycomb", "carbon": "Carbon ribs", "foam": "Full foam", "epp": "EPP", "mpp": "MPP", "floating": "Floating core", "voids": "Voids"}
XTAG_N = {t: sum(1 for x in XRAY if t in x["tags"]) for t in XTAG_LABEL}


def xray_card(x, depth):
    r = "../" * depth
    img = xray_img(x["slug"], "labeled") or xray_img(x["slug"], "clean")
    thumb = f'<img src="{r}{img}" alt="{e(x["name"])} X-ray" loading="lazy" style="aspect-ratio:4/3;object-fit:cover;border-radius:10px">' if img else '<div class="lab-ph" style="border-radius:10px">X-ray image coming soon</div>'
    # Core badges link to the X-Ray Rx list filtered by that core (lab.html?core=honeycomb).
    tags = "".join(f'<a class="badge xtag" href="{r}lab.html?core={t}#all-xrays" data-t="{t}" title="Show all {e(XTAG_LABEL[t].lower())} paddles">{e(t)}</a>' for t in x["tags"])
    if x["unreleased"]: tags += '<span class="tag">Unreleased</span>'
    if x["reel"]: tags += '<span class="badge">Reel</span>'
    summary = e(x["core"]) if x["core"] else '<span class="muted">Findings coming soon</span>'
    return f'''<article class="card xcard" data-tags="{" ".join(x["tags"])}" data-name="{e(x["name"].lower())} {e(x["brand"].lower())} {e(x["slug"].replace("-", " "))}" data-title="{e(x["name"])}" data-core="{e(x["core"])}" data-center="{"Honeycomb center" if "honeycomb" in x["tags"] else "Carbon rib center" if "carbon" in x["tags"] else "Foam center"}" data-href="{r}xray/{x["slug"]}.html">
  <a href="{r}xray/{x["slug"]}.html">{thumb}</a>
  <div class="badges">{tags}</div>
  <h3><a href="{r}xray/{x["slug"]}.html">{e(x["name"])}</a></h3>
  <p style="font-size:.93rem">{summary}</p>
  <a class="more" href="{r}xray/{x["slug"]}.html">See inside &rarr;</a>
</article>'''


reels = [x for x in XRAY if x["reel"]]
reel_items = "".join(f'<li><a href="xray/{x["slug"]}.html"><strong>{e(x["reel"].split(":")[0])}</strong></a>{(": " + e(x["reel"].split(":",1)[1].strip())) if ":" in x["reel"] else ""}</li>' for x in sorted(reels, key=lambda x: x["reel"]))
write("lab.html", page(f"Pickleball Paddle X-Rays: See Inside {len(XRAY)} Paddles | Pickleball Rx", f'''
<section class="hero" style="padding:44px 0"><div class="wrap" style="grid-template-columns:1fr">
  <div>
    <span class="tag">X-Ray Rx</span>
    <h1>What's <em>inside</em> {len(XRAY)} pickleball paddles.</h1>
    <p>We X-ray each paddle and label what's inside: core, perimeter ring, inserts and handle, alongside the published specs and where they came from.</p>
    <div class="xfind" role="search">
      <label for="x-q">Find a paddle's X-ray</label>
      <div class="xfind-box">
        <input type="search" id="x-q" placeholder="Type a paddle or brand, like Jade or Perseus" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="go" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="x-sugg">
        <ul id="x-sugg" class="xfind-list" role="listbox" hidden></ul>
      </div>
    </div>
    <p style="font-size:.95rem;margin:0">{XRAY_DISCLAIMER} <a href="disclaimers.html#xray">Disclaimers</a>.</p>
  </div>
</div></section>
<div class="wrap">
<section>
  <div class="tools">
    <div class="tool"><div class="ico">8</div><h3>Honeycomb cells are about 7 to 8.5 mm</h3><p>Nearly every honeycomb core we've measured falls in that range. The Vanwin Alpha Control, the 11SIX24 Hurache-X Alpha Pro Power, the Luzz Glider M1 (all about 10 mm) and the Engage Axiom Elongated (about 10.3 mm) are the only large-cell paddles so far.</p><a class="more xtag" href="?core=honeycomb#all-xrays" data-t="honeycomb">See all {XTAG_N["honeycomb"]} honeycomb paddles &rarr;</a></div>
    <div class="tool"><div class="ico">F</div><h3>Foam has taken over</h3><p>{sum(1 for x in XRAY if "foam" in x["tags"])} of {len(XRAY)} paddles have no honeycomb in the face: full foam cores (EPP, MPP, EVA or dual-density), usually inside a denser perimeter ring.</p><a class="more xtag" href="?core=foam#all-xrays" data-t="foam">See all {XTAG_N["foam"]} full foam paddles &rarr;</a></div>
    <div class="tool"><div class="ico">R</div><h3>Rings range from about 7 to 28 mm</h3><p>Perimeter rings vary a lot, from about 7 to 8 mm (Jelly Bean 2, Kamito Dominus) to 26 to 28 mm (Facolos Elite X 2.0, Luzz Inferno 2).</p></div>
  </div>
</section>
<section style="padding-top:0">
  <div class="section-head" id="all-xrays"><div><h2>All X-rayed paddles</h2><p class="section-lead">Tap a core type to see every paddle built that way, or use the search at the top of the page. Core type goes by what fills the center of the face: a honeycomb center counts as honeycomb even with a foam ring around it.</p></div></div>
  <div class="chips" id="x-chips">
    <button aria-pressed="true" data-t="" data-label="">All <span class="n">{len(XRAY)}</span></button>{"".join(f'<button aria-pressed="false" data-t="{t}" data-label="{e(XTAG_LABEL[t] if XTAG_LABEL[t].isupper() else XTAG_LABEL[t].lower())}">{e(XTAG_LABEL[t])} <span class="n">{XTAG_N[t]}</span></button>' for t in XTAG_LABEL if XTAG_N[t])}
  </div>
  <p class="count" id="x-count"></p>
  <div class="grid" id="x-grid">{"".join(xray_card(x, 0) for x in XRAY)}</div>
</section>
<section>
  <div class="social-band"><div><h2>The X-Ray Rx reel series</h2><p>Short vertical episodes on Instagram, one paddle at a time.</p>
  <ul style="color:#c9d3ea;margin:12px 0 0;padding-left:18px">{reel_items.replace('<a ', '<a style="color:#fcb92d" ')}</ul></div>
  <div class="btn-row"><a class="btn yellow" href="{INSTAGRAM}" rel="noopener">Watch on Instagram</a></div></div>
</section>

</div>''', 0, "lab", desc=f"X-rays of {len(XRAY)} pickleball paddles, labeled: core, edge ring, foam, inserts and handle. See what's inside your paddle before you buy.", crumbs=[("X-Ray Rx", None)]))

TENNIS_ELBOW = "best-pickleball-paddles-for-tennis-elbow.html"
BRAND_SPOTLIGHT = {"Grit": "grit-pickleball.html", "Evolv": "evolv-pickleball.html", "Gearbox": "gearbox-pickleball.html", "FLiK": "flik-pickleball.html", "Witness": "witness-pickleball.html"}


_cmp_data = json.load(open(os.path.join(ROOT, "data", "comparisons.json")))
COMPARISONS, CMP_NAMES, _XBY = _cmp_data["pairs"], _cmp_data["names"], {x["slug"]: x for x in XRAY}
cmp_title = lambda p: f"{CMP_NAMES[p['a']]} vs {CMP_NAMES[p['b']]}"
cmp_path = lambda p: slugify(cmp_title(p)) + ".html"


def _spin_for(slug):
    sp = LINKS.get(slug, (None, None))[1]
    return next((i for i in LABS["spin"] + LABS["spin_extra"] if i["paddle"] == sp), None) if sp else None


def _xray_labs(x):
    """Short names of the tests this paddle has results for, for its page title."""
    out = []
    if any(SPEC_LINKS.get(c["id"], (None,))[0] == x["slug"] for c in SPECS): out.append("Swing Weight")
    if _spin_for(x["slug"]) or _cannon_for(x["slug"]): out.append("Spin")
    if _arm_for(x["slug"]): out.append("Arm Score")
    return out


def _xray_title(x):
    """'<Paddle> Review & X-Ray: Core, Spin, Specs | Pickleball Rx', trimmed to stay readable in Google."""
    parts = ["Core"] + _xray_labs(x) + ["Specs"]
    while len(parts) > 2 and len(f"{x['name']} Review & X-Ray: {', '.join(parts)}") > 62:
        parts.pop(-2)
    return f"{x['name']} Review & X-Ray: {', '.join(parts)} | Pickleball Rx"


def _xray_summary(x):
    """A plain-language paragraph built only from the paddle's own data."""
    shape = "" if "assum" in (x.get("size") or "") else next((w for w in ("Elongated", "Hybrid", "Widebody", "Standard") if w.lower() in (x.get("size") or "").lower()), "")
    thick = x["thickness"] if _re_seo.fullmatch(r"\d+(\.\d+)? mm", x.get("thickness") or "") else ""
    desc_words = " ".join(w for w in (thick, shape.lower()) if w)
    art = "an" if desc_words[:1].lower() in "aeiou8" and desc_words else "a"
    bits = [f"The {x['name']} is {art} {desc_words + ' ' if desc_words else ''}pickleball paddle from {x['brand']}."]
    if x.get("core"): bits.append(f"Our X-ray shows the core: {x['core']}.")
    if x.get("ring"): bits.append(f"Perimeter: {x['ring']}.")
    if x.get("face"): bits.append(f"Face: {x['face']}.")
    if x.get("weight"): bits.append(f"Weight: {x['weight']}.")
    si = _spin_for(x["slug"])
    if si: bits.append(f"In our Spin Lab it averaged {si['avg']:,} RPM (best {si['top']:,} RPM).")
    cn = _cannon_for(x["slug"])
    if cn: bits.append(f"On our ball cannon, its best 3 hits averaged about {cn['adj_avg']:,} RPM adjusted to 40 mph and 30° (an estimate; {cn['avg']:,} RPM as measured).")
    a = _arm_for(x["slug"])
    if a: bits.append(f"Its Arm Score is {a['score']} (reference paddle = 100; higher is easier on the arm){' on a used paddle' if a.get('used') else ''}.")
    return " ".join(bits)


for x in XRAY:
    lab_img = xray_img(x["slug"], "labeled")
    main_fig = (f'<figure class="lab-item" style="margin-top:12px"><a href="../{lab_img}"><img src="../{lab_img}" alt="{e(x["name"])} labeled X-ray with spec panel" style="aspect-ratio:auto;object-fit:contain;background:#fff"></a><figcaption><strong>Labeled X-ray</strong> &middot; tap to open full size</figcaption></figure>'
                if lab_img else '<div class="lab-ph" style="border-radius:14px;margin-top:12px">Labeled X-ray coming soon</div>')
    clean_img = xray_img(x["slug"], "clean")
    clean_fig = (f'<h3 style="margin-top:26px">Clean X-ray</h3><p class="muted" style="margin:0">The same X-ray with no labels, so you can read it yourself.</p>'
                 f'<figure class="lab-item" style="margin-top:12px;max-width:520px"><a href="../{clean_img}"><img src="../{clean_img}" alt="{e(x["name"])} clean X-ray, no labels" loading="lazy" style="aspect-ratio:auto;object-fit:contain;background:#000"></a><figcaption><strong>Clean X-ray</strong> &middot; tap to open full size</figcaption></figure>'
                 if clean_img else "")
    head_rows = [("Core", x["core"]), ("Cells", x["cell_size"]), ("Perimeter", x["ring"]), ("Thickness", x["thickness"])]
    spec_rows = "".join(f'<tr><th>{e(k)}</th><td>{e(v) if v else "<span class=muted>Not listed</span>"}</td></tr>' for k, v in x["specs"])
    review = next((p for p in PADDLES if p["name"].lower() == x["name"].lower()), None)
    same_brand = [o for o in XRAY if o["brand"] == x["brand"] and o["slug"] != x["slug"]]
    unrel = '<div class="note"><strong>Unreleased paddle.</strong> No maker specs are published yet, so some values are inferred from the X-ray.</div>' if x["unreleased"] else ""
    ll = lab_links(x)
    _a = _arm_for(x["slug"])
    if _a: ll += f'<tr><th>Arm comfort (Arm Score)</th><td><a href="../arm-score.html#{arm_anchor(_a)}">Arm Score {_a["score"]}</a> <span class="muted">(reference = 100, higher is easier on the arm{", used paddle" if _a.get("used") else ""})</span></td></tr>'
    _more = [("../lab.html?core=" + t + "#all-xrays", f"All {XTAG_LABEL[t] if XTAG_LABEL[t].isupper() else XTAG_LABEL[t].lower()} paddles we've X-rayed") for t in x["tags"][:2]]
    if x["brand"] in BRAND_SPOTLIGHT: _more.append(("../" + BRAND_SPOTLIGHT[x["brand"]], f"{x['brand']} brand spotlight"))
    if any(c["brand"].lower() == x["brand"].lower() for c in CODES): _more.append(("../" + code_page(x["brand"]), f"{x['brand']} discount code"))
    _more += [("../" + cmp_path(p), cmp_title(p)) for p in COMPARISONS if x["slug"] in (p["a"], p["b"])]
    _more += [("../" + TENNIS_ELBOW, "Best paddles for tennis elbow (measured)"), ("../finder.html", "Get your paddle Rx (paddle finder)")]
    for _img in (lab_img, clean_img):
        if _img: SITEMAP_IMAGES.setdefault(f"xray/{x['slug']}.html", []).append(_abs(_img))
    write(f"xray/{x['slug']}.html", page(_xray_title(x), f'''
<div class="review-hero"><div class="wrap">
  <div>
    {f'<img class="product-shot" src="../{product_photo(x["slug"])}" alt="{e(x["name"])}" width="120" height="180">' if product_photo(x["slug"]) else ""}
    <div class="crumbs"><a href="../lab.html">X-Ray Rx</a> / {e(x["brand"])}</div>
    <h1>{e(x["name"])} review: X-ray and lab results</h1>
    <p class="muted" style="margin:0 0 14px">{e(x["core"])}. {e(x["ring"])}.</p>
    <div class="badges">{"".join(f'<a class="badge xtag" href="../lab.html?core={t}#all-xrays" title="Show all {e(XTAG_LABEL[t].lower())} paddles">{e(t)}</a>' for t in x["tags"])}{'<span class="tag">Unreleased</span>' if x["unreleased"] else ""}</div>
    <div class="btn-row" style="margin-top:16px"><a class="btn" href="#xray">See the X-ray</a>{f'<a class="btn ghost" href="../reviews/{review["slug"]}.html">Read the full review</a>' if review else ""}</div>
  </div>
  <div class="scorecard">
    <div style="font-weight:800;color:#fcb92d;margin-bottom:6px">What's inside</div>
    <table style="width:100%;border-collapse:collapse;font-size:.93rem">{"".join(f'<tr><td style="padding:6px 0;color:#c9d3ea;width:34%;vertical-align:top">{k}</td><td style="padding:6px 0">{e(v) if v else "&ndash;"}</td></tr>' for k, v in head_rows)}</table>
  </div>
</div></div>
<div class="wrap" style="padding-top:30px;padding-bottom:20px">
  {unrel}
  <h2 style="margin-top:0">Quick take</h2>
  <p>{e(_xray_summary(x))}</p>
  {code_box(x["brand"], 1)}
  {('<h2>Colorways</h2><div class="colorways">' + "".join(f'<figure><img src="../assets/paddles/product/{x["slug"]}{"-" + c if c else ""}.jpg" alt="{e(x["name"])}, {e(lbl)}" width="200" height="300" loading="lazy"><figcaption>{e(lbl)}</figcaption></figure>' for c, lbl in COLORWAYS[x["slug"]]) + '</div>') if x["slug"] in COLORWAYS else ""}
  <h2 id="xray">The X-ray</h2>
  <p class="muted" style="margin:0">{XRAY_DISCLAIMER} <a href="../disclaimers.html#xray">Disclaimers</a>.</p>
  {main_fig}
  {clean_fig}
  <h2 style="margin-top:34px">Specs</h2>
  <table class="specs">{spec_rows}</table>
  <p class="muted" style="font-size:.85rem;margin-top:8px">{e(x["sources"])}. Ring widths are measured from the X-ray, so they are estimates (&asymp;).</p>
  {('<h2 style="margin-top:34px">From our other labs</h2><table class="specs">' + ll + '</table>') if ll else ""}
  {f'<h2 style="margin-top:34px">Watch the reel</h2><p>{e(x["reel"].rstrip("."))}{"" if x["reel"].endswith("?") else "."} <a href="{INSTAGRAM}" rel="noopener">See it on Instagram @picklebrx</a>.</p>' if x["reel"] else ""}
  {f'<h2 style="margin-top:34px">More from {e(x["brand"])}</h2><div class="grid">' + "".join(xray_card(o, 1) for o in same_brand) + '</div>' if same_brand else ""}
  <h2 style="margin-top:34px">Keep exploring</h2>
  <ul>{"".join(f'<li><a href="{h}">{e(t)}</a></li>' for h, t in _more)}</ul>
  <p style="margin-top:30px"><a href="../lab.html">&larr; All X-rayed paddles</a></p>
</div>''', 1, "lab", desc=(f"{x['name']} review and X-ray: see inside this {x['brand']} pickleball paddle. {x['core'] + ' core' if x['core'] else 'Labeled core'}, edge ring and handle" + (f", plus {', '.join(_xray_labs(x)).lower().replace('arm score', 'Arm Score')} results" if _xray_labs(x) else ", plus specs") + "."), og_type="article", image=(xray_img(x['slug'], 'labeled') or xray_img(x['slug'], 'clean') or product_photo(x['slug']) or None), image_alt=f"{x['name']} pickleball paddle X-ray", crumbs=[("X-Ray Rx", "lab.html"), (x['name'], None)], schema=[{"@type": "Article", "headline": f"{x['name']} review: X-ray and lab results", "about": {"@type": "Product", "name": x['name'], "brand": {"@type": "Brand", "name": x['brand']}, "category": "Pickleball paddle"}, "author": {"@id": f"{SITE_URL}/#organization"}, "publisher": {"@id": f"{SITE_URL}/#organization"}, "mainEntityOfPage": {"@id": "__PAGE_URL__#webpage"}, "image": _abs(xray_img(x['slug'], 'labeled') or xray_img(x['slug'], 'clean') or OG_IMAGE)}]))


# Renamed X-ray pages: keep the old URL working (meta refresh + canonical, no sitemap entry).
XRAY_MOVED = {"li-ning-hyper-power-90s": "li-ning-hyperpower-90c"}  # the "90S" was the HyperPower 90C (2026-11-28)
for _old, _new in XRAY_MOVED.items():
    write(f"xray/{_old}.html", f'<!doctype html><meta charset="utf-8"><title>Moved | Pickleball Rx</title><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={_new}.html"><link rel="canonical" href="{SITE_URL}/xray/{_new}.html"><a href="{_new}.html">This page moved</a>')

# ---------- Grit Lab ----------
GRIT_DISCLAIMER = "Microscope images were taken on an Elikliv 4K digital microscope and, from December 2026, a Hayear 4K stereo zoom microscope. Wear percentages are conservative visual estimates comparing each paddle's hitting zone with its own low-contact throat under matched zoom and lighting. They are not profilometer measurements, and results vary with play style, ball and court surface. Surface names are as published by each brand."


def grit_img(name):
    for ext in ("jpg", "jpeg", "png", "webp"):
        rel = f"assets/grit/{slugify(name)}.{ext}"
        if os.path.exists(os.path.join(OUT, rel)):
            return rel
    return ""


NOT_USAP = '<span class="tag" style="background:#fde2e2;color:#8a1c1c">Not USAP approved</span>'
grit_cards = "".join(
    f'<figure class="lab-item" id="{slugify(g["name"])}">' +
    (f'<a href="{grit_img(g["name"])}"><img src="{grit_img(g["name"])}" alt="{e(g["name"])} face under the microscope, M lens" loading="lazy"></a>' if grit_img(g["name"]) else '<div class="lab-ph">Microscope image coming soon</div>') +
    f'<figcaption>' + (f'<img class="product-thumb" src="{product_photo(NAME_PHOTO[g["name"]])}" alt="{e(g["name"])}" width="40" height="60" loading="lazy">' if product_photo(NAME_PHOTO.get(g["name"], "")) else "") +
    f'<span class="muted" style="font-size:.78rem">#{i + 1}</span> <strong style="color:var(--ink)">{e(g["name"])}</strong><br>{e(g["surface"])}' +
    (f' {NOT_USAP}' if g["name"].startswith("Grit E1") else "") + '</figcaption></figure>'
    for i, g in enumerate(LABS["grit"]))
wear_rows = "".join(f'<tr><td><strong>{e(w["paddle"])}</strong></td><td>{e(w["use"])}</td><td><strong>{e(w["result"])}</strong>{("<br><span class=muted>" + e(w["notes"]) + "</span>") if w["notes"] else ""}</td></tr>' for w in LABS["wear"])
cmp_cards = "".join(f'<div class="tool"><h3>{e(c["title"])}</h3><p>{e(c["text"])}</p></div>' for c in LABS["compare"])
note_cards = "".join(f'<div class="tool"><h3>{e(n["paddle"])}</h3><p>{e(n["text"])}</p></div>' for n in LABS["grit_notes"])


def card_fig(name, caption, alt):
    src = f"assets/grit/cards/{name}"
    if not os.path.exists(os.path.join(OUT, src)):
        return ""
    view = os.path.splitext(src)[0] + "-view.webp"  # optional lighter copy for the page; tapping still opens the full file
    shown = view if os.path.exists(os.path.join(OUT, view)) else src
    return f'<figure class="lab-item"><a href="{src}"><img src="{shown}" alt="{e(alt)}" loading="lazy" style="aspect-ratio:auto;object-fit:contain;background:#fff"></a><figcaption>{caption}</figcaption></figure>'


def gallery(items, min_w=300):
    figs = "".join(card_fig(*i) for i in items)
    return f'<div class="lab-grid" style="grid-template-columns:repeat(auto-fill,minmax({min_w}px,1fr));margin-top:18px;align-items:start">{figs}</div>' if figs else ""


# The grid image can lag the collection: use the newest all-<N>-grit.jpg and say how many it shows.
_grids = sorted((int(m.group(1)), f) for f in os.listdir(os.path.join(OUT, "assets/grit/cards")) for m in [re.match(r"all-(\d+)-grit\.jpg$", f)] if m)
GRID_N, GRID_IMG = _grids[-1] if _grids else (len(LABS['grit']), f"all-{len(LABS['grit'])}-grit.jpg")
_grid_more = "" if GRID_N >= len(LABS['grit']) else f" &middot; #{GRID_N + 1}{'' if len(LABS['grit']) == GRID_N + 1 else '&ndash;' + str(len(LABS['grit']))} {'is' if len(LABS['grit']) == GRID_N + 1 else 'are'} in the newest cards below"
collection_fig = card_fig(GRID_IMG, f"<strong>{'All ' if GRID_N >= len(LABS['grit']) else 'The first '}{GRID_N} paddles</strong> &middot; same 4K microscope, M lens{_grid_more} &middot; tap to open full size", f"Grid of {GRID_N} paddle faces under the microscope")
new_gallery = gallery([
    ("card-enhance-echo.jpg", "<strong>Enhance Echo</strong> &middot; ArmorGrit durable grit, Lapsun 4K", "Enhance Echo fine grit specks over a peel-ply carbon weave under the microscope"),
    ("card-friday-aura-pro-tour-beta.jpg", "<strong>Friday Aura Pro Tour (beta)</strong> &middot; raw carbon + durable grit, Hayear 4K", "Friday Aura Pro Tour beta durable grit particles on a raw carbon weave under the microscope"),
    ("card-mehau-s6.jpg", "<strong>Mehau S6</strong> &middot; Flowgrit durable grit, Hayear 4K", "Mehau S6 Flowgrit textured coat over a tight carbon weave under the microscope"),
    ("card-luzz-glider-m1-gen-3.jpg", "<strong>Luzz Glider M1 Gen 3</strong> &middot; Black SiC grit, Hayear 4K", "Luzz Glider M1 Gen 3 black silicon carbide crystals on a carbon weave under the microscope"),
    ("card-pop-n-treasure.jpg", "<strong>Pickle Poppers Pop N Treasure</strong> &middot; peel ply + spray-on grit, Hayear 4K", "Pickle Poppers Pop N Treasure peel-ply finish with spray-on grit under the microscope"),
    ("card-thrive-ignite.jpg", "<strong>Thrive Ignite</strong> &middot; Clear Fusion Grit, Hayear 4K", "Thrive Ignite clear grit over T700 carbon under the microscope"),
    ("card-grit-e2cf.jpg", '<img class="product-thumb" src="assets/paddles/product/grit-e2-cf.jpg" alt="Grit E2CF" width="40" height="60" loading="lazy"><strong>Grit Pickleball E2CF</strong> &middot; carbon weave, Hayear 4K', "Grit Pickleball E2CF carbon weave under the microscope"),
    ("card-rpm-q2.jpg", "<strong>RPM Q2 (16mm)</strong> &middot; CarbonBite surface, M lens", "RPM Q2 CarbonBite surface under the microscope"),
    ("card-luzz-inferno2-m3.jpg", "<strong>Luzz Inferno2 M3</strong> &middot; Aero-Green SiC, M lens", "Luzz Inferno2 M3 green silicon carbide crystals under the microscope"),
    ("card-slapp-sho.jpg", "<strong>Slapp Sho</strong> &middot; 3K woven carbon fiber, M lens", "Slapp Sho 3K carbon weave under the microscope"),
    ("card-gearbox-gbx-power-v1.jpg", "<strong>Gearbox GBX Power V1 (Gen 3)</strong> &middot; T700 carbon, L lens", "Gearbox GBX Power V1 T700 carbon weave under the microscope"),
    ("card-arronax-kvl-005-starry.jpg", "<strong>Arronax KVL 005 Starry Series</strong> &middot; GritBite coating, M lens", "Arronax KVL 005 Starry Series GritBite surface under the microscope"),
    ("card-engage-axiom.jpg", "<strong>Engage Axiom</strong> &middot; Durable Grit Carbon Fiber, M lens", "Engage Axiom Durable Grit surface under the microscope"),
    ("card-gearbox-gbx-power.jpg", "<strong>Gearbox GBX Power</strong> &middot; SpinLock grit, M lens", "Gearbox GBX Power SpinLock grit under the microscope"),
    ("card-gearbox-gbx-power-lm.jpg", "<strong>Gearbox GBX Power</strong> &middot; SpinLock grit, L and M lenses", "Gearbox GBX Power at the L and M lenses"),
    ("card-diadem-edge-blucore.jpg", "<strong>Diadem Edge BluCore</strong> &middot; Triaxial 3D 18K carbon, M lens", "Diadem Edge BluCore triaxial carbon surface under the microscope"),
    ("card-diadem-edge-blucore-lm.jpg", "<strong>Diadem Edge BluCore</strong> &middot; L and M lenses", "Diadem Edge BluCore at the L and M lenses"),
    ("card-arronax-boost-1.jpg", "<strong>Arronax Boost-1</strong> &middot; GritBite surface, M lens", "Arronax Boost-1 GritBite surface under the microscope"),
    ("card-volair-cmd.jpg", "<strong>Volair CMD</strong> &middot; HexGrit (licensed from 11SIX24)", "Volair CMD HexGrit surface under the microscope"),
    ("card-arronax-kvl-005.jpg", "<strong>Arronax KVL 005</strong> &middot; T800 carbon, peel-ply texture", "Arronax KVL 005 peel-ply surface under the microscope"),
    ("card-rpm-friction-pro-v2.jpg", "<strong>RPM Friction Pro V2</strong> &middot; CarbonBite surface, M lens", "RPM Friction Pro V2 CarbonBite surface under the microscope"),
    ("card-rpm-friction-pro-v2-lm.jpg", "<strong>RPM Friction Pro V2</strong> &middot; CarbonBite surface, L and M lenses", "RPM Friction Pro V2 at the L and M lenses"),
    ("card-li-ning-90c.jpg", "<strong>Li-Ning HyperPower 90C (14mm)</strong> &middot; micro-sanding finish", "Li-Ning HyperPower 90C surface under the microscope"),
    ("card-loco2-l.jpg", "<strong>Bread &amp; Butter LOCO 2</strong> &middot; Space Dust Grit, L lens", "Bread and Butter LOCO 2 at the L lens"),
    ("card-loco2-m.jpg", "<strong>Bread &amp; Butter LOCO 2</strong> &middot; Space Dust Grit, M lens", "Bread and Butter LOCO 2 at the M lens"),
], 260)
starry_gallery = gallery([
    ("ig-kvl005-starry-1.jpg", "Arronax KVL 005 Starry Series &middot; M lens", "Arronax KVL 005 Starry Series GritBite coating, M lens"),
    ("ig-kvl005-starry-2.jpg", "Gold hex flakes &middot; close-up", "Arronax KVL 005 gold hexagonal flakes, close-up"),
    ("ig-kvl005-starry-3.jpg", "White grit particles &middot; close-up", "Arronax KVL 005 white grit particles, close-up"),
    ("ig-kvl005-starry-4.jpg", "Starry Series (GritBite) vs peel-ply KVL 005", "Two Arronax KVL 005 surfaces compared"),
], 180)
axiom_gallery = gallery([
    ("ig-engage-axiom-1.jpg", "Engage Axiom &middot; L lens", "Engage Axiom face, L lens"),
    ("ig-engage-axiom-2.jpg", "Engage Axiom &middot; L lens", "Engage Axiom grit over the whole face, L lens"),
    ("ig-engage-axiom-3.jpg", "Engage Axiom &middot; M lens", "Engage Axiom multicolor crystals, M lens"),
    ("ig-engage-axiom-4.jpg", "Engage Axiom &middot; M lens", "Engage Axiom grit on the weave, M lens"),
    ("ig-engage-axiom-5.jpg", "Engage Axiom &middot; summary", "Engage Axiom summary card"),
], 180)
ig_gallery = gallery([
    ("ig-arronax-l-1.jpg", "Arronax Boost-1 &middot; L lens", "Arronax Boost-1 face, L lens"),
    ("ig-arronax-l-2.jpg", "Arronax Boost-1 &middot; L lens", "Arronax Boost-1 face, L lens"),
    ("ig-arronax-l-close-1.jpg", "Arronax Boost-1 &middot; L lens, close", "Arronax Boost-1 face, L lens close-up"),
    ("ig-arronax-l-close-2.jpg", "Arronax Boost-1 &middot; L lens, close", "Arronax Boost-1 face, L lens close-up"),
    ("ig-arronax-m-1.jpg", "Arronax Boost-1 &middot; M lens", "Arronax Boost-1 face, M lens"),
], 180)
wear_gallery = gallery([
    ("wear-rpm-jade-throat-center.jpg", "<strong>RPM Jade (SICmatrix)</strong> &middot; throat vs center", "RPM Jade throat versus center wear"),
    ("wear-rpm-jade-scan.jpg", "<strong>RPM Jade (SICmatrix)</strong> &middot; L lens scan summary", "RPM Jade L lens scan summary"),
])
cmp_gallery = gallery([
    ("cmp-look-alike-grits.jpg", "<strong>Look-alike grits</strong> &middot; HexGrit family, Pop N Rush vs J6CR, SpinLock family", "Look-alike grit surfaces compared"),
    ("cmp-loco2-vs-hexgrit-hayear.jpg", "<strong>LOCO 2 vs 11SIX24 HexGrit</strong> &middot; Hayear 4K follow-up, same light and zoom", "LOCO 2 versus HexGrit on the Hayear 4K microscope"),
    ("cmp-pop-n-rush-vs-j6cr.jpg", "<strong>Pop N Rush (MagmaGrit) vs Honolulu J6CR</strong> &middot; Hayear 4K, same zoom", "Pop N Rush versus Honolulu J6CR crystals"),
    ("layup-speed-up-tide.jpg", "<strong>Speed Up Tide</strong> &middot; carbon fiber layup, labeled", "Speed Up Tide carbon weave with labels"),
    ("cmp-loco2-vs-hexgrit.jpg", "<strong>LOCO 2 (Space Dust) vs 11SIX24 HexGrit</strong> &middot; L and M lenses", "LOCO 2 versus HexGrit comparison"),
    ("cmp-volair-vs-hexgrit.jpg", "<strong>Volair CMD vs 11SIX24 HexGrit</strong> &middot; L and M lenses", "Volair CMD versus HexGrit comparison"),
    ("cmp-rpm-jade-vs-friction-pro-v2.jpg", "<strong>RPM Jade (SICmatrix) vs Friction Pro V2 (CarbonBite)</strong> &middot; L and M lenses", "RPM Jade versus RPM Friction Pro V2 comparison"),
    ("cmp-grit-e1-cw-vs-tw.jpg", f"<strong>Grit E1 CW vs E1 TW</strong> {NOT_USAP}", "Grit E1 CW versus E1 TW comparison"),
    ("card-grit-e1-cw.jpg", f'<img class="product-thumb" src="assets/paddles/product/grit-e1-cw.jpg" alt="Grit E1 CW" width="40" height="60" loading="lazy">' + f"<strong>Grit E1 CW</strong> &middot; L and M lenses {NOT_USAP}", "Grit E1 CW under the microscope"),
    ("card-grit-e1-tw.jpg", f'<img class="product-thumb" src="assets/paddles/product/grit-e1-tw.jpg" alt="Grit E1 TW" width="40" height="60" loading="lazy">' + f"<strong>Grit E1 TW</strong> &middot; L and M lenses {NOT_USAP}", "Grit E1 TW under the microscope"),
])
# Grit in 3D: rotating 3D views made from 4K microscope photos (Siva's grit library, Dec 2026).
# (slug in assets/grit/3d/, name, surface, text, Grit Lab collection name to link to or None)
GRIT_3D = [
    ("pop-n-rush", "Pop N Rush", "MagmaGrit", "Tall, tightly packed clear crystals set in a pink-red resin. The most dramatic peaks in our collection: the grit stands well above the carbon weave.", "Pickle Poppers Pop N Rush"),
    ("luzz-cannon-xpp", "Luzz Cannon XPP", "Green SiC", "Large clear-to-green silicon carbide crystals that sit up like mounds on a coarser carbon weave.", "Luzz Cannon XPP M1"),
    ("honolulu-j6cr", "Honolulu J6CR", "Crystal Blue", "Clear, angular crystals scattered over a blue resin. Fewer crystals than Pop N Rush, but each one stands out as a distinct peak.", "Honolulu J6CR"),
    ("luzz-inferno2-m3", "Luzz Inferno2 M3", "Aero-Green SiC", "Angular green silicon carbide (Aero-Green SiC) spread evenly across the face, giving a field of small, sharp peaks.", "Luzz Inferno2 M3"),
    ("arronax-kvl-005-starry", "Arronax KVL 005 Starry Series", "Grit + gold flakes", "Scattered grit peaks across the weave. The gold flakes are decorative and lie flat, so we kept them flat in the 3D view.", "Arronax KVL 005 Starry Series"),
    ("rpm-jade", "RPM Jade", "SICmatrix", "A fine, dense texture with small SICmatrix crystals scattered across it. Peaks are short compared with the big-crystal grits.", "RPM Jade"),
    ("11six24-jelly-bean-2", "11SIX24 Jelly Bean 2", "HexGrit", "A fine, beaded texture: lots of small grit bumps spread across the weave rather than a few tall crystals.", "11SIX24 HexGrit"),
    ("bread-butter-loco-2", "Bread & Butter LOCO 2", "Space Dust", "A fine, beaded texture with small bumps, looking much like HexGrit under our microscope.", "Bread & Butter LOCO 2"),
    ("facolos-elite-x-v2", "Facolos Elite X V2.0", "TrueGrit", "Small grit points spread over the weave, giving a fine, even texture.", "Facolos TrueGrit"),
    ("gearbox-spinlock", "Gearbox SpinLock", "SpinLock", "Fine, dense grit packed low into the weave. Grip comes from many small points rather than a few tall crystals. SpinLock is the same grit on all Gearbox paddles.", ["Gearbox Pressure X 8E", "Gearbox GBX Power"]),
    ("aireo-cyclone", "Aireo Cyclone", "Nanograph", "A fine, even surface with very low relief and only a few tiny bumps.", None),
    ("evolv-carbonskyn", "Evolv CarbonSkyn", "CarbonSkyn", "A textured carbon surface with low, even relief across the whole weave and no tall peaks.", "Evolv"),
    ("speed-up-tide", "Speed Up Tide", "T700 carbon", "Raw T700 carbon weave texture. The relief comes from the weave itself; there are no grit peaks.", "Speed Up Tide"),
    ("grit-e2cf", "Grit E2CF", "Carbon fiber face", "Smooth weave relief: a plain carbon weave under a clear coat. The texture comes from the weave itself.", "Grit Pickleball E2CF"),
    ("rpm-friction-pro-v2", "RPM Friction Pro V2", "Fine textured coating", "A fine, even texture: a frosty, grainy coating over a plain carbon weave.", "RPM Friction Pro V2"),
    ("sypik-triton-5", "Sypik Triton 5", "Textured carbon face", "Raised, glossy squiggle ridges across the weave, the most textured of the coated faces.", "Sypik Triton 5"),
    ("grit-e1-tw", "Grit E1 TW", "Carbon + titanium weave", "Crisp weave relief. Grit describes the face as unidirectional carbon fiber woven with PET electroplated fiber (\"titanium\").", None),
    ("grit-e1-cw", "Grit E1 CW", "3K carbon weave", "Raised carbon fiber ridges stand up across every tow. The relief is turned up in this view to show them, so don't compare its peak height with the other paddles.", None),
    ("thrive-ignite", "Thrive Ignite", "Clear Fusion Grit", "A crisp plain T700 carbon weave under a clear, glassy coat. Thrive's Clear Fusion Grit is clear, so it shows as small glassy flecks rather than tall crystals.", "Thrive Ignite"),
    ("pop-n-treasure", "Pop N Treasure", "Peel ply + spray-on grit", "A rough, matte peel-ply finish over the carbon weave, with low, rounded spray-on grit bumps on top rather than tall crystals.", "Pickle Poppers Pop n Treasure"),
    ("luzz-glider-m1-gen-3", "Luzz Glider M1 Gen 3", "Black SiC grit", "Dark, angular black silicon carbide crystals rise from a plain carbon weave. The crystal edges sparkle under side light.", "Luzz Glider M1 Gen 3"),
    ("mehau-s6", "Mehau S6", "Flowgrit durable grit", "A tight carbon weave under a glossy, flowing textured coat. Fine ridges cover every tow, and side light shows dense sparkle points rather than tall crystals.", "Mehau S6"),
    ("friday-aura-pro-tour-beta", "Friday Aura Pro Tour (beta)", "Raw carbon + durable grit", "A raw carbon weave with shiny durable grit particles on the tows and in the resin gaps. The grit sparkles under side light.", "Friday Aura Pro Tour (beta)"),
    ("enhance-echo", "Enhance Echo", "ArmorGrit", "A peel-ply carbon face with an abrasive durability coating. Fine shiny grit specks sit on the tows, with dark patches in the low spots of the weave. Under the microscope it looks very similar to HexGrit and LOCO 2's Space Dust.", "Enhance Echo"),
]
GRIT_3D_DISCLAIMER = "3D illustrations made from microscope photos. Peak height is shaded from the image, not measured, and the views compare how the grit looks, not how it plays. Paddles shot at a different zoom (Inferno2 M3, Cannon XPP) should be compared by look, not crystal size. Grit E1 CW&rsquo;s relief is turned up to show its raised fibers."
_grit_collection = {g["name"] for g in LABS["grit"]}


def grit3d_card(i, item):
    slug, name, surface, text, coll = item
    base = f"assets/grit/3d/{slug}"
    if not os.path.exists(os.path.join(OUT, base + ".mp4")):
        return ""
    alt = f"3D microscope view of the {name} paddle face showing its {surface} grit."
    links = f'<a href="{base}.jpg">3D still</a>'
    colls = [c for c in (coll if isinstance(coll, list) else [coll]) if c in _grit_collection]
    for c in colls:
        links += f' &middot; <a href="#{slugify(c)}">Microscope photo' + (f' ({e(c)})' if len(colls) > 1 else '') + '</a>'
    return (f'<figure class="lab-item" id="3d-{slug}">'
            f'<video data-lazy-src="{base}.mp4" poster="{base}-poster.jpg" muted loop playsinline preload="none" width="540" height="960" aria-label="{e(alt)}"></video>'
            f'<figcaption><span class="muted" style="font-size:.78rem">#{i + 1}</span> <strong style="color:var(--ink)">{e(name)}</strong> &middot; {e(surface)}' + (f' {NOT_USAP}' if name.startswith("Grit E1") else "") +
            f'<p>{e(text)}</p><p style="font-size:.8rem">{links}</p></figcaption></figure>')


grit3d_cards = "".join(grit3d_card(i, g) for i, g in enumerate(GRIT_3D))
grit3d_all = "assets/grit/3d/grit-3d-all.jpg"
grit3d_section = "" if not grit3d_cards else f"""
<section id="grit-in-3d">
  <div class="section-head"><div><h2>Grit in 3D</h2><p class="section-lead">See paddle grit the way the ball feels it. We photograph each paddle face under a 4K microscope and turn the image into a rotating 3D view, so you can see which grits stand tall and which ones form a fine, even texture.</p></div></div>
  <div class="note">{GRIT_3D_DISCLAIMER}</div>
  <h3>How we make these</h3>
  <ul class="g3d-method">
    <li>Each paddle face is photographed under a 4K digital microscope (Hayear 4K, or Lapsun 4K for the Enhance Echo; Inferno2 M3 and Cannon XPP were shot at a different zoom).</li>
    <li>Crystals and grit particles are picked out from the weave by their shape, brightness and color; thin, straight fiber highlights are filtered out so they are not counted as grit.</li>
    <li>Decorative flakes (for example Arronax's gold flakes) are kept flat.</li>
    <li>The result is rendered as a slowly rotating 3D surface.</li>
  </ul>
  {f'<figure style="max-width:700px;margin:22px auto 6px"><a href="{grit3d_all}"><img src="{grit3d_all}" alt="Grid of 13 rotating 3D microscope views of pickleball paddle grit, from Pop N Rush&#39;s tall crystals to Speed Up Tide&#39;s raw carbon weave." width="1400" height="1678" loading="lazy" style="width:100%;height:auto;border-radius:10px"></a><figcaption class="muted" style="font-size:.88rem;margin-top:6px;text-align:center">The first 13 paddles in 3D, from the tallest crystals to the finest texture. All {len([g for g in GRIT_3D if os.path.exists(os.path.join(OUT, f"assets/grit/3d/{g[0]}.mp4"))])} are below.</figcaption></figure>' if os.path.exists(os.path.join(OUT, grit3d_all)) else ""}
  <h3 style="margin-top:22px">Tallest crystals to finest texture</h3>
  <div class="g3d-grid">{grit3d_cards}</div>
</section>"""
write("grit.html", page("Grit Lab: pickleball paddle grit under a microscope | Pickleball Rx", f"""
<section class="hero" style="padding:44px 0"><div class="wrap" style="grid-template-columns:1fr"><div>
  <span class="tag">Grit Lab</span>
  <h1>{len(LABS["grit"])} paddle faces under a <em>4K microscope</em>.</h1>
  <p>We photograph every paddle's surface up close, match it to the brand's own name for its grit, and track how it wears after real play.</p>
  {'<p><a class="btn" href="#grit-in-3d">New: see the grit in 3D &darr;</a></p>' if grit3d_cards else ''}
</div></div></section>
<div class="wrap">
<section>
  <h2>How we test</h2>
  <div class="tools">
    <div class="tool"><div class="ico">W</div><h3>4K microscopes</h3><p>Elikliv 4K digital microscope with three lenses for most of the collection. W: whole area. L: about 10 to 20 weave squares across. M: about 5 to 7 squares across, the standard lens for the collection. From December 2026 we also use a Hayear 4K stereo zoom microscope (0.7&ndash;4.5x) with a ring light. A few images come from a Lapsun 4K microscope, and their cards say so.</p></div>
    <div class="tool"><div class="ico">ID</div><h3>Surface ID</h3><p>Every surface is photographed, then matched to the brand's own published name for its grit, so labels reflect what the brand calls it.</p></div>
    <div class="tool"><div class="ico">%</div><h3>Wear against the throat</h3><p>The throat barely touches the ball, so it shows what the grit looked like new. We compare hitting zones to it at the same zoom and light, and judge only sharp frames from a full-face video scan.</p></div>
  </div>
  <p class="section-lead" style="margin-top:20px"><strong>What we've noticed so far:</strong> larger, coarser grit tends to feel sticky, while finer grit tends to feel softer and plusher. Big raised crystals take every hit directly, so they dull and chip fastest. Fine grit set inside the coating wears by slow polishing instead.</p>
</section>
<section style="padding-top:0">
  <div class="section-head"><div><h2>The grit collection</h2><p class="section-lead">{len(LABS["grit"])} paddles under the M lens. Surface names are as published by each brand.</p></div></div>
  {('<div style="max-width:620px;margin:0 auto 26px">' + collection_fig + '</div>') if collection_fig else ""}
  <h3>Each paddle up close</h3>
  <div class="lab-grid">{grit_cards}</div>
</section>{grit3d_section}
<section>
  <h2>Newest additions</h2>
  <div class="tools">{note_cards}</div>
  {new_gallery}
  {('<h3 style="margin-top:26px">Arronax KVL 005 Starry Series, more angles</h3>' + starry_gallery) if starry_gallery else ""}
  {('<h3 style="margin-top:26px">Engage Axiom, more angles</h3>' + axiom_gallery) if axiom_gallery else ""}
  {('<h3 style="margin-top:26px">Arronax Boost-1, more angles</h3>' + ig_gallery) if ig_gallery else ""}
</section>
<section>
  <h2>Wear studies</h2>
  <p class="section-lead">Conservative visual estimates, about &plusmn;10 points. Each paddle is compared with its own throat under matched light.</p>
  <div class="table-wrap"><table class="cmp" style="min-width:680px"><thead><tr><th>Paddle</th><th>Use</th><th>Result</th></tr></thead><tbody>{wear_rows}</tbody></table></div>
  {wear_gallery}
</section>
<section>
  <h2>Head-to-head surface comparisons</h2>
  <div class="tools">{cmp_cards}</div>
  {cmp_gallery}
  <p id="grit-e1" class="muted" style="font-size:.9rem;margin-top:12px">Grit E1 CW and E1 TW are recreational-play paddles that are not USA Pickleball approved.</p>
</section>
<section style="padding-top:0"><div class="note">{GRIT_DISCLAIMER} <a href="disclaimers.html#grit">Disclaimers</a>.</div></section>
</div>""", 0, "grit", desc=f"{len(LABS['grit'])} pickleball paddle faces under a 4K microscope: compare grit, texture and face materials, plus grit wear studies after real play.", image=f"assets/grit/cards/{GRID_IMG}", image_alt="Pickleball paddle faces under a 4K microscope", crumbs=[("Grit Lab", None)]))

# ---------- Spin Lab ----------
spin_all = LABS["spin"]
smax = max(r["top"] for r in spin_all)
def spin_thumb(name):
    ph = product_photo(NAME_PHOTO.get(name, ""))
    return f'<img class="product-thumb" src="{ph}" alt="" width="28" height="42" loading="lazy">' if ph else ""
def spin_row(i, r):
    flags = ""
    if r.get("usap") is False: flags += ' <span class="tag" style="background:#fde2e2;color:#8a1c1c">Not USAP approved</span>'
    if r.get("as_shot"): flags += ' <span class="muted" title="Shown as shot at about 37 to 38 mph, not speed-adjusted">&dagger;</span>'
    return (f'<tr id="{slugify(r["paddle"])}"><td class="num muted">{i}</td><td>{spin_thumb(r["paddle"])}<strong>{e(r["paddle"])}</strong>{flags}<br><span class="muted" style="font-size:.82rem">{e(r["condition"])}</span></td>'
            f'<td style="min-width:220px"><div style="display:flex;align-items:center;gap:8px"><span style="flex:1;height:12px;background:var(--line);border-radius:6px;overflow:hidden;display:block"><i style="display:block;height:100%;width:{r["avg"] / smax * 100:.1f}%;background:{"#c9ccd6" if r.get("usap") is False else "var(--yellow)"}"></i></span><b class="num">{r["avg"]:,}</b></div></td>'
            f'<td class="num">{r["top"]:,}</td></tr>')
spin_rows = "".join(spin_row(i + 1, r) for i, r in enumerate(spin_all))
extra_rows = "".join(f'<tr id="{slugify(r["paddle"])}"><td><strong>{e(r["paddle"])}</strong></td><td>{e(r["condition"])}</td><td class="num">{r["avg"]:,}</td><td class="num">{r["top"]:,}</td><td class="muted">{e(r["note"])}</td></tr>' for r in LABS["spin_extra"])
dur_summary = "".join(f'<tr><td><strong>{e(d["paddle"])}</strong></td><td>{e(d["time"])}</td><td>{e(d["result"])}</td><td><strong style="color:{"var(--good)" if d["good"] else "#b45309"}">{e(d["verdict"])}</strong></td></tr>' for d in LABS["durability"])
def dur_block(d):
    t = ""
    if d["table"]:
        t = '<div class="table-wrap" style="margin:10px 0"><table class="cmp" style="min-width:520px"><thead><tr>' + "".join(f"<th>{e(c)}</th>" for c in d["table"][0]) + "</tr></thead><tbody>" + \
            "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in row) + "</tr>" for row in d["table"][1:]) + "</tbody></table></div>"
    ph = product_photo(NAME_PHOTO.get(d["paddle"], ""))
    img = f'<img class="product-shot" src="{ph}" alt="{e(d["paddle"])}" width="96" height="144" style="float:right;margin:0 0 10px 16px">' if ph else ""
    fig = ""
    if d.get("image"):
        fig = (f'<figure style="clear:both;margin:16px 0 0;max-width:760px"><a href="{d["image"]}"><img src="{d["image"]}" alt="{e(d["paddle"])} spin durability test results card" width="{d.get("image_size", (1200, 928))[0]}" height="{d.get("image_size", (1200, 928))[1]}" loading="lazy" style="width:100%;height:auto;border:1px solid var(--line);border-radius:10px;background:#fff"></a>'
               f'<figcaption class="muted" style="font-size:.85rem;margin-top:6px">The results card as posted by Pickleball RX. Tap to enlarge.</figcaption></figure>')
    return f'<div class="card" id="dur-{slugify(d["paddle"])}" style="display:block">{img}<h3>{e(d["paddle"])} <span style="color:{"var(--good)" if d["good"] else "#b45309"};font-size:.9rem">&middot; {e(d["verdict"])}</span></h3>{t}<ul style="margin:0;padding-left:20px">' + "".join(f"<li>{e(n)}</li>" for n in d["notes"]) + f"</ul>{fig}</div>"
dur_blocks = "".join(dur_block(d) for d in LABS["durability"])
detail_rows = "".join(f'<tr><td><strong>{e(r["paddle"])}</strong></td><td>{e(r["condition"])}</td><td>{e(r["avg"])}</td><td>{e(r["top"])}</td><td>{e(r["rebound"])}</td><td>{e(r["date"])}</td></tr>' + (f'<tr><td colspan="6" class="muted" style="font-size:.88rem">{e(r["note"])}</td></tr>' if r["note"] else "") for r in LABS["spin_detail"])
def cannon_block(c):
    zones = "".join("<tr>" + "".join(f"<td>{e(str(v))}</td>" for v in z) + "</tr>" for z in c["zones"])
    w, h = c["image_size"]
    return (f'<div class="card" style="display:block;margin-top:20px"><h3>{e(c["paddle"])} spin: about {c["adj_avg"]:,} RPM</h3><p class="muted" style="margin-top:0">Tested {e(c["date"])}</p>'
            + "".join(f'<p style="margin:12px 0">{e(t)}</p>' for t in c["text"])
            + f"""<h4>Adjusted to 40 mph and 30&deg; (estimate)</h4>
  <table class="specs">
    <tr><th>Average of best 3 hits</th><td><strong>about {c["adj_avg"]:,} RPM</strong></td></tr>
    <tr><th>Likely range for that average</th><td>{c["adj_range"]} RPM</td></tr>
    <tr><th>Highest hit</th><td>about {c["adj_top"]:,} RPM</td></tr>
  </table>
  <p class="muted" style="font-size:.9rem;margin-top:10px">Calculated from hits measured at {c["impact"]}&deg;, not measured at 30&deg;. USA Pickleball's limit is 2,100 RPM. We don't say whether a paddle passes or fails; only USA Pickleball's lab can.</p>
  <h4 style="margin-top:22px">Measured, scaled to a 40 mph ball</h4>
  <table class="specs">
    <tr><th>Average of best 3 hits</th><td><strong>{c["avg"]:,} RPM</strong></td></tr>
    <tr><th>Average of best 5 hits</th><td>{c["best5"]:,} RPM</td></tr>
    <tr><th>Highest hit</th><td>{c["top"]:,} RPM</td></tr>
    <tr><th>Middle hit (median of {c["clean"]})</th><td>{c["median"]:,} RPM</td></tr>
    <tr><th>Rebound speed (median)</th><td>{c["rebound"]} mph</td></tr>
    <tr><th>Impact angle, ball to face</th><td>{c["impact"]}&deg;</td></tr>
    <tr><th>Launch angle off the face</th><td>about {c["launch"]}&deg;</td></tr>
    <tr><th>Grip number, upper and center face</th><td>{c["grip"]}</td></tr>
  </table>
  <h4 style="margin-top:22px">Where the ball landed</h4>
  <p class="muted" style="margin-top:0">Distance is measured along the face from the tip. These are measured figures, not adjusted for angle.</p>
  <div class="table-wrap" style="margin-top:10px"><table class="cmp" style="min-width:560px"><thead><tr><th>Zone</th><th>Hits</th><th>Spin, average</th><th>Rebound speed</th><th>Grip number</th></tr></thead><tbody>{zones}</tbody></table></div>
  <ul class="muted" style="font-size:.9rem;margin-top:16px">{"".join(f"<li>{e(n)}</li>" for n in c["notes"])}</ul>
  <figure style="margin:16px 0 0;max-width:760px"><a href="{c["image"]}"><img src="{c["image"]}" alt="{e(c["paddle"])} ball cannon spin test results card, with one hit shown every eighth frame" width="{w}" height="{h}" loading="lazy" style="width:100%;height:auto;border:1px solid var(--line);border-radius:10px;background:#fff"></a><figcaption class="muted" style="font-size:.85rem;margin-top:6px">The results card, showing the measured figures (not adjusted for angle). Tap to enlarge.</figcaption></figure></div>""")
cannon_rows = "".join(f'<tr id="{slugify(c["paddle"])}" style="scroll-margin-top:90px"><td>{spin_thumb(c["paddle"])}<a href="xray/{c["xray"]}.html"><strong>{e(c["paddle"])}</strong></a></td><td class="num"><b>~{c["adj_avg"]:,}</b></td><td class="num">~{c["adj_top"]:,}</td><td class="num">{c["avg"]:,}</td><td>{c["rebound"]} mph</td><td>{e(c["date"])}</td></tr>' for c in LABS["cannon"])
cannon_section = f"""<section id="ball-cannon">
  <h2>Ball cannon spin results</h2>
  <p class="section-lead">Our new rig fires the ball from a cannon, and spin is adjusted to a 40 mph ball at 30&deg;. The adjusted figures are estimates. <strong>Don't compare these with the ball machine table above.</strong> The setup is different, so this is its own list.</p>
  <div class="table-wrap"><table class="cmp" style="min-width:560px"><thead><tr><th>Paddle</th><th>Adjusted spin, best 3 (RPM)</th><th>Adjusted highest hit</th><th>Measured, best 3</th><th>Rebound speed</th><th>Test date</th></tr></thead><tbody>{cannon_rows}</tbody></table></div>
  {"".join(cannon_block(c) for c in LABS["cannon"])}
</section>"""
write("spin.html", page("Pickleball Paddle Spin Test Results: RPM Rankings | Pickleball Rx", f"""
<section class="hero" style="padding:44px 0"><div class="wrap" style="grid-template-columns:1fr"><div>
  <span class="tag">Spin Lab</span>
  <h1>Pickleball paddle spin, measured at <em>960 frames per second</em>.</h1>
  <p>We test a paddle, play it, then test it again. {len(spin_all) + len(LABS["spin_extra"]) + len(LABS["cannon"])} paddles measured so far, and {len(LABS["durability"])} re-tested after weeks or months of play.</p>
  <p><strong>New:</strong> <a href="#ball-cannon" style="color:var(--yellow)">{e(LABS["cannon"][-1]["paddle"])} on our ball cannon, about {LABS["cannon"][-1]["adj_avg"]:,} RPM adjusted</a></p>
</div></div></section>
<div class="wrap">
<section id="ball-machine">
  <div class="section-head"><div><h2>Ball machine spin results</h2><p class="section-lead">Same rig, same ball machine for every paddle in this table. Spin average is the average of each paddle's best hits, scaled to a 37.5 mph incoming ball. Updated {LABS["updated"]}.</p></div></div>
  <div class="table-wrap"><table class="db" style="min-width:600px"><thead><tr><th>#</th><th>Paddle</th><th>Spin, average (RPM)</th><th>Highest hit</th></tr></thead><tbody>{spin_rows}</tbody></table></div>
  <ul class="muted" style="font-size:.9rem;margin-top:12px">
    <li>Grit E1 TW and E1 CW are recreational-play paddles that are <strong>not USA Pickleball approved</strong>. They're shown for reference only, and are the highest spin recorded on this rig.</li>
    <li>&dagger; Shown as shot at about 37 to 38 mph, not speed-adjusted.</li>
    <li>USAP-approved paddles on this rig land between roughly 1,750 and 2,200 RPM.</li>
    <li>A few other paddles are still in testing. Results will be published once we understand what is going on.</li>
  </ul>
  <h3 style="margin-top:24px">Also tested</h3>
  <div class="table-wrap"><table class="cmp" style="min-width:640px"><thead><tr><th>Paddle</th><th>Condition</th><th>Spin, average</th><th>Highest hit</th><th>Note</th></tr></thead><tbody>{extra_rows}</tbody></table></div>
</section>
{cannon_section}
<section>
  <h2>Does the spin last?</h2>
  <p class="section-lead">The same paddles, re-tested after real play.</p>
  <div class="table-wrap"><table class="cmp" style="min-width:680px"><thead><tr><th>Paddle</th><th>Time in play</th><th>Result</th><th>Verdict</th></tr></thead><tbody>{dur_summary}</tbody></table></div>
  <div class="grid" style="grid-template-columns:minmax(0,1fr);margin-top:20px">{dur_blocks}</div>
</section>
<section>
  <h2>Single-paddle results in detail</h2>
  <div class="table-wrap"><table class="cmp" style="min-width:680px"><thead><tr><th>Paddle</th><th>Condition</th><th>Spin, average</th><th>Highest hit</th><th>Rebound speed</th><th>Test date</th></tr></thead><tbody>{detail_rows}</tbody></table></div>
</section>
<section id="method">
  <h2>How the tests work</h2>
  <h3>Ball cannon</h3>
  <p>The paddle is clamped in a vise, tilted 61&deg; from vertical, and a marked ball is fired at it from a cannon. We film from the side on a GoPro, 1080p at 960 frames per second, and read the spin frame by frame from the black lines on the ball. Measured results are scaled to a 40 mph incoming ball. The headline number is then adjusted to a 30&deg; impact angle, which makes it an estimate.</p>
  <h3 style="margin-top:24px">Ball machine</h3>
  <table class="specs">
    <tr><th>Paddle</th><td>Clamped in a vise, tilted back about 30 to 35&deg; from vertical</td></tr>
    <tr><th>Ball feed</th><td>Rallie ball machine, about 34 to 39 mph at the paddle</td></tr>
    <tr><th>Camera</th><td>GoPro, 1080p at 960 frames per second</td></tr>
    <tr><th>Ball</th><td>Marked with thick black lines so its rotation can be read</td></tr>
    <tr><th>Spin</th><td>Worked out from how far the markings turn between frames</td></tr>
    <tr><th>Speed adjustment</th><td>Every result is scaled to a 37.5 mph incoming ball (spin &times; 37.5 &divide; actual incoming speed)</td></tr>
    <tr><th>Target impact angle</th><td>Ball meets the face at about 34&deg;</td></tr>
    <tr><th>Hits counted</th><td>Face and throat hits; balls that hit the vise or miss are excluded</td></tr>
  </table>
  <h3 style="margin-top:24px">The three numbers we report</h3>
  <ul><li><strong>Spin (average):</strong> the average of the paddle's best hits (best 3 or best 5; the two differ by about 20 RPM).</li><li><strong>Top spin (highest hit):</strong> the single highest hit.</li><li><strong>Rebound speed:</strong> average ball speed coming off the paddle, a simple indicator of power.</li></ul>
  <h3 style="margin-top:24px">Limits</h3>
  <ul>
    <li>This is a static rig with no swing, so on-court spin will be higher and varies by player. It's a tool for comparing paddles with each other and with themselves over time.</li>
    <li>It is not an official USA Pickleball test. <a href="disclaimers.html#spin">Disclaimers</a>.</li>
    <li>One sample of each paddle was tested. Paddles were tested on different days and have different use histories.</li>
    <li>Where the ball lands on the face changes the result. On the ball machine rig, the lower-middle of the face spins the most, the tip the least.</li>
    <li>Results are adjusted for ball speed but not for small differences in impact angle between sessions. The rig was re-set during October 2026, and numbers from different setups aren't directly comparable.</li>
  </ul>
</section>
<section style="padding-top:0"><div class="note"><strong>Disclosures.</strong> Evolv requested the CarbonSkyn durability testing and provided the three Origin paddles. The Grit E2CF paddles were provided by the owner of Grit. Mehau sent us the S6. Pickleball RX has discount codes with some brands (including Arronax, Bread &amp; Butter, Evolv, Gearbox, Holbrook, Luzz, MARK, Mehau, Pakle and RPM) and earns commission on code or link purchases. Brands have no input into the results. Static-rig numbers from one setup; not an official USA Pickleball test.</div></section>
</div>""", 0, "spin", desc="Pickleball paddle spin test results: RPM measured at 960 fps on our ball machine and ball cannon rigs, plus spin durability re-tests after weeks of play.", crumbs=[("Spin Lab", None)]))

# ---------- Spec Lab ----------
def spec_row(c):
    m, d = c["measured"], c["dimensions"]
    xs, sp, gr = SPEC_LINKS.get(c["id"], (None, None, None))
    links = []
    if xs: links.append(f'<a class="badge" href="xray/{xs}.html">X-ray</a>')
    if sp: links.append(f'<a class="badge" href="spin.html#{slugify(sp)}">Spin</a>')
    cn = _cannon_for(xs)
    if cn: links.append(f'<a class="badge" href="spin.html#{slugify(cn["paddle"])}">Spin</a>')
    if gr: links.append(f'<a class="badge" href="grit.html#{slugify(gr)}">Grit</a>')
    arm = _arm_for(xs) if xs else _arm_for_spec(c["id"])
    if arm: links.append(f'<a class="badge" href="arm-score.html#{arm_anchor(arm)}">Arm Score</a>')
    mine = d.get("measuredByPickleballRx", [])
    star = lambda k: ' <span class="muted" title="Measured by Pickleball RX">*</span>' if k in mine else ""
    return (f'<tr><td><a href="#{c["id"]}">{e(c["brand"])} {e(c["model"])}</a></td><td class="num" data-v="{m["swingWeight"]}"><b>{m["swingWeight"]}</b></td>'
            f'<td class="num" data-v="{m["twistWeight"]}"><b>{m["twistWeight"]:.2f}</b></td><td class="num" data-v="{m["staticWeightOz"]}">{m["staticWeightOz"]:.2f} oz</td>'
            f'<td class="num" data-v="{d["lengthIn"]}">{d["lengthIn"]}&Prime;{star("len")}</td><td class="num" data-v="{d["widthIn"]}">{d["widthIn"]}&Prime;{star("wid")}</td>'
            f'<td class="num" data-v="{d["thicknessMm"]}">{d["thicknessMm"]} mm{star("mm")}</td><td class="num" data-v="{d["handleIn"]}">{d["handleIn"]}&Prime;{star("handle")}</td>'
            f'<td data-v="{e(c["shape"])}">{e(c["shape"])}</td><td>{" ".join(links) or "<span class=muted>&ndash;</span>"}</td></tr>')


def spec_card(c):
    img = "assets/specs/" + os.path.basename(c["cardImage"])
    notes = "".join(f"<li>{e(n)}</li>" for n in c["notes"])
    return (f'<figure class="lab-item" id="{c["id"]}" style="scroll-margin-top:90px"><a href="{img}"><img src="{img}" alt="{e(c["brand"])} {e(c["model"])} spec card: swing weight {c["measured"]["swingWeight"]}, twist weight {c["measured"]["twistWeight"]}, {c["measured"]["staticWeightOz"]} oz" loading="lazy" style="aspect-ratio:auto;object-fit:contain;background:#fff"></a>'
            f'<figcaption><strong style="color:var(--ink)">{e(c["brand"])} {e(c["model"])}</strong> &middot; ' + (f'published specs: <a href="{e(c["source"]["url"])}" rel="noopener">{e(c["source"]["name"])}</a>' if c["source"].get("url") else e(c["source"].get("caption", "all specs measured by Pickleball RX")))
            + (f'<ul style="margin:6px 0 0;padding-left:18px">{notes}</ul>' if notes else "") + '</figcaption></figure>')


spec_rows = "".join(spec_row(c) for c in sorted(SPECS, key=lambda c: -c["measured"]["swingWeight"]))
spec_cards = "".join(spec_card(c) for c in sorted(SPECS, key=lambda c: c["card"]))
sw = [c["measured"]["swingWeight"] for c in SPECS]; tw = [c["measured"]["twistWeight"] for c in SPECS]
h2h = "assets/specs/proton-coyote-vs-sypik-triton-5.webp"
write("specs.html", page("Pickleball Paddle Swing Weight & Twist Weight Chart | Pickleball Rx", f"""
<section class="hero" style="padding:44px 0"><div class="wrap" style="grid-template-columns:1fr"><div>
  <span class="tag">Spec Lab</span>
  <h1>Swing weight and twist weight, <em>measured by us</em>.</h1>
  <p>Published specs tell you length and width. How heavy a paddle swings, and how stable it is on off-center hits, we measure ourselves. {len(SPECS)} paddles so far.</p>
</div></div></section>
<div class="wrap">
<section>
  <div class="tools">
    <div class="tool"><div class="ico">SW</div><h3>Swing weight</h3><p>How heavy the paddle feels when you swing it. Higher means more plow-through and power, but slower hands. Ours range from {min(sw)} to {max(sw)}.</p></div>
    <div class="tool"><div class="ico">TW</div><h3>Twist weight</h3><p>How much the paddle resists twisting on off-center hits. Higher means a bigger, more stable sweet spot. Ours range from {min(tw):.2f} to {max(tw):.2f}.</p></div>
    <div class="tool"><div class="ico">oz</div><h3>Static weight</h3><p>What the paddle weighs on a scale. Two paddles with the same static weight can swing very differently.</p></div>
  </div>
</section>
<section style="padding-top:0">
  <div class="section-head"><div><h2>All measured paddles</h2><p class="section-lead">Swing, twist and static weight measured by Pickleball RX. Click a column to sort. Other specs are published by the brand or a retailer and may differ from your paddle; * marks ones we measured ourselves. <a href="disclaimers.html#specs">Disclaimers</a>.</p></div></div>
  <div class="table-wrap"><table class="db sortable" id="spec-table" style="min-width:860px">
    <thead><tr><th><button>Paddle</button></th><th aria-sort="descending"><button>Swing wt</button></th><th><button>Twist wt</button></th><th><button>Static wt</button></th><th><button>Length</button></th><th><button>Width</button></th><th><button>Core</button></th><th><button>Handle</button></th><th><button>Shape</button></th><th>Labs</th></tr></thead>
    <tbody>{spec_rows}</tbody></table></div>
</section>
{f'<section style="padding-top:0"><h2>Head to head</h2><p class="section-lead">Proton Project Coyote vs Sypik Triton 5 Ultimate Pro.</p><div style="max-width:640px"><figure class="lab-item"><a href="{h2h}"><img src="{h2h}" alt="Proton Project Coyote vs Sypik Triton 5 spec comparison" loading="lazy" style="aspect-ratio:auto;object-fit:contain;background:#fff"></a><figcaption>Coyote: lighter with a crisper 15mm core, for quicker hands. Triton 5: heavier with a 16mm core, for more plow and stability.</figcaption></figure></div></section>' if os.path.exists(os.path.join(OUT, h2h)) else ""}
<section style="padding-top:0">
  <h2>Spec cards</h2>
  <p class="section-lead">One card per paddle. Tap a card to open it full size.</p>
  <div class="lab-grid" style="grid-template-columns:repeat(auto-fill,minmax(340px,1fr));align-items:start">{spec_cards}</div>
</section>
</div>""", 0, "specs", desc="Measured swing weight, twist weight and static weight for pickleball paddles, tested by us, so you can compare how paddles really feel in hand.", crumbs=[("Spec Lab", None)]))

# ---------- Arm Lab: vibration test results / Arm Score (data in data/vibration.json) ----------
def arm_tier(s):
    if s >= 120: return ("top", "Most arm-friendly")
    if s >= 105: return ("mid", "Arm-friendly")
    return ("firm", "Firmer")


def arm_thumb(p):
    if p.get("photo") and os.path.exists(os.path.join(OUT, "assets/paddles/product", p["photo"])):
        return f'<img class="arm-thumb" src="assets/paddles/product/{p["photo"]}" alt="" width="40" height="60" loading="lazy">'
    return f'<span class="arm-thumb arm-mono" aria-hidden="true">{e(p["paddle"][:1])}</span>'


def _te_name(p):
    if p.get("xray") and os.path.exists(os.path.join(OUT, "xray", p["xray"] + ".html")):
        return f'<a href="xray/{p["xray"]}.html">{e(p["paddle"])}</a>'
    if p.get("link"): return f'<a href="{p["link"]}">{e(p["paddle"])}</a>'
    return f'<strong>{e(p["paddle"])}</strong>'


def arm_num(v, f="{:.2f}"):
    """A raw reading, or a dash when that session's raw values aren't shown."""
    return f.format(v) if v is not None else '<span class="muted" title="Not shown for this session">&ndash;</span>'


def arm_session_chip(p, link=True):
    s = VIB.get("sessions", {}).get(p.get("session"))
    if not s: return ""
    m = e(s.get("mark", "†"))
    return f' <a class="arm-chip session" href="arm-score.html#{p["session"]}">{e(s["label"])}{m}</a>' if link else f' <span class="arm-chip session">{e(s["label"])}{m}</span>'


_arm = sorted(VIB["arm"], key=lambda p: -p["score"])
_arm_max = 150
arm_rows = "".join(
    f'<tr class="tier-{arm_tier(p["score"])[0]}"><td class="num" data-v="{i}">{i}</td>'
    f'<td data-v="{e(p["paddle"])}">' + (f'<a href="xray/{p["xray"]}.html">{e(p["paddle"])}</a>' if p.get("xray") and os.path.exists(os.path.join(OUT, "xray", p["xray"] + ".html")) else f'<a href="{p["link"]}">{e(p["paddle"])}</a>' if p.get("link") else f'<strong>{e(p["paddle"])}</strong>')
    + ('* <span class="arm-chip second">Second tester</span>' if p.get("second_tester") else "") + arm_session_chip(p) + '</td>'
    f'<td class="num arm-col" data-v="{p["score"]}"><span class="arm-pill">{p["score"]}</span></td>'
    + "".join(f'<td class="num" data-v="{"" if p[k] is None else p[k]}">{arm_num(p[k], f)}</td>' for k, f in (("shock", "{:.2f}"), ("buzz", "{:.2f}"), ("fade", "{:.1f}"), ("twist", "{:,}")))
    + '</tr>'
    for i, p in enumerate(_arm, 1))
# Later sessions (e.g. Nov 30): their own table of changes vs the reference paddle, built from the same 'arm' list.
session_html = ""
for _sk, _s in VIB.get("sessions", {}).items():
    _sp = [p for p in _arm if p.get("session") == _sk]
    if not _sp and not _s.get("rows"): continue  # a repeat-only session still shows its own table
    _m = e(_s.get("mark", "†"))
    if _s.get("columns"):  # a session with its own table (e.g. Dec 11: forehand / backhand)
        _byname = {**{p["paddle"]: p for p in _arm}, **{p["paddle"]: p for p in _sp}}  # repeats link from their earlier row
        def _cell(name):
            p = _byname.get(name)
            if p and p.get("xray") and os.path.exists(os.path.join(OUT, "xray", p["xray"] + ".html")): return f'<a href="xray/{p["xray"]}.html">{e(name)}</a>'
            if p and p.get("link"): return f'<a href="{p["link"]}">{e(name)}</a>'
            return f'<strong>{e(name)}</strong>'
        _rows = "".join(
            f'<tr class="tier-{arm_tier(r[3])[0]}"><td>{_cell(r[0])}</td>'
            + "".join(f'<td class="num{" arm-col" if j == 2 else ""}">' + (f'<span class="arm-pill">{v}</span>' if j == 2 else e(str(v))) + '</td>' for j, v in enumerate(r[1:]))
            + '</tr>' for r in _s["rows"])
        _pts = "".join(f'<li><strong>{e(a)}:</strong> {e(b)}</li>' for a, b in _s.get("points", []))
        session_html += f"""<section id="{_sk}" style="padding-top:0">
  <div class="section-head"><div><span class="tag">{e(_s["label"])} &middot; {e(_s["date"])}</span><h2 style="margin-top:8px">{e(_s["title"])}</h2>
  <p class="section-lead">{e(_s["copy"])}</p></div></div>
  <div class="table-wrap"><table class="db arm-table session-table" style="min-width:640px">
    <thead><tr><th>Paddle ({e(_s["label"].replace(" session", ""))})</th>{"".join(f'<th{" class=\"arm-col\"" if j == 2 else ""}>{e(c)}</th>' for j, c in enumerate(_s["columns"]))}</tr></thead>
    <tbody>{_rows}</tbody></table></div>
  {f'<ul class="arm-limits" style="margin-top:16px">{_pts}</ul>' if _pts else ""}
  <p class="arm-foot"><strong>{_m} {e(_s["label"])}.</strong> {e(_s["note"])}</p>
</section>"""
        continue
    _rows = "".join(
        f'<tr class="tier-{arm_tier(p["score"])[0]}"><td data-v="{e(p["paddle"])}">' + (f'<a href="{p["link"]}">{e(p["paddle"])}</a>' if p.get("link") else f'<strong>{e(p["paddle"])}</strong>') + '</td>'
        f'<td class="num arm-col" data-v="{p["score"]}"><span class="arm-pill">{p["score"]}</span></td>'
        f'<td class="num">{e(p["vs_ref"]["shock"])}</td><td>{e(p["vs_ref"]["buzz"])}</td><td>{e(p["vs_ref"]["twist"])}</td>'
        f'<td class="num">{e(p.get("specs", ""))}</td></tr>' for p in _sp)
    session_html += f"""<section id="{_sk}" style="padding-top:0">
  <div class="section-head"><div><span class="tag">{e(_s["label"])} &middot; {e(_s["date"])}</span><h2 style="margin-top:8px">{e(_s["title"])}</h2>
  <p class="section-lead">{e(_s["copy"])}</p></div></div>
  <div class="table-wrap"><table class="db arm-table session-table" style="min-width:720px">
    <thead><tr><th>Paddle ({e(_s["label"].replace(" session", ""))})</th><th class="arm-col">Arm Score</th><th>Shock vs Grit</th><th>Buzz vs Grit</th><th>Twist vs Grit</th><th>Weight / SW / TW</th></tr></thead>
    <tbody>{_rows}</tbody></table></div>
  <p class="arm-foot"><strong>{_m} {e(_s["label"])}.</strong> {e(_s["note"])}</p>
</section>"""
# Elbow Score: sensor on the outer elbow, shown next to the Arm Score (wrist) in one ranking.
EL = VIB.get("elbow")
_elbow_early = {n for n, _ in (EL.get("earlier") or {}).get("rows", [])} if EL else set()


def _both_scores():
    """One entry per paddle with its Arm Score row and its Elbow Score row (either can be missing)."""
    rows = {p["paddle"]: p for p in EL["rows"]} if EL else {}
    ref = next((p for p in rows.values() if p.get("reference")), None)
    out = []
    for p in _arm:
        el = ref if p.get("reference") else rows.get(p["paddle"])
        out.append((p, p["score"], el["score"] if el else None))
    seen = {p["paddle"] for p in _arm}
    out += [(p, None, p["score"]) for n, p in rows.items() if n not in seen and not p.get("reference")]
    return out


def score_line(label, v, early=False):
    if v is None:
        none = '<a href="#elbow-details">Early test only</a>' if early else "Not tested yet"
        return f'<div class="duo-line duo-none"><span class="duo-label">{label}</span><span class="duo-na">{none}</span></div>'
    return (f'<div class="duo-line tier-{arm_tier(v)[0]}"><span class="duo-label">{label}</span>'
            f'<div class="arm-track"><span class="arm-fill" style="width:{min(v / _arm_max, 1) * 100:.1f}%"></span><span class="arm-ref" style="left:{100 / _arm_max * 100:.1f}%"></span></div>'
            f'<b class="duo-num">{v}</b></div>')


_duo = _both_scores()
duo_ladder = "".join(
    f'<li class="duo-row" id="{arm_anchor(p)}" data-wrist="{"" if w is None else w}" data-elbow="{"" if el is None else el}"><span class="arm-rank">{i}</span>{arm_thumb(p)}'
    f'<div class="arm-main"><div class="arm-name"' + (f' id="elbow-{arm_anchor(p)[4:]}"' if el is not None else "") + f'>{_te_name(p)}'
    + (' <span class="arm-chip ref">Reference</span>' if p.get("reference") else "")
    + (' <span class="arm-chip used">Used paddle</span>' if p.get("used") else "")
    + (' <a class="arm-chip second" href="#second-tester">Second tester*</a>' if p.get("second_tester") else "")
    + '</div>' + score_line("Wrist", w) + score_line("Elbow", el, p["paddle"].split(" (Pressure")[0] in _elbow_early) + '</div></li>'
    for i, (p, w, el) in enumerate(_duo, 1))
_gentle_both = sorted((x for x in _duo if x[1] and x[2] and min(x[1], x[2]) >= 105), key=lambda x: -min(x[1], x[2]))
_top_wrist = max((x for x in _duo if x[1]), key=lambda x: x[1])
_top_elbow = max((x for x in _duo if x[2]), key=lambda x: x[2], default=None)
duo_picks = (f'<div class="duo-pick"><span>Gentle on both</span><ul>{"".join(f"<li><a href=\"#{arm_anchor(p)}\">{e(p['paddle'])}</a></li>" for p, _, _ in _gentle_both)}</ul><small>Both scores are 105 or higher.</small></div>' if _gentle_both else "")
duo_picks += "".join(
    f'<div class="duo-pick"><span>Highest {label} score</span><b>{e(x[0]["paddle"])}</b><em>{x[k]}</em><small>{note}</small></div>'
    for label, x, k, note in (("wrist", _top_wrist, 1, "The least shock, buzz and twist at the wrist."), ("elbow", _top_elbow, 2, "The least impact reaching the outer elbow.")) if x)
elbow_earlier = "".join(f'<tr><td><strong>{e(n)}</strong></td><td class="num arm-col"><span class="arm-pill">{v}</span></td></tr>' for n, v in EL["earlier"]["rows"]) if EL and EL.get("earlier") else ""
elbow_dec = "".join(f'<tr><td><strong>{e(p["paddle"])}</strong></td><td class="num">{p["fh"]}</td><td class="num">{p["bh"]}</td><td class="num arm-col"><span class="arm-pill">{p["score"]}</span></td></tr>' for p in sorted(EL["rows"], key=lambda p: -p["score"])) if EL else ""
elbow_points = "".join(f'<li><strong>{e(a)}:</strong> {e(b)}</li>' for a, b in EL["points"]) if EL else ""
_stf = sorted(VIB["stiffness"], key=lambda p: -p["hz"])
_stf_max = 600
stiff_bars = "".join(
    f'<li><div class="stf-name">{e(p["paddle"])}{"*" if p.get("flag") else ""}'
    + (' <span class="arm-chip">No Arm Score yet</span>' if p.get("no_arm") else "")
    + (' <span class="arm-chip second">Second tester</span>' if p.get("second_tester") else "")
    + f'<span class="muted stf-date">Tested {e(p["tested"])}</span></div>'
    f'<div class="stf-track"><span class="stf-fill" style="width:{p["hz"] / _stf_max * 100:.1f}%"></span><b>{"~" if p.get("approx") else ""}{e(p.get("label") or str(p["hz"]))} Hz</b></div></li>'
    for p in _stf)
stiff_flags = "".join(f'<li>* {e(p["flag"])}</li>' for p in _stf if p.get("flag"))
no_arm = [p["paddle"] for p in _stf if p.get("no_arm")]
second_note = "".join(f'<p class="arm-foot" id="second-tester"><strong>* {e(p["paddle"])}, second tester.</strong> {e(VIB["second_tester_note"])}</p>' for p in _arm if p.get("second_tester"))
_off = sorted(VIB["offcenter"], key=lambda p: p["extra"])
off_rows = "".join(
    f'<tr><td data-v="{e(p["paddle"])}"><strong>{e(p["paddle"])}</strong></td>'
    f'<td class="num" data-v="{p["center"]}">{p["center"]:.2f}</td><td class="num" data-v="{p["off"]}">{p["off"]:.2f}</td>'
    f'<td class="num arm-col" data-v="{p["extra"]}"><span class="off-extra" style="--w:{min(p["extra"], 120) / 120 * 100:.0f}%">+{p["extra"]}%</span></td>'
    f'<td class="num" data-v="{p["twist"]}">{p["twist"]:,}</td></tr>'
    for p in _off)
off_notes = "".join(f'<li>{e(n)}</li>' for n in VIB["offcenter_notes"])
GT = VIB["grip_test"]
grip_rows = "".join(
    f'<tr{" class=\"grip-base\"" if i == 0 else ""}><td><strong>{e(a)}</strong></td><td class="num arm-col">{e(b)}</td><td>{e(c)}</td></tr>'
    for i, (a, b, c) in enumerate(GT["rows"]))
weights_bar = "".join(f'<span style="flex:{w}" class="w{i}"><b>{w}%</b> {e(n)}</span>' for i, (n, w) in enumerate(VIB["weights"]))
glossary = [
    ("Arm Score", "One overall number for comfort at the wrist: shock, buzz and twist combined. Higher is gentler; 100 = the reference paddle."),
    ("Shock to wrist", "The jolt your wrist feels in the first tenth of a second after impact. Lower is gentler."),
    ("Buzz at wrist", "How much of the paddle's ringing vibration reaches your wrist. Lower means less buzz."),
    ("Buzz fade", "How long the paddle keeps ringing after the hit. Shorter feels cleaner."),
    ("Wrist twist", "How hard the hit rotates your wrist. Lower means a more stable paddle."),
    ("Ring frequency", "The pitch the paddle vibrates at. A higher pitch means a stiffer, firmer face."),
    ("Elbow Score", "How much impact reaches the outer elbow on forehand and backhand blocks: mainly shock, plus ringing time and twist (buzz at the elbow measures essentially zero). Higher is gentler; 100 = the reference paddle."),
]
glossary_html = "".join(f'<div class="gl"><dt>{e(t)}</dt><dd>{e(d)}</dd></div>' for t, d in glossary)
write("arm-score.html", page("Arm & Elbow Score: Pickleball Paddle Vibration Test, Arm-Friendly Paddles | Pickleball Rx", f"""
<section class="hero arm-hero" style="padding:36px 0"><div class="wrap" style="grid-template-columns:1fr"><div>
  <span class="tag">Arm &amp; Elbow Score</span>
  <h1>Which paddles are <em>easiest on your arm</em>?</h1>
  <p style="margin-bottom:0">We put sensors on the wrist and the elbow and measured how much of each hit gets through. Every paddle gets two scores. <strong>Higher is gentler.</strong></p>
</div></div></section>
<div class="wrap">
<section id="how-to-read" style="padding-bottom:0">
  <div class="duo-read">
    <div><strong>Wrist (Arm Score)</strong><p>How much shock, buzz and twist reach your wrist.</p></div>
    <div><strong>Elbow (Elbow Score)</strong><p>How much impact makes it up to your outer elbow.</p></div>
    <div><strong>100 = our reference paddle</strong><p>The {e(VIB["reference"])}. Scores within about 15 points of each other are a tie.</p></div>
  </div>
</section>
<section id="quick-answers" style="padding-bottom:0"><h2>The quick answer</h2><div class="duo-picks">{duo_picks}</div></section>
<section id="arm-score">
  <h2 id="elbow-score">All {len(_duo)} paddles, both scores</h2>
  <div class="arm-tabs" role="group" aria-label="Sort the ranking" hidden><span class="arm-tabs-label">Sort by</span>
    <button type="button" aria-pressed="true" data-sort="wrist">Wrist</button>
    <button type="button" aria-pressed="false" data-sort="elbow">Elbow</button>
  </div>
  <div class="arm-legend"><span class="tier-top"><i></i>120+ Gentlest</span><span class="tier-mid"><i></i>105&ndash;119 Gentle</span><span class="tier-firm"><i></i>Under 105 Firmer</span><span class="arm-legend-ref"><i></i>Reference = 100</span></div>
  <ol class="arm-ladder duo-ladder">{duo_ladder}</ol>
  <p class="arm-foot">Every paddle is tested as it comes from the factory: factory grip, no overgrip, no lead tape. Some scores are tentative until repeated; see <a href="#limits">notes and limits</a>.</p>
</section>
<section id="learned" style="padding-top:0">
  <h2>What we learned</h2>
  <ul class="arm-limits">
    <li><strong>Wrist and elbow don&rsquo;t always agree.</strong> The forearm absorbs most of the jolt, so a paddle that buzzes at the wrist can still be easy on the elbow. <a href="#elbow-details">See the elbow numbers</a></li>
    <li><strong>Grips don&rsquo;t fix it.</strong> No grip upgrade we tried reduced the shock or buzz reaching the wrist. <a href="#grip-test">See the grip test</a></li>
    <li><strong>Mishits cost you.</strong> {e(VIB["offcenter_lead"].split(";")[0])}. <a href="#off-center">See which paddles forgive</a></li>
    <li><strong>A stiff face is not automatically harsh.</strong> The Evolvs are among the stiffest and the most arm-friendly. <a href="#stiffness">See face stiffness</a></li>
  </ul>
  <p>Shopping with a sore elbow? <a href="{TENNIS_ELBOW}">See our tennis elbow guide &rarr;</a></p>
</section>
<section id="details" style="padding-top:0">
  <h2>The full test data</h2>
  <p class="section-lead">Everything behind the scores. Tap a line to open it.</p>
<details class="arm-more" id="results"><summary><span><strong>Wrist numbers behind the Arm Score</strong><small>Shock, buzz and twist for every paddle, and how the score is built</small></span></summary><div class="arm-more-body">
  <p class="section-lead">Lower is better in every column except Arm Score. Tap a column to sort. Tap a paddle to see its X-ray. Tested {e(VIB["arm_tested"])}.</p>
  <div class="table-wrap"><table class="db sortable arm-table" style="min-width:760px">
    <thead><tr><th aria-sort="ascending"><button>#</button></th><th><button>Paddle</button></th><th class="arm-col"><button>Arm Score</button></th><th><button>Shock to wrist (g)</button></th><th><button>Buzz at wrist (g)</button></th><th><button>Buzz fade (ms)</button></th><th><button>Wrist twist (&deg;/s)</button></th></tr></thead>
    <tbody>{arm_rows}</tbody></table></div>
  {second_note}
  <h3 style="margin-top:28px">How the Arm Score is built</h3>
  <p class="muted" style="max-width:70ch">Each measurement is compared with the reference paddle, then combined with these weights (a weighted geometric mean of reference &divide; paddle, &times; 100). Shock to the wrist counts most. Off-center shock comes from the <a href="#off-center">center vs off-center split</a>.</p>
  <div class="arm-weights">{weights_bar}</div>
</div></details>
{f"""<details class="arm-more" id="elbow-details"><summary><span><strong>Elbow numbers behind the Elbow Score</strong><small>Forehand and backhand scores, and the early Nov 30 test</small></span></summary><div class="arm-more-body">
  <p class="muted" style="max-width:75ch">{e(EL["lead"])}</p>
  <div class="arm-factory" style="margin-bottom:18px"><div class="ico">!</div><div><strong>Correction ({e(EL["date"].replace(", 2026", ""))}):</strong> {e(EL["correction"])}</div></div>
  <h3>{e(EL.get("title") or "Elbow Score, " + EL["date"] + " (average of forehand and backhand)")}</h3>
  <div class="table-wrap" style="max-width:720px"><table class="db arm-table session-table" style="min-width:520px">
    <thead><tr><th>Paddle</th><th>Forehand</th><th>Backhand</th><th class="arm-col">Elbow Score</th></tr></thead>
    <tbody>{elbow_dec}</tbody></table></div>
  {f'<p class="arm-foot">{e(EL["session_note"])}</p>' if EL.get("session_note") else ""}
  {f"""<h3 style="margin-top:22px">Earlier elbow test: Nov 30, backhand only (recalculated without buzz)</h3>
  <div class="table-wrap" style="max-width:520px"><table class="db arm-table" style="min-width:0;width:100%">
    <thead><tr><th>Paddle ({e(EL["earlier"]["label"])})</th><th class="arm-col">Elbow Score</th></tr></thead>
    <tbody>{elbow_earlier}</tbody></table></div>""" if elbow_earlier else ""}
  <ul class="arm-limits" style="margin-top:16px">{elbow_points}</ul>

</div></details>""" if EL else ""}
<details class="arm-more" id="sessions"><summary><span><strong>Results by test day</strong><small>Each session&rsquo;s own table, including repeat tests</small></span></summary><div class="arm-more-body">
{session_html}
</div></details>
<details class="arm-more" id="off-center"><summary><span><strong>Center vs off-center hits</strong><small>How forgiving each paddle is on a mishit</small></span></summary><div class="arm-more-body">
    <p class="section-lead">{e(VIB["offcenter_lead"])} Lower extra shock = more forgiving.</p>
  <div class="table-wrap"><table class="db sortable arm-table off-table" style="min-width:680px">
    <thead><tr><th><button>Paddle</button></th><th><button>Center shock (g)</button></th><th><button>Off-center shock (g)</button></th><th class="arm-col" aria-sort="ascending"><button>Extra shock off-center</button></th><th><button>Off-center wrist twist (&deg;/s)</button></th></tr></thead>
    <tbody>{off_rows}</tbody></table></div>
  <p class="arm-foot"><strong>{e(VIB["offcenter_second_tester"].split(":")[0])}:</strong>{e(VIB["offcenter_second_tester"].split(":", 1)[1])}</p>
  <h3 style="margin-top:22px">How we split them</h3>
  <p class="muted" style="max-width:75ch">The wrist gyroscope measures how much each hit twists the wrist. In each paddle&rsquo;s test, the third of hits with the least twist count as center hits and the third with the most twist as off-center hits.</p>
  <ul class="muted" style="font-size:.92rem;max-width:80ch">{off_notes}</ul>
</div></details>
<details class="arm-more" id="stiffness"><summary><span><strong>Face stiffness</strong><small>{e(VIB["stiffness_title"])}</small></span></summary><div class="arm-more-body">
    <p class="section-lead">Ring frequency is the pitch the paddle vibrates at after impact. Higher means a stiffer, firmer face. It repeats within about 2% across days.</p>
  <div class="stf-chart"><div class="stf-axis"><span>0 Hz</span><span>Ring frequency</span><span>{_stf_max} Hz</span></div><ol class="stf-bars">{stiff_bars}</ol></div>
  <ul class="muted" style="font-size:.9rem;margin-top:12px">
    {stiff_flags}
    <li><strong>A stiff face is not automatically harsh on the arm.</strong> The Jade and the Evolvs are among both the stiffest and the most arm-friendly.</li>
    <li>Weight also affects pitch: a lighter paddle rings higher.</li>
    <li>~ marks an approximate value: {"; ".join(e(p["paddle"]) + (" (second tester)" if p.get("second_tester") else "") for p in _stf if p.get("approx"))}.</li>
    {f'<li>{" and ".join(e(n) for n in no_arm)} {"has" if len(no_arm) == 1 else "have"} stiffness data but no Arm Score yet. {"It was" if len(no_arm) == 1 else "They were"} tested before the controlled protocol.</li>' if no_arm else ""}
  </ul>
</div></details>
<details class="arm-more" id="grip-test"><summary><span><strong>Grip test</strong><small>Do overgrips, a Hesacore or lead tape protect your arm?</small></span></summary><div class="arm-more-body">
    <p class="section-lead">{e(GT["lead"])}</p>
  <div class="table-wrap"><table class="db arm-table grip-table" style="min-width:620px">
    <thead><tr><th>Franklin Dynasty Whip setup</th><th class="arm-col">Arm Score</th><th>What changed vs factory</th></tr></thead>
    <tbody>{grip_rows}</tbody></table></div>
  <p class="arm-foot">* {e(GT["footnote"])}</p>
  <div class="arm-factory" style="margin-top:16px"><div class="ico">!</div><div><strong>Takeaway:</strong> {e(GT["takeaway"])} <span class="muted">{e(GT["limits"])}</span></div></div>
</div></details>
<details class="arm-more" id="method"><summary><span><strong>How we test</strong><small>Sensors, shots and the reference paddle</small></span></summary><div class="arm-more-body">
  <p class="section-lead">Every paddle gets the same controlled test, so the numbers compare fairly.</p>
  <div class="tools arm-tools">
    <div class="tool"><div class="ico">&#9881;</div><h3>Factory setup</h3><p>Every paddle is tested with its factory grip and no added weight: no overgrip, no lead tape.</p></div>
    <div class="tool"><div class="ico">&#8767;</div><h3>Sensors</h3><p>One motion sensor on the handle (1&Prime; below the face) and one on the back of the wrist, recording 1,600 times per second. The wrist sensor also has a gyroscope to measure twist.</p></div>
    <div class="tool"><div class="ico">&#9673;</div><h3>Shot</h3><p>Passive forehand blocks at the center of the face, fed by a ball machine at the same speed and setting for every paddle.</p></div>
    <div class="tool"><div class="ico">25</div><h3>Hits</h3><p>About 25 per paddle. Mishits are filtered out automatically.</p></div>
    <div class="tool"><div class="ico">100</div><h3>Reference paddle</h3><p>The {e(VIB["reference"])} is tested in every session and scores 100, so results from different days line up.</p></div>
  </div>
</div></details>
<details class="arm-more" id="glossary"><summary><span><strong>What the terms mean</strong><small>Shock, buzz, twist and ring frequency in plain words</small></span></summary><div class="arm-more-body">
  <dl class="arm-glossary">{glossary_html}</dl>
</div></details>
<details class="arm-more" id="limits"><summary><span><strong>Notes and limits</strong><small>One main tester, early results, and what we can&rsquo;t claim</small></span></summary><div class="arm-more-body">
  <p class="section-lead">These are early results from one tester; treat close scores as ties.</p>
  <ul class="arm-limits">
    <li><strong>One player:</strong> results reflect one arm and grip style. Rankings may shift for other players.</li>
    <li><strong>Repeatability:</strong> ring frequency repeats within about 2% across days. Shock values depend on test conditions, so they are compared only within the same session.</li>
    <li><strong>Paddle age matters:</strong> the Evolv (6 months) and Speedup Tide were used paddles; a new copy may score differently.</li>
    <li><strong>Not medical advice:</strong> the test measures vibration and comfort, not injury risk.</li>
    <li><strong>Nov 30 session:</strong> those four paddles are scored against the reference with a drift correction, so their scores are tentative until repeated.</li>
    <li><strong>Dec 16 session:</strong> forehand readings on the reference paddle drifted a lot during the session, so those forehand scores are corrected for it and tentative; backhand scores are reliable.</li>
    <li><strong>Dec 23 session:</strong> a short repeat of one paddle, with the reference paddle run at the start only, so any drift during the session can&rsquo;t be checked.</li>
    <li><strong>Second tester:</strong> the Franklin Dynasty Whip was tested by a second player (Daniel) and scaled to the shared reference paddle; compare it loosely.</li>
    <li><strong>Coming next:</strong> more paddles, repeat runs on different days, more second-tester checks, and a blind feel test against the Arm Score.</li>
  </ul>
</div></details>
  <p class="muted" style="margin-top:16px"><strong>Last updated: {e(VIB["updated"])}</strong></p>
</section>
<section style="padding-top:0"><div class="note"><strong>Disclosures.</strong> Evolv provided the Origin paddles, and the Grit E2 CF paddles were provided by the owner of Grit. Pickleball RX has discount codes with some brands (including Evolv, Gearbox, Grit and RPM) and earns commission on code or link purchases. Brands have no input into the results. This is our own test rig, not an official USA Pickleball test, and not medical advice. <a href="disclaimers.html">Disclaimers</a>.</div></section>
</div>""", 0, "arm", desc="Which pickleball paddles are easiest on your arm? One ranking with two measured scores for each paddle: the Arm Score at the wrist and the Elbow Score. Higher is gentler.", crumbs=[("Arm & Elbow Score", None)]))

# ---------- Best paddles for tennis elbow (search landing page built from the Arm Score data) ----------
_te = [p for p in _arm if not p.get("used")]  # new paddles only: what a shopper can buy
_te_used = [p for p in _arm if p.get("used")]
_te_foam = sum(1 for x in XRAY if "foam" in x["tags"] or "epp" in x["tags"])




te_rows = "".join(
    f'<tr class="tier-{arm_tier(p["score"])[0]}"><td class="num">{i}</td><td>{arm_thumb(p)} {_te_name(p)}'
    + (' <span class="arm-chip second">Second tester</span>' if p.get("second_tester") else "")
    + (' <span class="arm-chip ref">Reference</span>' if p.get("reference") else "")
    + arm_session_chip(p)
    + f'</td><td class="num arm-col"><span class="arm-pill">{p["score"]}</span></td><td>{arm_tier(p["score"])[1]}</td>'
    f'<td class="num">{arm_num(p["shock"])}</td><td class="num">{arm_num(p["buzz"])}</td><td class="num">{arm_num(p["twist"], "{:,}")}</td></tr>'
    for i, p in enumerate(_te, 1))
_te_top = _te[0] if _te else None
_te_faq = [
    ("What is the best pickleball paddle for tennis elbow?",
     (f"Of the new paddles we have measured so far, the {_te_top['paddle']} has the highest Arm Score: {_te_top['score']} (reference paddle = 100), which combines the shock, buzz and twist reaching the wrist. " if _te_top else "")
     + "We are still testing, so the list will grow. Comfort also depends on grip size, swing and how often you play."),
    ("Do grips or overgrips help tennis elbow?", GT["takeaway"]),
    ("Do off-center hits matter?", VIB["offcenter_lead"] + " Hitting the sweet spot more often, or picking a more forgiving paddle, keeps more shock away from your arm."),
    ("Are foam core paddles easier on the arm?", f"Foam cores are often sold as arm-friendly, but feel is not a measurement. We have X-rayed {_te_foam} paddles with foam in the core; only the paddles in the table above have a measured Arm Score so far."),
]
write(TENNIS_ELBOW, page("Best Pickleball Paddles for Tennis Elbow (Measured Vibration) | Pickleball Rx", f"""
<article class="article" style="max-width:980px">
  <span class="tag">Arm Lab &middot; Tennis elbow</span>
  <h1>Best pickleball paddles for tennis elbow, ranked by measured vibration</h1>
  <div class="byline">Pickleball Rx &middot; Updated {e(VIB["updated"])}</div>
  <p>Most &ldquo;best paddle for tennis elbow&rdquo; lists are based on feel. We put sensors on the handle and the wrist and measure the shock and buzz that actually reach your arm, then turn them into one number: the <a href="arm-score.html">Arm Score</a>. Higher is easier on the arm, and the reference paddle ({e(VIB["reference"])}) scores 100.</p>
  <div class="note"><strong>Not medical advice.</strong> If your elbow hurts, see a doctor or physical therapist. A paddle can reduce the shock your arm takes, but rest, technique and the right grip size matter too.</div>
  <h2>The ranking: new paddles we've measured</h2>
  <p class="muted">Lower is better for shock, buzz and wrist twist. Tested {e(VIB["arm_tested"])}. Tap a paddle to see its X-ray.</p>
  <div class="table-wrap"><table class="specs arm-table">
    <thead><tr><th>#</th><th>Paddle</th><th class="arm-col">Arm Score</th><th>Verdict</th><th>Shock to wrist (g)</th><th>Buzz at wrist (g)</th><th>Wrist twist (&deg;/s)</th></tr></thead>
    <tbody>{te_rows}</tbody>
  </table></div>
  {f'<p class="muted" style="font-size:.9rem">We also measured {" and ".join(e(p["paddle"]) for p in _te_used)}. Those were used paddles (months of play), so they are left out of this ranking of new paddles. See them on the <a href="arm-score.html">Arm Score page</a>.</p>' if _te_used else ""}
  {"".join(f'<p class="muted" style="font-size:.9rem">{e(_s.get("mark", "†"))} {e(_s["label"])}: {e(_s["note"])}</p>' for _k, _s in VIB.get("sessions", {}).items() if any(p.get("session") == _k for p in _te))}
  {f"""<h2>At the elbow: the new Elbow Score</h2>
  <p>{e(EL["lead"])}</p>
  <div class="table-wrap"><table class="specs arm-table">
    <thead><tr><th>Paddle ({e(EL["date"].replace(", 2026", ""))})</th><th>Forehand</th><th>Backhand</th><th class="arm-col">Elbow Score (average)</th></tr></thead>
    <tbody>{elbow_dec}</tbody>
  </table></div>
  <p class="muted" style="font-size:.9rem"><strong>Correction:</strong> {e(EL["correction"])}</p>
  <ul>{elbow_points}</ul>
  <p><a href="arm-score.html#elbow-score">See both scores side by side &rarr;</a></p>""" if EL else ""}
  <h2>What we learned</h2>
  <ul>
    <li>{e(VIB["headline"])}</li>
    {f'<li>{e(EL["headline"])}</li>' if EL else ""}
    <li>{e(VIB["offcenter_lead"])}</li>
    <li>{e(GT["takeaway"])}</li>
    <li>A stiff face is not automatically harsh on the arm. The Jade and the Evolvs are among both the stiffest and the most arm-friendly.</li>
  </ul>
  <h2>Questions people ask</h2>
  {"".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in _te_faq)}
  <h2>Keep going</h2>
  <ul>
    <li><a href="arm-score.html">Full Arm Score results</a>: the Elbow Score, off-center hits, face stiffness and the grip test</li>
    <li><a href="lab.html?core=foam#all-xrays">Foam core paddles we've X-rayed</a></li>
    <li><a href="specs.html">Measured swing weight and twist weight</a></li>
    <li><a href="finder.html">Get your paddle Rx</a>: our paddle finder</li>
  </ul>
</article>""", 0, "arm",
    desc=(f"The best pickleball paddles for tennis elbow, ranked by measured shock and buzz at the wrist, not feel. {_te_top['paddle']} leads with an Arm Score of {_te_top['score']}." if _te_top else "Pickleball paddles for tennis elbow, ranked by measured vibration."),
    og_type="article", crumbs=[("Arm Score", "arm-score.html"), ("Best paddles for tennis elbow", None)],
    schema=[{"@type": "Article", "headline": "Best pickleball paddles for tennis elbow, ranked by measured vibration", "author": {"@id": f"{SITE_URL}/#organization"}, "publisher": {"@id": f"{SITE_URL}/#organization"}, "mainEntityOfPage": {"@id": "__PAGE_URL__#webpage"}, "image": _abs(OG_IMAGE)},
            {"@type": "ItemList", "name": "Pickleball paddles ranked by Arm Score", "itemListOrder": "https://schema.org/ItemListOrderDescending",
             "itemListElement": [{"@type": "ListItem", "position": i, "name": p["paddle"], **({"url": f"{SITE_URL}/xray/{p['xray']}.html"} if p.get("xray") and os.path.exists(os.path.join(OUT, "xray", p["xray"] + ".html")) else {})} for i, p in enumerate(_te, 1)]}]))

# ---------- codes ----------
ccards = "\n".join(
    f'<div class="code-card"><h3>{e(c["brand"])}</h3><p class="muted" style="margin:0">{e(c["offer"][:1].upper() + c["offer"][1:])} with our code</p><code>{e(c["code"])}</code>'
    + (f'<p class="muted" style="margin:0;font-size:.85rem">Via {e(c["via"])}</p>' if c.get("via") else "")
    + (f'<p class="muted" style="margin:0;font-size:.85rem">{e(c["note"])}</p>' if c.get("note") else "")
    + (f'<a href="{code_page(c["brand"])}">{e(c["brand"])} lab results</a>' if code_page(c["brand"]) != "codes.html" else "")
    + (f'<a href="{e(c["url"])}" rel="sponsored noopener">Shop {e(c["brand"])} &rarr;</a>' if c["url"] else "") + '</div>' for c in CODES)
write("codes.html", page("Pickleball Paddle Discount Codes: Save With PBRX | Pickleball Rx", f'''
<div class="wrap"><section>
  <h1 class="page-title">Pickleball paddle discount codes and deals</h1>
  <p class="section-lead">Pickleball RX has discount codes with some brands and earns commission on code or link purchases, at no extra cost to you. Brands have no input into our results. <a href="disclaimers.html">Disclaimers</a>.</p>
</section>
{xmas_section}
<section style="padding-top:0">
  <h2>Our discount codes</h2>
  <p class="section-lead">Use code <strong>PBRX</strong> at checkout with these brands. Codes usually do not stack with sale prices, so check which gives the better deal. More brands coming soon.</p>
  <div class="codes">{ccards}</div>
</section></div>''', 0, "codes", desc="Pickleball Rx paddle discount codes: use code PBRX to save at Holbrook, RPM, Luzz, Evolv, Arronax, Grit and more.", crumbs=[("Deals", None)]))

# ---------- one page per brand code (people search "<brand> discount code") ----------
def _code_results(x):
    """This paddle's own numbers from our labs, one table row."""
    m = next((c["measured"] for c in SPECS if SPEC_LINKS.get(c["id"], (None,))[0] == x["slug"]), None)
    si, a = _spin_for(x["slug"]), _arm_for(x["slug"])
    cn = _cannon_for(x["slug"])
    cells = [f'{si["avg"]:,} RPM' if si else f'about {cn["adj_avg"]:,} RPM (ball cannon, adjusted)' if cn else "", str(m["swingWeight"]) if m else "", f'{m["twistWeight"]:.2f}' if m else "", str(a["score"]) if a else ""]
    return f'<tr><td><a href="xray/{x["slug"]}.html">{e(x["name"])}</a>{" (not USAP approved)" if x["slug"].startswith("grit-e1") else ""}</td>' + "".join(f"<td>{v or '&ndash;'}</td>" for v in cells) + "</tr>"


for c in CODES:
    _path = code_page(c["brand"])
    if _path == "codes.html":
        continue
    _b = c["brand"]
    _xs = [x for x in XRAY if x["brand"].lower() == _b.lower()]
    _spot = BRAND_SPOTLIGHT.get(_b)
    _names = ", ".join(x["name"] for x in _xs[:3])
    write(_path, page(f"{_b} Pickleball Discount Code: PBRX ({c['offer']}) | Pickleball Rx", f'''
<div class="wrap"><section>
  <div class="crumbs"><a href="codes.html">Deals</a> / {e(_b)}</div>
  <h1 class="page-title">{e(_b)} discount code: PBRX</h1>
  {code_box(_b)}
  <h2>How to use it</h2>
  <ol>
    <li>{f'Go to the <a href="{e(c["url"])}" rel="sponsored noopener">{e(_b)} store</a>' if c["url"] else f"Go to the {e(_b)} store"} and add your paddle to the cart.</li>
    <li>Type <strong>PBRX</strong> in the discount code box at checkout.</li>
    <li>Check that the price dropped before you pay. The code may not work on top of a sale price, so compare the two.</li>
  </ol>
  <h2>{e(_b)} paddles we have tested</h2>
  <p>See what is inside each paddle before you buy. A dash means we have no result listed for that test yet.</p>
  <div class="table-wrap" style="overflow-x:auto"><table class="specs"><thead><tr><th>Paddle</th><th>Average spin</th><th>Swing weight</th><th>Twist weight</th><th>Arm Score</th></tr></thead><tbody>{"".join(_code_results(x) for x in _xs)}</tbody></table></div>
  <div class="grid" style="margin-top:22px">{"".join(xray_card(x, 0) for x in _xs)}</div>
  <h2 style="margin-top:34px">Keep exploring</h2>
  <ul>{f'<li><a href="{_spot}">{e(_b)} brand spotlight</a></li>' if _spot else ""}<li><a href="codes.html">All our discount codes</a></li><li><a href="best.html">Our top picks</a></li><li><a href="finder.html">Get your paddle Rx (paddle finder)</a></li></ul>
</section></div>''', 0, "codes", desc=f"{_b} pickleball discount code PBRX: {c['offer']}. Plus our own X-rays and lab results for {_names}.", crumbs=[("Deals", "codes.html"), (f"{_b} discount code", None)]))

# ---------- guide ----------
write("guide.html", page("How to Choose a Pickleball Paddle: 2026 Buying Guide | Pickleball Rx", '''
<article class="article">
  <span class="tag">Buying guide</span>
  <h1>How to choose a pickleball paddle</h1>
  <div class="byline">PickleballRx team</div>
  <p>The best paddle is the one that matches how you play. Start with these questions, or let the <a href="finder.html">paddle finder</a> do it for you.</p>
  <h2>1. How heavy should it be?</h2>
  <p>Lighter paddles (roughly under 7.8 oz) are quicker at the kitchen line and easier on the arm. Heavier paddles (over about 8.2 oz) add stability and drive power but can tire you out. Swing weight matters even more than static weight: it measures how heavy the paddle feels when you swing it.</p>
  <h2>2. What is twist weight?</h2>
  <p>Twist weight measures how much a paddle resists twisting on off-center hits. Higher twist weight means a more forgiving, stable paddle.</p>
  <h2>3. What core thickness?</h2>
  <p>Thicker cores (around 16 mm) tend to feel softer and more controlled. Thinner cores (around 13 to 14 mm) usually feel crisper with more pop.</p>
  <h2>4. Which shape?</h2>
  <ul><li><strong>Standard / wide body:</strong> biggest sweet spot, most forgiving.</li><li><strong>Elongated:</strong> more reach and power, smaller sweet spot.</li><li><strong>Hybrid:</strong> a middle ground.</li></ul>
  <h2>5. What face material?</h2>
  <p>Fiberglass faces often feel springier. Carbon fiber faces usually give more control and, with a textured surface, more spin. Our <a href="grit.html">microscope scans</a> show how much grit a face really has.</p>
  <div class="note">Check your league's rules: sanctioned events require approved paddles, so look for an approval mark before you buy.</div>
  <p><a class="btn" href="finder.html">Get your paddle Rx</a></p>
</article>''', 0, "guide", desc="How to choose a pickleball paddle: core thickness, shape, weight, swing weight, face material and grit, explained with real X-ray and lab data.", og_type="article", crumbs=[("Buying guide", None)]))

# ---------- about ----------
write("about.html", page("About and how we test | Pickleball Rx", f'''
<article class="article">
  <h1>About PickleballRx</h1>
  <p>Pickleball RX was built by Siva (<a href="{INSTAGRAM}">@picklebrx</a>). We review pickleball paddles from the inside out: X-rays, microscope grit scans and spin measured at 960 frames per second.</p>
  <h2 id="testing">How we test</h2>
  <ol>
    <li><strong>Play it.</strong> Every paddle gets drills and real games, and a video review on <a href="{YOUTUBE}">YouTube</a>.</li>
    <li><strong>Measure it.</strong> Weight, swing weight, twist weight, dimensions and core thickness, measured ourselves.</li>
    <li><strong>Look inside.</strong> <a href="lab.html">X-rays</a> show the core and ring. A <a href="grit.html">4K microscope</a> shows face grit and wear.</li>
    <li><strong>Measure arm comfort.</strong> Motion sensors on the handle and wrist give each paddle an <a href="arm-score.html">Arm Score</a>, tested with the factory grip and no added weight.</li>
    <li><strong>Measure spin.</strong> A fixed <a href="spin.html">spin rig</a> filmed at 960 fps, then re-tested after real play.</li>
    <li><strong>Score it.</strong> Power, spin, control and forgiveness on the same 10-point scale.</li>
  </ol>
  <h2 id="disclosure">Disclosures</h2>
  <p>We earn commission on some discount codes, and brands have no input into our results. Some test paddles were supplied by brands, and we say so wherever it applies. Read the full <a href="disclaimers.html">disclaimers</a>.</p>
  <h2 id="contact">Contact</h2>
  <p>Message us on <a href="{INSTAGRAM}">Instagram @picklebrx</a>.</p>
</article>''', 0, "about", desc="About Pickleball Rx, built by Siva, and how we test pickleball paddles: X-rays, a 4K microscope, a 960 fps spin rig and measured swing weight.", crumbs=[("About", None)]))

write("disclaimers.html", page("Disclaimers | Pickleball Rx", f'''
<article class="article">
  <span class="tag">Disclaimers</span>
  <h1>Disclaimers and disclosures</h1>
  <p class="muted">Last updated {LABS["updated"]}. Here is how our results are made, who supplied what, and where the limits are.</p>

  <h2 id="affiliate">Discount codes and commission</h2>
  <p>Pickleball RX has discount codes with some brands, including Arronax, Bread &amp; Butter, Evolv, Gearbox, Holbrook, Honolulu, Luzz, MARK, PACT, Pakle and RPM, and may earn a commission when you buy with a code or through some links. It costs you nothing extra. Deals and prices are checked on the brand's own site when we post them, but they can change or end at any time, so confirm the final price at checkout.</p>

  <h2 id="independence">Brands have no input into results</h2>
  <p>No brand sees, edits or approves our results before they are published. Having a code with a brand never changes a number, a score or a ranking, and a brand can't pay for a spot on the Leader Board.</p>

  <h2 id="supplied">Paddles supplied by brands</h2>
  <ul>
    <li>Evolv requested the CarbonSkyn spin durability test and supplied the three Origin paddles used in it. The testing and the numbers are our own.</li>
    <li>The Grit E2CF paddles were supplied by the owner of Grit.</li>
    <li>Grit E1 CW and E1 TW are recreational-play paddles that are not USA Pickleball approved.</li>
  </ul>

  <h2 id="spin">Spin Lab</h2>
  <p>Spin numbers come from our own static rigs, filmed at 960 frames per second. The ball machine table and the ball cannon table use different setups and are not comparable with each other. This is not an official USA Pickleball test. Results depend on the ball, the impact angle and where the ball hits the face, so treat small gaps between paddles as a tie, and compare paddles within one table rather than against other testers' numbers.</p>

  <h2 id="xray">X-Ray Rx</h2>
  <p>X-ray labels (core, perimeter ring, inserts, handle) are our interpretation of the X-ray image. They are not a cutaway, and brands have not confirmed them. Ring widths and other measurements taken from an X-ray are estimates.</p>

  <h2 id="grit">Grit Lab</h2>
  <p>Microscope images were taken with a 4K digital microscope. Wear percentages are conservative visual estimates, about plus or minus 10 points, made by comparing each paddle's hitting zone with its own throat under matched light. They are not profilometer measurements, and grit wears at different rates depending on how much and how you play.</p>

  <h2 id="specs">Specs</h2>
  <p>Swing weight, twist weight and static weight marked as ours are measured by Pickleball RX. Other specs come from the sources listed with each paddle, usually the brand or a retailer. Paddles vary from unit to unit and brands update models, so your paddle can differ from what we list.</p>

  <h2 id="advice">Not professional advice</h2>
  <p>Everything on this site is our own testing and opinion, for general information only. It is not professional advice. Check specs, approval status and warranty terms with the brand before you buy, and check the current USA Pickleball approved list before using a paddle in sanctioned play.</p>

{'''  <h2 id="privacy">Visitor counts</h2>
  <p>We count page views and taps on shop links with <a href="https://www.goatcounter.com/" rel="noopener">GoatCounter</a>. It sets no cookies.</p>

''' if GOATCOUNTER_CODE else ""}  <h2 id="corrections">Questions or corrections</h2>
  <p>If you think something here is wrong, message us on <a href="{INSTAGRAM}">Instagram @picklebrx</a> and we'll check it.</p>
</article>''', 0, "disclaimers", desc="How Pickleball RX tests paddles, who supplied what, and the limits of our results.", crumbs=[("Disclaimers", None)]))


# ---------- Brand spotlight: Grit ----------
# Public facts only: from grit-shop.com (about page) and Siva. Confidential Grit prototypes stay off the site.
GRIT_SHOP = "https://www.grit-shop.com/"
GRIT_LINEUP = [
    dict(slug="grit-e2-cf", name="E2-CF", spin="Grit E2CF", usap=True,
         text="16 mm flex-foam paddle. Comes in several colorways, including the green Launch Edition, pink and white.",
         links=[("X-ray", "xray/grit-e2-cf.html"), ("Microscope", "grit.html#grit-pickleball-e2cf"), ("Spin", "spin.html#grit-e2cf"), ("Spin durability", "spin.html#dur-grit-e2cf")]),
    dict(slug="grit-e1-cw", name="E1-CW", spin="Grit E1 CW", usap=False,
         text="16 mm, elongated, with a tight plain carbon weave under a thin glossy coat. Made for recreational play.",
         links=[("X-ray", "xray/grit-e1-cw.html"), ("Spin", "spin.html#grit-e1-cw"), ("Microscope", "grit.html#grit-e1")]),
    dict(slug="grit-e1-tw", name="E1-TW", spin="Grit E1 TW", usap=False,
         text="16 mm, elongated. The same carbon weave with titanium strands woven through it in a grid. Made for recreational play.",
         links=[("X-ray", "xray/grit-e1-tw.html"), ("Spin", "spin.html#grit-e1-tw"), ("Microscope", "grit.html#grit-e1")]),
]
_NOT_USAP = '<span class="tag" style="background:#fde2e2;color:#8a1c1c">Not USAP approved</span>'


def grit_lineup_card(g):
    r = next((x for x in LABS["spin"] + LABS["spin_extra"] if x["paddle"] == g["spin"]), None)
    spin = f'<div class="spot-stat"><b>{r["avg"]:,}</b><span>RPM spin average</span></div>' if r else ""
    label = _NOT_USAP if not g["usap"] else '<span class="tag">USAP approved</span>'
    links = "".join(f'<a class="badge" href="{h}">{e(t)}</a>' for t, h in g["links"])
    return (f'<div class="card spot-card"><img src="{product_photo(g["slug"])}" alt="Grit {e(g["name"])}" width="200" height="300" loading="lazy">'
            f'<div><div class="muted" style="font-size:.75rem;text-transform:uppercase;letter-spacing:.06em;font-weight:700">Grit</div>'
            f'<h3 style="margin:2px 0 6px">{e(g["name"])}</h3>{label}<p style="font-size:.95rem;margin:10px 0">{e(g["text"])}</p>{spin}'
            f'<div class="badges" style="margin:10px 0">{links}</div>'
            f'<a class="btn yellow" href="{GRIT_SHOP}" rel="noopener" target="_blank">Buy at Grit: code PBRX, 10% off &rarr;</a></div></div>')


_dur = next((d for d in LABS["durability"] if d["paddle"] == "Grit E2CF"), None)
write("grit-pickleball.html", page("Grit Pickleball Paddles: Lab Results & Discount Code | Pickleball Rx", f"""
<section class="hero" style="padding:48px 0"><div class="wrap">
  <div>
    <span class="tag">Brand spotlight: Grit Pickleball</span>
    <h1>The most passionate owners in <em>pickleball</em>.</h1>
    <p>That's our take on GRIT. PICKLEBALL, a paddle brand born in Baton Rouge, Louisiana. We've X-rayed, scoped and spin-tested their paddles, and the numbers hold up.</p>
    <div class="btn-row"><a class="btn yellow" href="{GRIT_SHOP}" rel="noopener" target="_blank">Shop Grit</a><a class="btn ghost" href="#lab">See our lab results</a></div>
  </div>
  <figure class="hero-art" style="margin:0;text-align:center"><img src="assets/paddles/product/grit-e2-cf.jpg" alt="Grit E2-CF Launch Edition" width="300" height="450" style="border-radius:14px;max-width:300px;width:100%;height:auto"></figure>
</div></section>
<div class="wrap">
<section style="padding-bottom:0">
  <div class="deal" style="text-align:left"><strong>Get 10% off at Grit</strong> with code <code style="display:inline-block;margin:0 6px">PBRX</code><a href="{GRIT_SHOP}" rel="noopener" target="_blank">Shop Grit &rarr;</a>
  <div class="muted" style="font-size:.82rem;margin-top:4px">Grit provided the E2-CF paddles we tested, and we say so wherever those results appear. Brands have no input into our results. <a href="disclaimers.html">Disclaimers</a></div></div>
</section>
<section class="story-split">
  <figure class="story-fig"><img src="assets/paddles/product/grit-lsu.jpg" alt="Jacob of Grit Pickleball with Ethan Martin, president of the LSU pickleball team" width="640" height="983" loading="lazy"><figcaption>Jacob of Grit Pickleball with Ethan Martin, president of the LSU pickleball team.</figcaption></figure>
  <div>
  <h2>Their story</h2>
  <p class="section-lead">In Grit's own words, the brand "was born in Baton Rouge, Louisiana" and started with "a simple belief: that the players who grind the hardest, compete the smartest" deserve equipment built to match their drive. Their paddles are designed in Baton Rouge, and every one says "Made for more" on the face.</p>
  <p class="muted" style="font-size:.85rem">Source: <a href="https://www.grit-shop.com/pages/about-us" rel="noopener">Grit's About page</a>.</p>
  </div>
</section>
<section style="padding-top:0">
  <h2>The paddles we've tested</h2>
  <p class="section-lead">Product photos supplied to Pickleball RX. Grit makes more models than these. See the full lineup on <a href="{GRIT_SHOP}" rel="noopener">grit-shop.com</a>.</p>
  <div class="spot-grid">{"".join(grit_lineup_card(g) for g in GRIT_LINEUP)}</div>
  <p class="muted" style="font-size:.9rem;margin-top:12px">Grit E1-CW and E1-TW are recreational-play paddles that are not USA Pickleball approved.</p>
</section>
<section id="lab" style="padding-top:0">
  <h2>What our labs found</h2>
  <div class="tools">
    <a class="tool" href="spin.html"><div class="ico">RPM</div><h3>Top of our spin chart</h3><p>The E1-TW and E1-CW hold the two highest spin averages we've recorded on our rig. They're not USAP approved, so we show them for reference.</p><span class="go">See spin results &rarr;</span></a>
    <a class="tool" href="spin.html#dur-grit-e2cf"><div class="ico">&#8635;</div><h3>Spin that lasts</h3><p>We re-tested the E2-CF after {e(_dur["time"]) if _dur else "real play"} of play. Verdict: {e(_dur["verdict"].split(":")[-1].strip()) if _dur else "see results"}{", about 2,020 RPM on the used paddle" if _dur else ""}.</p><span class="go">See durability &rarr;</span></a>
    <a class="tool" href="xray/grit-e2-cf.html"><div class="ico">X</div><h3>E2-CF X-ray</h3><p>See inside the E2-CF: core, perimeter ring and handle, labeled from the X-ray.</p><span class="go">See inside &rarr;</span></a>
    <a class="tool" href="grit.html#grit-pickleball-e2cf"><div class="ico">&micro;</div><h3>Under the microscope</h3><p>The E2-CF is #48 in our grit collection: flat, wide carbon tows under a smooth clear coat. Plus E1-CW versus E1-TW: plain carbon weave versus a titanium grid.</p><span class="go">See the grit &rarr;</span></a>
  </div>
</section>
</div>""", 0, "", desc="Grit Pickleball brand spotlight: a Baton Rouge paddle brand, with Pickleball RX X-ray, microscope and spin results.", image="assets/paddles/product/grit-e2-cf.jpg", image_alt="Grit E2-CF pickleball paddle", crumbs=[("Grit Pickleball", None)]))


# ---------- Brand spotlight: Evolv ----------
# Story quoted only from evolvpickleball.com/about.
EVOLV_SHOP = "https://evolvpickleball.com/"
_ev_dur = next((d for d in LABS["durability"] if d["paddle"].startswith("Evolv Origin")), None)
_ev_spin = next((x for x in LABS["spin"] + LABS["spin_extra"] if x["paddle"] == "Evolv Origin"), None)
_ev_x = next((x for x in XRAY if x["slug"] == "evolv-origin"), None)
write("evolv-pickleball.html", page("Evolv Pickleball Paddles: Lab Results & Discount Code | Pickleball Rx", f"""
<section class="hero" style="padding:48px 0"><div class="wrap">
  <div>
    <span class="tag">Brand spotlight: Evolv Pickleball</span>
    <h1>The spin that <em>doesn't fade</em>.</h1>
    <p>That's what we found when we tested Evolv. We re-tested the Origin's CarbonSkyn face at new, one month and six months of play, and the spin held.</p>
    <div class="btn-row"><a class="btn yellow" href="{EVOLV_SHOP}" rel="sponsored noopener" target="_blank">Shop Evolv</a><a class="btn ghost" href="#lab">See our lab results</a></div>
  </div>
  <figure class="hero-art" style="margin:0;text-align:center"><img src="assets/paddles/product/evolv-origin.jpg" alt="Evolv Origin" width="300" height="450" style="border-radius:14px;max-width:300px;width:100%;height:auto"></figure>
</div></section>
<div class="wrap">
<section style="padding-bottom:0">
  {code_box("Evolv")}
  <p class="muted" style="font-size:.88rem">Evolv requested the CarbonSkyn durability testing and provided the three Origin paddles. Brands have no input into our results.</p>
</section>
<section class="story-split">
  <figure class="story-fig"><img src="assets/paddles/product/evolv-owner.jpg" alt="The founder of Evolv Pickleball hitting a low shot with an Evolv paddle" width="640" height="960" loading="lazy"><figcaption>Evolv's founder on court with an Evolv paddle.</figcaption></figure>
  <div>
  <h2>Their story</h2>
  <p class="section-lead">Evolv says it was "founded by a former tennis player who initially underestimated the game of pickleball." He gave the game another chance during the COVID pandemic and "was instantly hooked." Working with a manufacturing partner, he went through "dozens of prototype iterations," and "that pursuit became the EVOLV Origin." Their motto is "Mastery Through Progress."</p>
  <p class="muted" style="font-size:.85rem">Source: <a href="https://www.evolvpickleball.com/about" rel="noopener">Evolv's About page</a>.</p>
  </div>
</section>
<section style="padding-top:0">
  <h2>The paddle we've tested</h2>
  <div class="spot-grid"><div class="card spot-card"><img src="assets/paddles/product/evolv-origin.jpg" alt="Evolv Origin" width="200" height="300" loading="lazy">
    <div><div class="muted" style="font-size:.75rem;text-transform:uppercase;letter-spacing:.06em;font-weight:700">Evolv</div>
    <h3 style="margin:2px 0 6px">Origin</h3>
    <p style="font-size:.95rem;margin:10px 0">{e(_ev_x["core"]) if _ev_x else "Full foam"} core, {e(_ev_x["face"]) if _ev_x else "CarbonSkyn"} face, {e(_ev_x["size"]) if _ev_x else "elongated"}.</p>
    {f'<div class="spot-stat"><b>{_ev_spin["avg"]:,}</b><span>RPM spin average ({e(_ev_spin["condition"].lower())})</span></div>' if _ev_spin else ""}
    <div class="badges" style="margin:10px 0"><a class="badge" href="xray/evolv-origin.html">X-ray</a><a class="badge" href="spin.html#evolv-origin">Spin</a><a class="badge" href="spin.html#dur-{slugify(_ev_dur["paddle"]) if _ev_dur else ""}">Spin durability</a><a class="badge" href="grit.html#evolv">Microscope</a></div>
    <a class="btn yellow" href="{EVOLV_SHOP}" rel="sponsored noopener" target="_blank">Buy at Evolv: code PBRX, 15% off &rarr;</a></div></div></div>
</section>
<section id="lab" style="padding-top:0">
  <h2>What our labs found</h2>
  <div class="tools">
    <a class="tool" href="spin.html#dur-{slugify(_ev_dur["paddle"]) if _ev_dur else ""}"><div class="ico">&#8635;</div><h3>Spin that lasts</h3><p>{f'Three Origins tested: new, one month and six months ({e(_ev_dur["time"].split(",")[-1].strip())}). Top spin went {e(_ev_dur["result"].replace(" (top spin)", ""))}. Verdict: no measurable loss.' if _ev_dur else "Re-tested after real play."}</p><span class="go">See durability &rarr;</span></a>
    <a class="tool" href="grit.html#evolv"><div class="ico">&micro;</div><h3>CarbonSkyn up close</h3><p>The same face under a 4K microscope at three ages, plus a side-by-side with the 11SIX24 HexGrit Power 2.</p><span class="go">See the grit &rarr;</span></a>
    <a class="tool" href="xray/evolv-origin.html"><div class="ico">X</div><h3>Origin X-ray</h3><p>See inside the Origin: {e(_ev_x["core"]) if _ev_x else "full foam"} core, perimeter band and handle, labeled from the X-ray.</p><span class="go">See inside &rarr;</span></a>
  </div>
</section>
</div>""", 0, "", desc="Evolv Pickleball brand spotlight: the Origin's CarbonSkyn spin durability, X-ray and microscope results.", image="assets/paddles/product/evolv-origin.jpg", image_alt="Evolv Origin pickleball paddle", crumbs=[("Evolv Pickleball", None)]))


# ---------- Brand spotlight: Gearbox (replaced Speedup, per Siva 2026-11-17) ----------
# Founder story from press: The Dink (Jul 2026) and San Diego Business Journal. PBRX 10% confirmed by Siva 2026-11-24.
GEARBOX_SHOP = "https://gearboxsports.com/"
_gb_spin = {x["paddle"]: x for x in LABS["spin"]}
_gb_e, _gb_m = _gb_spin.get("Gearbox Pressure XE"), _gb_spin.get("Gearbox Pressure X M")
_gb_x = {x["slug"]: x for x in XRAY}
_gb_mdur = next((d for d in LABS["durability"] if d["paddle"] == "Gearbox Pressure X M"), None)
def _gb_card(model, photo, xs, spin, spin_anchor, grit_anchor, blurb):
    x = _gb_x.get(xs)
    return (f'<div class="card spot-card"><img src="{photo}" alt="Gearbox {e(model)}" width="200" height="300" loading="lazy" style="background:#fff;object-fit:contain">'
            f'<div><div class="muted" style="font-size:.75rem;text-transform:uppercase;letter-spacing:.06em;font-weight:700">Gearbox</div><h3 style="margin:2px 0 6px">{e(model)}</h3>'
            f'<p style="font-size:.95rem;margin:10px 0">{blurb} {e(x["core"]) if x else ""} core, {e(x["thickness"]) if x else ""}, {e(x["face"]) if x else ""} face.</p>'
            + (f'<div class="spot-stat"><b>{spin["avg"]:,}</b><span>RPM spin average ({e(spin["condition"].lower())})</span></div>' if spin else "")
            + f'<div class="badges" style="margin:10px 0"><a class="badge" href="xray/{xs}.html">X-ray</a><a class="badge" href="spin.html#{spin_anchor}">Spin</a>'
            + (f'<a class="badge" href="spin.html#dur-{slugify(spin["paddle"])}">Spin durability</a>' if spin and any(dd["paddle"] == spin["paddle"] for dd in LABS["durability"]) else "")
            + (f'<a class="badge" href="grit.html#{grit_anchor}">Microscope</a>' if grit_anchor else "") + '</div></div></div>')
write("gearbox-pickleball.html", page("Gearbox Pickleball Paddles: Lab Results & Discount Code | Pickleball Rx", f"""
<section class="hero" style="padding:48px 0"><div class="wrap">
  <div>
    <span class="tag">Brand spotlight: Gearbox Pickleball</span>
    <h1>Passion, <em>engineered</em>.</h1>
    <p>Rafael Filippini, Gearbox's founder and CEO, is one of the most passionate people in the paddle business. He went from pro racquetball and the Marines to building paddles in San Diego with his own patented carbon cores, and he calls his team "extremely passionate about what we do." His GBX Power V2 is number 2 on our Leader Board, with the Pressure X 8E at number 5 and the Pressure X 8M at number 7.</p>
    <div class="btn-row"><a class="btn yellow" href="{GEARBOX_SHOP}" rel="noopener" target="_blank">Shop Gearbox</a><a class="btn ghost" href="#gbx-power-v2">Siva's pick: GBX Power V2</a></div>
  </div>
  <figure class="hero-art" style="margin:0;text-align:center"><img src="assets/paddles/product/gearbox-pressure-x-8e.jpg" alt="Gearbox Pressure X 8E on the Pickleball RX Leader Board" width="300" height="450" style="border-radius:14px;max-width:300px;width:100%;height:auto;background:#fff;object-fit:contain"></figure>
</div></section>
<div class="wrap">
<section id="gbx-power-v2">
  <div class="gbx-feature">
    <img src="assets/news/gearbox-gbx-power-v2-promo.jpg" alt="Gearbox GBX Power V2 promo card: Gen 3+, Tier 1, durable grit. Best Gen 3 I've tried this year. Five stars from Siva, Pickleball RX. $149.99, code PBRX for 10% off" width="1080" height="1920" loading="lazy" style="max-width:380px;justify-self:center">
    <div>
      <span class="tag">Siva's pick &#9733;&#9733;&#9733;&#9733;&#9733;</span>
      <h2 style="margin:8px 0 6px">GBX Power V2: the best Gen 3 I've tried this year</h2>
      <blockquote class="section-lead" style="margin:0 0 6px;padding-left:14px;border-left:4px solid #fcb92d">&ldquo;Such a great paddle. Gearbox hit it out of the park. I usually never say this, but it's one of the best in the current market, especially for the price.&rdquo;</blockquote>
      <p class="muted" style="margin-top:0">&mdash; Siva, Pickleball RX</p>
      <div class="gbx-facts">
        <div><b>Gen 3+</b><span>Tier 1, durable grit</span></div>
        <div><b>Flat Top</b><span>shape, 16 mm core</span></div>
        <div><b>$149.99</b><span>price</span></div>
        <div><b>$134.99</b><span>with code PBRX</span></div>
      </div>
      <p style="margin:10px 0 0"><strong>Measured in our <a href="specs.html#gearbox-gbx-power">Spec Lab</a>:</strong> swing weight 118, twist weight 6.30, static weight 8.00 oz.</p>
      {code_box("Gearbox")}
      <div class="btn-row"><a class="btn yellow" href="{GEARBOX_SHOP}" rel="sponsored noopener" target="_blank">Order at gearboxsports.com</a></div>
      <p class="muted" style="font-size:.88rem;margin-top:12px">It has been through our X-ray and 4K microscope (<a href="xray/gearbox-gbx-power-v2.html">X-ray</a>, <a href="grit.html#gearbox-gbx-power">SpinLock grit</a>). The 960 fps spin rig is next.</p>
    </div>
  </div>
</section>
<section>
  <h2>Rafael's story</h2>
  <p class="section-lead">Rafael Filippini moved to the U.S. from Mexico as a young child, before he spoke English. He joined the Marines, where he first worked with composites on high-performance aircraft, then studied engineering while playing professional racquetball. After 13 years with a racquetball equipment maker, he founded Gearbox in 2007 as a racquetball racquet company.</p>
  <p class="section-lead">He first saw pickleball in 2009 in St. George, Utah, where older players beat him and his friends. Gearbox added pickleball paddles in 2015, and Rafael set out to give players "an actual edge" rather than a new color or logo. Today Gearbox sells in close to 30 countries, is the official paddle of the National Pickleball League, and holds a long list of its own patents, including the SST carbon-rib core we see in our X-rays.</p>
  <p class="muted" style="font-size:.85rem">Sources: <a href="https://www.thedinkpickleball.com/the-story-behind-gearbox-pickleball-50-patents-in-10-years/" rel="noopener">The Dink</a> and the <a href="https://sdbj.com/sports-2/san-diego-businesses-net-success-with-pickleball/" rel="noopener">San Diego Business Journal</a>.</p>
</section>
<section style="padding-top:0">
  <h2>The paddles we've tested</h2>
  <div class="spot-grid">
    {_gb_card("GBX Power V2", "assets/paddles/product/gearbox-gbx-power-v2.jpg", "gearbox-gbx-power-v2", None, "", "gearbox-gbx-power", "Number 2 on our Leader Board.")}
    {_gb_card("Pressure X 8E", "assets/paddles/product/gearbox-pressure-x-8e.jpg", "gearbox-pressure-x-8e", _gb_e, "gearbox-pressure-xe", "gearbox-pressure-x-8e", "The Flat Top Hybrid is number 5 on our Leader Board.")}
    {_gb_card("Pressure X 8M", "assets/paddles/product/gearbox-pressure-xm.jpg", "gearbox-pressure-xm", _gb_m, "gearbox-pressure-x-m", "", "The MPP-foam sibling of the 8E.")}
  </div>
</section>
<section id="lab" style="padding-top:0">
  <h2>What our labs found</h2>
  <div class="tools">
    <a class="tool" href="xray/gearbox-pressure-x-8e.html"><div class="ico">X</div><h3>Inside the core</h3><p>Both paddles show Gearbox's SST carbon ribs running through the foam core, with a TPE perimeter band.</p><span class="go">See the X-ray &rarr;</span></a>
    <a class="tool" href="spin.html#gearbox-pressure-xe"><div class="ico">RPM</div><h3>Spin</h3><p>{f'The 8E averaged {_gb_e["avg"]:,} RPM new, tied for the highest of any USAP-approved paddle on our 960 fps rig.' if _gb_e else "Measured on our 960 fps rig."}</p><span class="go">See spin results &rarr;</span></a>
    {('<a class="tool" href="spin.html#dur-gearbox-pressure-x-m"><div class="ico">&#8635;</div><h3>Spin that lasts</h3><p>We re-tested the 8M after 40+ hours of play. It averaged 2,045 RPM new and 2,115 RPM after. Verdict: no loss of spin.</p><span class="go">See durability &rarr;</span></a>') if _gb_mdur else ""}
    <a class="tool" href="grit.html#gearbox-pressure-x-8e"><div class="ico">&micro;</div><h3>Under the microscope</h3><p>The 8E's SpinLock silicon carbide grit under a 4K microscope.</p><span class="go">See the grit &rarr;</span></a>
  </div>
</section>
</div>""", 0, "", desc="Gearbox Pickleball brand spotlight: founder Rafael Filippini's story and our X-ray, microscope and spin results for the Pressure X 8E and 8M.", image="assets/paddles/product/gearbox-pressure-x-8e.jpg", image_alt="Gearbox Pressure X 8E pickleball paddle", crumbs=[("Gearbox Pickleball", None)]))

# ---------- Brand spotlight: FLiK ----------
# Photo of Fred supplied by Siva. Story from Fred's own article on flikpickleball.com, The Kitchen and The Dink.
FLIK_SHOP = "https://flikpickleball.com/"
_xr = {x["slug"]: x for x in XRAY}


def _flik_card(slug, model):
    x = _xr[slug]
    return (f'<div class="card" style="padding:18px"><a href="xray/{slug}.html"><img src="assets/xray/{slug}-labeled.jpg" alt="Labeled X-ray of the FLiK {e(model)}" loading="lazy" style="width:100%;height:auto;border-radius:10px;display:block"></a>'
            f'<div class="muted" style="font-size:.75rem;text-transform:uppercase;letter-spacing:.06em;font-weight:700;margin-top:12px">FLiK</div><h3 style="margin:2px 0 6px">{e(model)}</h3>'
            f'<p style="font-size:.95rem;margin:10px 0"><strong>Core:</strong> {e(x["core"])}, {e(x["thickness"])}.<br><strong>Face:</strong> {e(x["face"])}.<br><strong>Size:</strong> {e(x["size"])}.</p>'
            f'<div class="badges"><a class="badge" href="xray/{slug}.html">X-ray</a></div></div>')


write("flik-pickleball.html", page("FLiK Pickleball Paddles: Fred Robinson & Discount Code | Pickleball Rx", f"""
<section class="hero" style="padding:48px 0"><div class="wrap">
  <div>
    <span class="brand-logo"><img src="assets/brands/flik-logo.png" alt="FLiK Pickleball logo" width="484" height="204" style="height:64px;width:auto"></span><br>
    <span class="tag">Brand spotlight: FLiK Pickleball</span>
    <h1>Athlete. Inventor. <em>Founder.</em></h1>
    <p>Meet Fred Robinson, the person behind FLiK. He built sports gear to fix his own injury first, then brought the same thinking to pickleball paddles.</p>
    <div class="btn-row"><a class="btn yellow" href="{FLIK_SHOP}" rel="noopener" target="_blank">Visit FLiK</a><a class="btn ghost" href="#lab">See inside the paddles</a></div>
  </div>
  <figure class="hero-art" style="margin:0;display:block"><img src="assets/paddles/product/flik-fred-robinson.jpg" alt="Fred Robinson, founder of FLiK Pickleball, in a FLiK cap and shirt" width="621" height="731" style="display:block;margin:0 auto;border-radius:14px;max-width:380px;width:100%;height:auto"></figure>
</div></section>
<div class="wrap">
<section style="padding-bottom:0">{code_box("FLiK")}</section>
<section>
  <h2>Fred's story</h2>
  <p class="section-lead">Fred volunteered for the 101st Airborne right after high school, and later trained with Navy SEALs and Special Forces. He was also a tennis player with a hamstring injury that wouldn't go away. The sleeves he tried kept sliding down or didn't help, so he started Body Helix and made his own compression gear.</p>
  <p class="section-lead">When he took up pickleball, he thought many popular paddles used cheap materials, and he said the handles "just did not feel solid." With Dr. Tom Parker and Joann Nicodemus, he released the Body Helix X-1 in 2023 with a solid molded handle, an idea borrowed from tennis. In 2026 the paddles became their own brand, FLiK.</p>
  <blockquote class="section-lead" style="margin:0 0 6px;padding-left:14px;border-left:4px solid #fcb92d">&ldquo;I have personally designed and tested every single product we have.&rdquo;</blockquote>
  <p class="muted" style="margin-top:0">&mdash; Fred Robinson, who says he still competes</p>
  <p class="muted" style="font-size:.85rem">Sources: <a href="https://flikpickleball.com/blogs/news/fred-robinson-the-visionary-behind-bh-and-flik-pickleball" rel="noopener">Fred's own story on FLiK's site</a> and <a href="https://thekitchenpickle.com/blogs/gear/flik-pickleball-putting-players-first-company-sees-rapid-growth/" rel="noopener">The Kitchen</a>.</p>
</section>
<section id="lab" style="padding-top:0">
  <h2>Inside the FLiKs we've X-rayed</h2>
  <p class="section-lead">Two foam-core FLiKs, two different ideas: drilled holes in the F1, cork pads in the Falcon.</p>
  <div class="spot-grid">{_flik_card("flik-f1", "F1 Elongated")}{_flik_card("flik-falcon", "Falcon Elongated")}</div>
</section>
<section style="padding-top:0">
  <h2>One we haven't tested: the F3</h2>
  <p class="section-lead">FLiK's F3 came out in 2026 with three foams in one core: high-density EPP in the center, a mid-density EPP ring, and a soft EVA ring on the outside. It comes in elongated, hybrid and widebody shapes. Those details come from <a href="https://www.thedinkpickleball.com/innovation-over-monetization-inside-fliks-quietly-disruptive-paddle-philosophy/" rel="noopener">The Dink</a>, not from our labs.</p>
</section>
</div>""", 0, "", desc="FLiK Pickleball brand spotlight: founder Fred Robinson's story, from the 101st Airborne to Body Helix to paddles, plus our F1 and Falcon X-rays.", image="assets/paddles/product/flik-fred-robinson.jpg", image_alt="Fred Robinson, founder of FLiK Pickleball", crumbs=[("FLiK Pickleball", None)]))

# ---------- Brand spotlight: Witness ----------
# Public press only. Drop an owner photo at assets/paddles/product/witness-thomas-wilson.jpg and it appears in the hero.
WITNESS_SHOP = "https://witnesspickleball.com/"
_wit_photo = "assets/paddles/product/witness-thomas-wilson.jpg"
_wit_fig = (f'<figure class="hero-art" style="margin:0;display:block"><img src="{_wit_photo}" alt="Thomas Wilson, founder of Witness Pickleball, lifting a tournament trophy during his pro career" width="500" height="625" style="display:block;margin:0 auto;border-radius:14px;max-width:380px;width:100%;height:auto"><figcaption style="text-align:center">Thomas in his pro tour days.</figcaption></figure>'
            if os.path.exists(os.path.join(OUT, _wit_photo)) else "")
write("witness-pickleball.html", page("Witness Pickleball: Thomas Wilson & the Rival Paddle | Pickleball Rx", f"""
<section class="hero" style="padding:48px 0"><div class="wrap"{'' if _wit_fig else ' style="grid-template-columns:minmax(0,1fr)"'}>
  <div>
    <span class="brand-logo"><img src="assets/brands/witness-logo.png" alt="Witness Pickleball logo" width="392" height="70" style="height:40px;width:auto"></span><br>
    <span class="tag">Brand spotlight: Witness Pickleball</span>
    <h1>A different kind of <em>comeback</em>.</h1>
    <p>Thomas Wilson won three PPA Tour gold medals and was known on tour for tinkering with his paddles. When his health took him off the tour, he and his wife, Brittany, started a paddle brand of their own.</p>
    <div class="btn-row"><a class="btn yellow" href="{WITNESS_SHOP}" rel="noopener" target="_blank">Visit Witness</a><a class="btn ghost" href="#rival">See the Rival</a></div>
  </div>
  {_wit_fig}
</div></section>
<div class="wrap">
<section style="padding-bottom:0">{code_box("Witness")}</section>
<section>
  <h2>Thomas's story</h2>
  <p class="section-lead">On tour, Thomas was known as a paddle nerd. He had a workstation in his garage where he added weight, changed grips and shaved down handles, and he gave sponsors feedback on their prototypes. He also helped the Los Angeles Mad Drops win the 2023 Major League Pickleball title.</p>
  <p class="section-lead">Lung problems have kept him out of pro events since 2024. He stayed close to the game, including as a Pickleballtv commentator, and spent more than a year on a paddle he would want to use on tour, with two weeks inside factories in China building and testing prototypes.</p>
  <blockquote class="section-lead" style="margin:0 0 6px;padding-left:14px;border-left:4px solid #fcb92d">&ldquo;If I can't be on the court, I'm going to be near it.&rdquo;</blockquote>
  <p class="muted" style="margin-top:0">&mdash; Thomas Wilson, to The Kitchen</p>
  <h2 style="margin-top:28px">Why "Witness"?</h2>
  <p class="section-lead">The name partly honors the people who watched Thomas and Brittany come through some hard years. It's also a question for every player: people see how you compete and carry yourself, so what mark do you want to leave? The company's line is "Play to Leave a Mark."</p>
</section>
<section id="rival" style="padding-top:0">
  <h2>The first paddle: the Rival</h2>
  <div class="gbx-facts">
    <div><b>16 mm</b><span>MPP foam core, EVA foam edge</span></div>
    <div><b>Elongated</b><span>16.5 x 7.4 in, 5.6 in handle</span></div>
    <div><b>AdaptSpin</b><span>carbon face, silicon carbide grit</span></div>
    <div><b>$239</b><span>$204 with code PBRX</span></div>
  </div>
  <p class="section-lead" style="margin-top:14px">The EVA edge gets wider toward the throat, which is meant to let the paddle flex and hold the ball a little longer. A flat-top hybrid and a widebody are in the works.</p>
  <p class="muted"><strong>We haven't tested the Rival.</strong> These specs were published by others, not measured in our labs.</p>
  <p class="muted" style="font-size:.85rem">Sources: <a href="https://thekitchenpickle.com/blogs/gear/witness-pickleball-thomas-wilson-rival-paddle-launch/" rel="noopener">The Kitchen</a>, <a href="https://empowerpickleball.com/thomas-wilson-witness-pickleball-rival-paddle/" rel="noopener">Empower Pickleball</a> and <a href="https://pickleball.com/news/thomas-wilson-announces-new-paddle-company" rel="noopener">Pickleball.com</a>.</p>
</section>
</div>""", 0, "", desc="Witness Pickleball brand spotlight: how former PPA Tour pro Thomas Wilson and his wife, Brittany, started a paddle brand, and what's in the Rival.", image=_wit_photo, image_alt="Thomas Wilson, founder of Witness Pickleball", crumbs=[("Witness Pickleball", None)]))

# ---------- Pro paddles (reference list from public sources; not our testing) ----------
PROS = json.load(open(os.path.join(ROOT, "data", "pros.json")))
_PSRC = PROS["sources"]
_xray_slugs = {x["slug"] for x in XRAY}
_grit_names = {g["name"] for g in LABS["grit"]}


def _pro_paddle(p):
    if p.get("status") == "unconfirmed" and not p.get("brand"):
        note = f'<br><span class="muted" style="font-size:.82rem">{e(p["note"])}</span>' if p.get("note") else ""
        return f'<span class="muted">Unconfirmed</span>{note}'
    out = f'<strong>{e(p["brand"])}</strong> {e(p["paddle"])}'
    if p.get("status") == "sponsor":
        out += ' <span class="muted" style="font-size:.82rem">(paddle sponsor)</span>'
    if p.get("note"):
        note = e(p["note"])
        if p.get("src"): note = f'<a href="{e(_PSRC[p["src"]]["url"])}" rel="noopener">{note}</a>'
        out += f'<br><span class="muted" style="font-size:.82rem">{note}</span>'
    return out


def _pro_labs(p):
    links = []
    if p.get("xray") in _xray_slugs: links.append(f'<a class="badge" href="xray/{p["xray"]}.html">X-ray</a>')
    if p.get("grit") in _grit_names: links.append(f'<a class="badge" href="grit.html#{slugify(p["grit"])}">Grit</a>')
    return " ".join(links) or '<span class="muted">&ndash;</span>'


def _pro_table(rows, tid):
    body = "".join(
        f'<tr><td class="num">{p["rank"]}</td><td style="white-space:normal"><strong>{e(p["name"])}</strong></td>'
        f'<td style="white-space:normal">{_pro_paddle(p)}</td><td>{_pro_labs(p)}</td></tr>' for p in rows)
    return (f'<div class="table-wrap"><table class="db" id="{tid}" style="min-width:560px"><thead><tr><th>Rank</th><th>Player</th><th>Paddle</th><th>Our labs</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


_ppa_all = PROS["ppa_men"] + PROS["ppa_women"]
_brand_n = {}
for p in _ppa_all:
    if p.get("brand"): _brand_n[p["brand"]] = _brand_n.get(p["brand"], 0) + 1
_top_brands = sorted(_brand_n.items(), key=lambda kv: (-kv[1], kv[0]))[:6]
_brand_tiles = "".join(f'<div style="background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:12px 14px"><b style="font-size:1.5rem">{n}</b> <span style="font-weight:700">{e(b)}</span></div>' for b, n in _top_brands)
_app_html = "".join(f'<h3 style="margin-top:22px">APP {e(d["division"].lower())}</h3>{_pro_table(d["players"], "app-" + slugify(d["division"]))}' for d in PROS["app"])
_s = lambda k: f'<a href="{e(_PSRC[k]["url"])}" rel="noopener">{e(_PSRC[k]["name"])}</a>'
_ppa_src_html = "; ".join(f'{e(x["who"][0].lower() + x["who"][1:])}: {_s(x["src"])} ({_fmt_date(_PSRC[x["src"]]["asof"])})' for x in PROS["ppa_paddle_sources"])
_ev = PROS["last_event"]
_ev_rows = "".join(
    f'<tr><td style="white-space:normal">{e(w["event"]) if i == 0 else ""}</td><td style="white-space:normal"><strong>{e(p["name"])}</strong></td>'
    f'<td style="white-space:normal">{_pro_paddle(p)}</td><td>{_pro_labs(p)}</td></tr>' for w in _ev["winners"] for i, p in enumerate(w["players"]))

write("pros.html", page("What paddles do the pros use? PPA and APP | Pickleball Rx", f"""
<section class="hero" style="padding:44px 0"><div class="wrap" style="grid-template-columns:1fr"><div>
  <span class="tag">Pro paddles</span>
  <h1>What the <em>top-ranked pros</em> play.</h1>
  <p>The paddle each top PPA and APP player is using, ordered by current tour ranking. A reference list from public sources, updated {_fmt_date(PROS["updated"])} and refreshed every two weeks. This is not Pickleball RX testing.</p>
</div></div></section>
<div class="wrap">
<section>
  <h2>Most-used brands</h2>
  <p class="section-lead">Count of players in the PPA top 20 men and top 20 women using each brand.</p>
  <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px">{_brand_tiles}</div>
</section>
<section style="padding-top:0" id="last-event">
  <h2>Last tournament: {e(_ev["name"])}</h2>
  <p class="section-lead">The winners at the most recent {e(_ev["tour"])} stop (finals {_fmt_date(_ev["final_date"])}) and their paddles. Results: {_s(_ev["src"])}. {e(_ev["paddle_note"])}</p>
  <div class="table-wrap"><table class="db" id="last-event-table" style="min-width:560px"><thead><tr><th>Event</th><th>Winner</th><th>Paddle</th><th>Our labs</th></tr></thead><tbody>{_ev_rows}</tbody></table></div>
</section>
<section style="padding-top:0" id="ppa-men">
  <h2>PPA Tour: top 20 men</h2>
  <p class="section-lead">Ranking: {_s("ppa_rank")} (checked {_fmt_date(_PSRC["ppa_rank"]["checked"])}). These rankings combine doubles, mixed and singles. Most recent paddle we could confirm. Sources: {_ppa_src_html}.</p>
  {_pro_table(PROS["ppa_men"], "ppa-men-table")}
</section>
<section style="padding-top:0" id="ppa-women">
  <h2>PPA Tour: top 20 women</h2>
  <p class="section-lead">Same ranking and paddle sources as the men&rsquo;s list.</p>
  {_pro_table(PROS["ppa_women"], "ppa-women-table")}
</section>
<section style="padding-top:0" id="app">
  <h2>APP Tour: top 5 by division</h2>
  <p class="section-lead">Ranking: {_s("app_rank")} (updated {_fmt_date(_PSRC["app_rank"]["asof"])}). Jack Munro&rsquo;s sponsor is from {_s("kitchen_deals")}; Megan Fudge&rsquo;s signature paddle is from {_s("franklin_fudge")}.</p>
  {_app_html}
</section>
<section style="padding-top:0"><div class="note"><strong>About this list.</strong> Rankings and paddle deals change often, and pros sometimes play unreleased or custom paddles. &ldquo;Unconfirmed&rdquo; means we couldn&rsquo;t find a reliable current source, so we didn&rsquo;t guess. The <strong>Our labs</strong> column links to our own X-ray or Grit Lab results where we have them for that paddle model; a pro&rsquo;s paddle may be a custom build. Know a pro&rsquo;s current paddle? <a href="about.html#contact">Tell us</a>.</div></section>
</div>""", 0, "pros", desc="The paddles used by the top-ranked PPA Tour and APP Tour pickleball pros, by ranking, with sources and dates.", crumbs=[("Pro paddles", None)]))

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalog_page.py")).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "compare_page.py")).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rx_page.py")).read())

# Old addresses that search engines still list from before this site was built.
OLD_URLS = {"about/index.html": "about.html", "gallery/index.html": "lab.html"}
for _old, _new in OLD_URLS.items():
    write(_old, f'<!doctype html><meta charset="utf-8"><title>Moved | Pickleball Rx</title><meta http-equiv="refresh" content="0; url=/{_new}"><link rel="canonical" href="{SITE_URL}/{_new}"><a href="/{_new}">This page moved</a>')
write(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY)

write("404.html", page("Page not found | Pickleball Rx", '<article class="article"><h1>Page not found</h1><p>That page doesn\'t exist. <a href="/">Go to the home page</a>.</p></article>', 0, desc="That page doesn't exist on Pickleball Rx.", noindex=True, root="/")
      .replace('<link rel="canonical" href="__PAGE_URL__">\n', "").replace('<meta property="og:url" content="__PAGE_URL__">\n', ""))


# ---------- sitemap.xml and robots.txt (every indexable page; noindex pages are left out) ----------
_prio = {"index.html": "1.0", "paddles.html": "0.9", "lab.html": "0.9", "best.html": "0.9", "finder.html": "0.9",
         "grit.html": "0.8", "spin.html": "0.8", "specs.html": "0.8", "arm-score.html": "0.8", "pros.html": "0.8", "codes.html": "0.8", "best-pickleball-paddles-for-tennis-elbow.html": "0.8"}
import datetime as _dt
_today = _dt.date.today().isoformat()
_old_lastmod = {}
try:
    for _loc, _lm in _re_seo.findall(r"<loc>([^<]+)</loc>(?:<lastmod>([^<]+)</lastmod>)?", open(os.path.join(OUT, "sitemap.xml")).read()):
        if _lm: _old_lastmod[_loc] = _lm
except OSError:
    pass


def _sm_url(pth):
    loc = page_url(pth)
    lm = _today if pth in CHANGED or loc not in _old_lastmod else _old_lastmod[loc]
    imgs = "".join(f"<image:image><image:loc>{e(u)}</image:loc></image:image>" for u in SITEMAP_IMAGES.get(pth, []))
    return f"  <url><loc>{e(loc)}</loc><lastmod>{lm}</lastmod><priority>{_prio.get(pth, '0.7' if '/' not in pth else '0.6')}</priority>{imgs}</url>\n"


write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
      + "".join(_sm_url(pth) for pth in sorted(SITEMAP, key=lambda q: (q != "index.html", "/" in q, q))) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")

print("Built", len(PADDLES), "paddles into", OUT)
