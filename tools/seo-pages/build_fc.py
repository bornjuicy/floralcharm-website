# Builds the Floral Charm guide pages (static HTML) into the floralcharm.shop clone.
# Facts come only from the live homepage, llms.txt and its JSON-LD (21 Dec 2026).
import json, os, sys, html
from urllib.parse import quote

# Run from the repo root:  python tools/seo-pages/build_fc.py   (then python tools/seo-pages/check_facts.py)
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", ".."))
SITE = "https://floralcharm.shop"
WA = "https://wa.me/6584941446?text="
GEN_WA = "Hi Floral Charm! I'd like to order."
REF = "Design reference · made to order, designs can be customised"

def wa(msg):
    return WA + quote(msg, safe="!'()*-._~")

def esc(s):
    return html.escape(s, quote=True)

PAGES = [
    ("preserved-flowers-singapore", "Preserved flowers"),
    ("corporate-flowers-singapore", "Corporate"),
    ("valentines-day-flowers-singapore", "Valentine's"),
    ("soap-crochet-ceramic-flowers-singapore", "Soap, crochet, ceramic"),
    ("flower-delivery-singapore", "Delivery"),
]
FOOT_NAMES = {
    "preserved-flowers-singapore": "Preserved flowers",
    "corporate-flowers-singapore": "Corporate flowers",
    "valentines-day-flowers-singapore": "Valentine's Day flowers",
    "soap-crochet-ceramic-flowers-singapore": "Soap, crochet &amp; ceramic flowers",
    "flower-delivery-singapore": "Flower delivery",
}

# Delivery fees: Nicol, 21 Dec 2026 ("for delivery we charge $25 island wide and additional $10 for town/sentosa/tuas
# kind of area. Delivery includes specific date and time request."). check_facts.py allows only these amounts besides
# homepage prices.
FEE_ISLAND, FEE_EXTRA, FEE_FAR = "25", "10", "35"
FAR_AREAS = "town/CBD, Sentosa, Tuas and similar areas"

FLORIST = {
    "@type": "Florist", "@id": SITE + "/#florist", "name": "Floral Charm", "url": SITE + "/",
    "telephone": "+65 8494 1446", "email": "contact@bornjuicy.sg",
    "image": SITE + "/assets/og.jpg", "logo": SITE + "/assets/fc-logo.png",
    "address": {"@type": "PostalAddress", "streetAddress": "68 Geylang Bahru #01-3233", "addressLocality": "Singapore",
                "addressRegion": "Geylang Bahru", "postalCode": "330068", "addressCountry": "SG"},
    "geo": {"@type": "GeoCoordinates", "latitude": 1.3224248, "longitude": 103.8700395},
    "areaServed": {"@type": "Country", "name": "Singapore"},
    "parentOrganization": {"@type": "Organization", "name": "Born Juicy Pte Ltd", "url": "https://bornjuicy.sg/"},
    "sameAs": ["https://www.instagram.com/floralcharmsg/", "https://www.carousell.sg/u/floralcharm/"],
}

WA_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.8-1.2.2-.6.2-1.1.1-1.2l-.5-.3z"/></svg>'

def g(name, size):  # gallery reference photo paths
    return f"/media/g-{name}-{size}.webp"

def ref_img(name, alt, w, h=1260):
    """A free-licence design reference from the homepage galleries (captioned, never in structured data)."""
    return dict(src=g(name, 840), srcset=f"{g(name,560)} 560w, {g(name,840)} 840w, {g(name,1260)} 1260w",
                w=w, h=h, alt="Reference: " + alt, cap=REF, ref=True)

OWN = {
    "sig1": dict(src="/media/sig1-880.webp", srcset="/media/sig1-540.webp 540w, /media/sig1-880.webp 880w", w=880, h=1100,
                 alt="A round dome of red roses in white ruffled wrap with a cream satin bow, made in our studio",
                 cap="Made in our studio", ref=False),
    "sig2": dict(src="/media/sig2-720.webp", srcset="/media/sig2-420.webp 420w, /media/sig2-720.webp 720w", w=720, h=900,
                 alt="Dusty-pink roses in a black wrap laced with pink satin ribbon, made in our studio",
                 cap="Made in our studio", ref=False),
}

def img_tag(im, sizes, eager=False):
    ss = f' srcset="{im["srcset"]}" sizes="{sizes}"' if im.get("srcset") else ""
    load = ' fetchpriority="high" decoding="async"' if eager else ' loading="lazy" decoding="async"'
    return f'<img src="{im["src"]}"{ss} width="{im["w"]}" height="{im["h"]}" alt="{esc(im["alt"])}"{load}>'

def frame(f1, f2):
    return ('<div class="pframe">'
            f'<figure class="f1">{img_tag(f1, "(min-width:900px) 354px, 66vw", eager=True)}<figcaption>{esc(f1["cap"])}</figcaption></figure>'
            f'<figure class="f2">{img_tag(f2, "(min-width:900px) 260px, 48vw")}<figcaption>{esc(f2["cap"])}</figcaption></figure>'
            '</div>')

def strip(items):
    lis = []
    for label, im in items:
        lis.append(f'<li><figure><div class="ph">{img_tag(im, "(min-width:900px) 280px, 64vw")}</div>'
                   f'<figcaption><b>{esc(label)}</b>{esc(im["cap"])}</figcaption></figure></li>')
    return f'<div class="strip rv" style="--n:{len(items)}"><ul>{"".join(lis)}</ul></div>'

def chips(items):
    return '<ul class="chips">' + "".join(f'<li class="glass-l">{c}</li>' for c in items) + '</ul>'

RATING = '<b>4.92</b><span class="stars" aria-hidden="true">★★★★★</span><span><span class="sr">4.92 out of 5 from </span>377 Carousell reviews <small>as of 6 Nov 2026</small></span>'

def steps(items):
    return '<ol class="steps rv">' + "".join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in items) + '</ol>'

ORDER_STEPS = [
    ("Pick a look", "Choose a design, or send us a photo, a colour or just a vibe."),
    ("WhatsApp us", "Share the date, delivery address, budget and your card message."),
    ("Confirm", "We send the final design and price. Pay to lock in your date."),
    ("Delivery or pickup", "Same-day delivery available, pickup, or a studio visit by appointment."),
]

COMPARE = '''<div class="cards c3 rv">
  <div class="card"><h3>Preserved</h3><dl><dt>Lasts</dt><dd>Many months, often a year or more indoors</dd><dt>Water</dt><dd>None</dd><dt>Best for</dt><dd>Anniversaries, keepsakes</dd></dl></div>
  <div class="card"><h3>Soap</h3><dl><dt>Lasts</dt><dd>Many months, kept dry</dd><dt>Feel</dt><dd>Velvety, rich colour, light scent</dd><dt>Best for</dt><dd>Big statement bouquets, gifts</dd></dl></div>
  <div class="card"><h3>Fresh</h3><dl><dt>Lasts</dt><dd>About a week</dd><dt>Water</dt><dd>Fresh water every day or two</dd><dt>Best for</dt><dd>Birthdays, events, same-day</dd></dl></div>
</div>'''

def faq_html(faq):
    out = ['<div class="faq rv">']
    for q, a in faq:
        out.append(f'<details><summary>{esc(q)}</summary><p>{a}</p></details>')
    out.append('</div>')
    return "".join(out)

def strip_tags(s):
    import re
    return html.unescape(re.sub(r"<[^>]+>", "", s))

def related(slug, items):
    cards = "".join(f'<a href="{href}"><b>{t}</b><span>{d}</span></a>' for href, t, d in items)
    return f'''<section class="sec band" aria-labelledby="rel-h"><div class="wrap">
  <p class="eyebrow rv">Keep exploring</p>
  <h2 class="h2 rv" id="rel-h" style="--i:1">More from <em>Floral Charm.</em></h2>
  <div class="rel rv" style="--i:2">{cards}</div>
</div></section>'''

def visit(msg):
    return f'''<section class="sec visit" id="visit" aria-labelledby="vis-h"><div class="wrap">
  <div class="panel glass rv">
    <div><p class="eyebrow">Visit &amp; order</p><h2 class="h2" id="vis-h">Come and <em>see them.</em></h2></div>
    <div class="facts">
      <div class="fact"><h3>Studio</h3><p>68 Geylang Bahru #01-3233, Singapore 330068 · visits by appointment</p></div>
      <div class="fact"><h3>WhatsApp</h3><p><a href="{wa(GEN_WA)}" target="_blank" rel="noopener">+65 8494 1446</a> · same-day delivery available</p></div>
      <div class="fact"><h3>Delivery</h3><p>Across Singapore, arranged on WhatsApp · <a href="/flower-delivery-singapore/">delivery fees</a></p></div>
      <div class="fact"><h3>Email</h3><p>contact@bornjuicy.sg</p></div>
      <a class="wa" href="{wa(msg)}" target="_blank" rel="noopener">{WA_ICON}Order on WhatsApp</a>
    </div>
  </div>
</div></section>'''

def nav(slug):
    links = ['<a href="/#collections">Collections</a>']
    for s, name in PAGES:
        cur = ' aria-current="page"' if s == slug else ""
        links.append(f'<a href="/{s}/"{cur}>{name}</a>')
    # "Guides" tab (Nicol 22 Dec 2026): one menu item; the list of guides lives only on /guides/.
    gcur = ' aria-current="page"' if slug == "guides" or slug.startswith("guides/") else ""
    links.append(f'<a href="/guides/"{gcur}>Guides</a>')
    links_html = "\n      ".join(links)
    sheet = "\n  ".join(links) + f'\n  <a href="#visit">Visit</a>\n  <a class="tel2" href="{wa(GEN_WA)}" target="_blank" rel="noopener">WhatsApp +65 8494 1446</a>'
    return f'''<header class="nav" id="nav">
  <div class="nav-in">
    <a class="brand" href="/" aria-label="Floral Charm home">
      <img class="sprig" src="/media/fc-sprig.webp" width="155" height="176" alt="">
      <img class="word" src="/media/fc-word.webp" width="628" height="60" alt="Floral Charm">
    </a>
    <nav class="links" aria-label="Flower guides">
      {links_html}
    </nav>
    <button class="icon-btn" id="snd" type="button" data-snd aria-pressed="true" aria-label="Tap sound"><svg class="on" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M4 10v4h3l5 4V6L7 10H4z"/><path d="M16 9a4 4 0 0 1 0 6M18.5 6.5a7.5 7.5 0 0 1 0 11"/></svg><svg class="off" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M4 10v4h3l5 4V6L7 10H4z"/><path d="M17 10l4 4M21 10l-4 4"/></svg></button>
    <button class="icon-btn menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="sheet" aria-label="Menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M5 8h14M5 12h14M5 16h14"/></svg></button>
    <a class="wa" aria-label="Order on WhatsApp" href="{wa(GEN_WA)}" target="_blank" rel="noopener">{WA_ICON}<span>Order<span class="t-long"> on WhatsApp</span></span></a>
  </div>
</header>
<div class="sheet" id="sheet">
  {sheet}
</div>'''

def footer():
    fl = "".join(f'<a href="/{s}/">{FOOT_NAMES[s]}</a>' for s, _ in PAGES)
    return f'''<footer>
  <div class="wrap">
    <nav class="fl" aria-label="Flower guides"><a href="/">Floral Charm home</a>{fl}<a href="/guides/">Flower guides</a><span>Sister brand: <a href="https://bornjuicy.sg/">Born Juicy</a>, fruit tea &amp; cold-pressed juice</span></nav>
    <span>© 2026 Floral Charm · Singapore florist</span>
    <span class="co">Floral Charm is a brand of <a href="https://bornjuicy.sg/">Born Juicy Pte Ltd</a>.</span>
    <span>WhatsApp +65 8494 1446 · contact@bornjuicy.sg</span>
    <button class="switch" type="button" data-snd aria-pressed="true">Tap sound: on</button>
    <button class="switch" id="mot" type="button" aria-pressed="true">Motion: on</button>
  </div>
</footer>
<div class="bar" id="bar" aria-hidden="true">
  <div class="bar-in">
    <span>Order on WhatsApp<small><span class="nw">+65 8494 1446 ·</span> <span class="nw">same-day delivery</span></small></span>
    <a class="wa" tabindex="-1" href="{wa(GEN_WA)}" target="_blank" rel="noopener">Order</a>
  </div>
</div>'''

def faq_section(p):
    return f'''<section class="sec band blush" aria-labelledby="faq-h"><div class="wrap">
  <p class="eyebrow rv">Questions</p>
  <h2 class="h2 rv" id="faq-h" style="--i:1">{p["faq_h"]}</h2>
  {faq_html(p["faq"])}
</div></section>'''

def page(p):
    url = f"{SITE}/{p['slug']}/"
    parents = p.get("parents", [])  # [(name, href)] between home and this page, e.g. the guides hub
    crumbs_ld = [{"@type": "ListItem", "position": 1, "name": "Floral Charm", "item": SITE + "/"}]
    crumbs_ld += [{"@type": "ListItem", "position": i + 2, "name": n, "item": SITE + h} for i, (n, h) in enumerate(parents)]
    crumbs_ld.append({"@type": "ListItem", "position": len(parents) + 2, "name": html.unescape(p["crumb"]), "item": url})
    date = p.get("date", "2026-12-21")
    faq_ld = {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in p.get("faq", [])]}
    graph = [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": p["title"], "description": p["desc"], "inLanguage": "en-SG",
         "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#florist"}, "breadcrumb": {"@id": url + "#breadcrumb"},
         "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + p["f1"]["src"]}, "dateModified": date},
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": crumbs_ld},
    ] + ([faq_ld] if p.get("faq") else []) + [
        FLORIST,
    ] + p.get("extra_ld", [])
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return f'''<!doctype html>
<html lang="en-SG">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(p["title"])}</title>
<meta name="description" content="{esc(p["desc"])}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
<meta name="geo.region" content="SG"><meta name="geo.position" content="1.3224248;103.8700395"><meta name="ICBM" content="1.3224248, 103.8700395"><meta name="geo.placename" content="Singapore">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Floral Charm">
<meta property="og:locale" content="en_SG">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(p["og_title"])}">
<meta property="og:description" content="{esc(p["desc"])}">
<meta property="og:image" content="{SITE}/assets/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="A Floral Charm preserved rose keepsake in a clear acrylic case, with the Floral Charm logo">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FADDE0">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="96x96" href="/media/fc-icon-96.png"><link rel="apple-touch-icon" href="/media/fc-icon-180.png">
<script>(function(r){{var c=' js';try{{if(localStorage.getItem('fc4-calm')==='1')c+=' calm'}}catch(e){{}}r.className+=c}})(document.documentElement)</script>
<link rel="preload" href="/media/cg-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/media/jost.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/fc-pages.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{nav(p["slug"])}
<main id="main">
<section class="phero" aria-labelledby="page-h">
  <div class="wrap">
    <div>
      <ol class="crumbs" aria-label="Breadcrumb"><li><a href="/">Floral Charm</a></li>{"".join(f'<li><a href="{h}">{n}</a></li>' for n, h in parents)}<li aria-current="page">{p["crumb"]}</li></ol>
      <p class="eyebrow" style="margin-top:22px">{p["eyebrow"]}</p>
      <h1 class="h1" id="page-h">{p["h1"]} <em>{p["h1_em"]}</em></h1>
      <p class="lede">{p["lede"]}</p>
      <div class="ctas"><a class="wa dark" href="{wa(p["wa"])}" target="_blank" rel="noopener">{WA_ICON}{p["cta"]}</a><a class="ghost" href="{p["ghost"][0]}">{p["ghost"][1]}</a></div>
      {chips(p["chips"])}
    </div>
    {frame(p["f1"], p["f2"])}
  </div>
</section>
{p["body"]}
{faq_section(p) if p.get("faq") else ""}
{related(p["slug"], p["related"])}
{visit(p["wa"])}
</main>
{footer()}
<script src="/js/fc-pages.js" defer></script>
</body>
</html>
'''

# ---------------------------------------------------------------- pages
R_PRES = ("/preserved-flowers-singapore/", "Preserved flowers", "Real roses in acrylic cases and gift boxes, kept for years.")
R_CORP = ("/corporate-flowers-singapore/", "Corporate flowers", "Reception flowers, event displays and client gifts.")
R_VAL = ("/valentines-day-flowers-singapore/", "Valentine's Day flowers", "Ten preserved and soap designs for 14 Feb 2027.")
R_HAND = ("/soap-crochet-ceramic-flowers-singapore/", "Soap, crochet &amp; ceramic", "Handmade flowers that never wilt.")
R_HOME = ("/#collections", "All collections", "Preserved, fresh, soap, crochet, ceramic and Valentine's.")

P = []

P.append(dict(
    slug="preserved-flowers-singapore", crumb="Preserved flowers",
    title="Preserved Flowers Singapore | Floral Charm",
    og_title="Preserved flowers in Singapore · Floral Charm",
    desc="Preserved roses in clear acrylic cases and gift boxes, handmade to order in Singapore. No water, no care, made to keep. Order on WhatsApp.",
    eyebrow="The preserved flower series",
    h1="Preserved flowers in Singapore,", h1_em="made to keep.",
    lede="Real roses and botanicals in clear acrylic cases and gift boxes, handmade to order in our Geylang Bahru studio. No water, no care.",
    wa="Hi Floral Charm! I'd like to ask about the preserved flower series in acrylic boxes.",
    cta="Ask about preserved flowers", ghost=("/#preserved", "See the gallery"),
    chips=[RATING, "Same-day delivery available", "Made to order"],
    f1=OWN["sig1"], f2=ref_img("preserved-03", "two blush preserved rose heads in a clear acrylic display case on a pink shelf", 1002),
    body=f'''<section class="sec band" aria-labelledby="what-h"><div class="wrap split">
  <div><p class="eyebrow rv">What they are</p><h2 class="h2 rv" id="what-h" style="--i:1">Real flowers, <em>kept for years.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p>Preserved flowers are real roses and botanicals that keep their colour and shape without water. Indoors they last many months, often a year or more, so the gift stays on the shelf long after a fresh bouquet would have faded.</p>
    <p>That is why people choose them for <strong>anniversaries and keepsakes</strong>, and why companies send them as client and team gifts: there is nothing to look after.</p>
    <p>Every Floral Charm piece is made to order in your colours and arrives gift-ready with a card. Tell us the occasion, colours and date: we design it and send a photo before delivery.</p>
  </div>
</div></section>
<section class="sec band blush" aria-labelledby="series-h"><div class="wrap">
  <p class="eyebrow rv">The luxury line</p>
  <h2 class="h2 rv" id="series-h" style="--i:1">Preserved roses <em>in acrylic.</em></h2>
  <div class="cards c3 rv" style="--i:2">
    <div class="card"><h3>The flower bag</h3><p>Preserved roses and greenery in a clear acrylic case with a handle, made to carry and display.</p></div>
    <div class="card"><h3>Bouquet in a gift box</h3><p>A preserved flower bouquet presented in a gift box, in the colours you pick.</p></div>
    <div class="card"><h3>Rose heart in acrylic</h3><p>One of our ten <a class="txt-link" href="/valentines-day-flowers-singapore/">Valentine's 2027 designs</a>, ready to pre-order.</p></div>
  </div>
  {strip([("Red roses, gift box", ref_img("preserved-06", "four red preserved rose heads in a small white gift box", 1180)),
          ("White roses, dome", ref_img("preserved-01", "white preserved roses with pampas and dried botanicals under a glass dome", 869)),
          ("Blush rose, dome", ref_img("preserved-02", "a pale pink preserved rose under a glass dome tied with a pink ribbon, standing on two books", 869)),
          ("Lilac, tall dome", ref_img("preserved-04", "lilac and purple preserved flowers with eucalyptus under a tall glass dome", 869))])}
  <p class="fine">Every piece is made to order. Your own design is quoted on WhatsApp.</p>
</div></section>
<section class="sec band" aria-labelledby="cmp-h"><div class="wrap">
  <p class="eyebrow rv">Preserved, soap or fresh?</p>
  <h2 class="h2 rv" id="cmp-h" style="--i:1">Which one <em>suits them?</em></h2>
  {COMPARE}
  <p class="fine">Soap flowers are decorative, not for washing. See our <a class="txt-link" href="/soap-crochet-ceramic-flowers-singapore/">soap, crochet and ceramic flowers</a>.</p>
</div></section>
<section class="sec band blush" aria-labelledby="how-h"><div class="wrap">
  <p class="eyebrow rv">How ordering works</p>
  <h2 class="h2 rv" id="how-h" style="--i:1">Four messages to <em>beautiful.</em></h2>
  {steps(ORDER_STEPS)}
</div></section>''',
    faq_h="Preserved flowers, <em>answered.</em>",
    faq=[
        ("How long do preserved flowers last?", "Indoors, many months and often a year or more. They are real roses and botanicals that keep their colour and shape."),
        ("Do preserved flowers need water or care?", "No. Preserved flowers need no water and no care, which is why they suit keepsakes and gifts."),
        ("Can I choose the colours and size?", "Yes. Every piece is made to order in your colours. The rose builder on our homepage lets you pick 11, 52 or 99 roses, and we send the final design and price before you pay."),
        ("Do you deliver preserved flowers in Singapore?", "Yes, across Singapore. Same-day delivery is available, arranged on WhatsApp. Pickup or a studio visit by appointment is also possible."),
        ("How much does a preserved flower piece cost?", "Each piece is made to order, so we quote your design on WhatsApp and send the final design and price before you pay."),
    ],
    related=[R_CORP, R_VAL, R_HAND],
))

P.append(dict(
    slug="corporate-flowers-singapore", crumb="Corporate flowers",
    title="Corporate Flowers Singapore | Floral Charm",
    og_title="Corporate flowers and gifts in Singapore · Floral Charm",
    desc="Corporate flowers in Singapore: reception florals, event displays and client gifts in preserved, soap or ceramic flowers. Quote in 1 working day.",
    eyebrow="Corporate gifts &amp; events",
    h1="Corporate flowers in Singapore,", h1_em="made by hand.",
    lede="Reception flowers, event displays and client gifts, made by hand in our own studio, with delivery and set-up arranged with you.",
    wa="Hi Floral Charm! Business enquiry. Company:  What we need:  Date: ",
    cta="Send a business brief", ghost=("/#collections", "See our collections"),
    chips=["Quote in 1 working day", "Options at 2–3 price points", "One monthly invoice for repeat accounts"],
    f1=OWN["sig1"], f2=OWN["sig2"],
    body=f'''<section class="sec dark" aria-labelledby="do-h"><div class="wrap">
  <p class="eyebrow rv">What we make for companies</p>
  <h2 class="h2 rv" id="do-h" style="--i:1">Florals for lobbies, displays <em>and big days.</em></h2>
  <p class="lede rv" style="--i:2">One-off pieces, weekly reception flowers and full event set-ups.</p>
  <ul class="blist rv" style="--i:3">
    <li><b>Retail &amp; mall displays</b><span>Window, counter and atrium florals, changed with the season.</span></li>
    <li><b>Corporate events &amp; gifts</b><span>Welcome displays, centrepieces, photo-op florals, and client or team gifts in preserved, soap or ceramic flowers.</span></li>
    <li><b>Hotel &amp; office reception</b><span>Fresh weekly, or preserved pieces swapped monthly.</span></li>
    <li><b>Wedding-setup partners</b><span>We make the florals for your set-ups, unbranded on site.</span></li>
  </ul>
  <a class="wa rv" href="{wa("Hi Floral Charm! Business enquiry. Company:  What we need:  Date: ")}" target="_blank" rel="noopener">{WA_ICON}Send a business brief</a>
</div></section>
<section class="sec band" aria-labelledby="gift-h"><div class="wrap split">
  <div><p class="eyebrow rv">Client and team gifts</p><h2 class="h2 rv" id="gift-h" style="--i:1">Gifts that <em>outlast the meeting.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p>For client thank-yous and team gifts we make pieces in preserved, soap or ceramic flowers. <strong>Preserved roses</strong> need no water and last many months indoors, often a year or more. <strong>Soap flowers</strong> keep their shape and colour for many months when kept dry. <strong>Ceramic blossoms</strong> are hand-glazed and made to keep.</p>
    <p>Every gift is made to order in your colours and arrives gift-ready with a card. Send your brief and we reply within 1 working day, with options at 2–3 price points.</p>
    <p>See the <a href="/preserved-flowers-singapore/">preserved flower series</a> and our <a href="/soap-crochet-ceramic-flowers-singapore/">soap, crochet and ceramic flowers</a>.</p>
  </div>
</div>
<div class="wrap">{strip([("Preserved", ref_img("preserved-06", "four red preserved rose heads in a small white gift box", 1180)),
          ("Soap", ref_img("soap-03", "blush and white soap roses with baby's breath in a white quilted pot", 1028)),
          ("Ceramic", ref_img("ceramic-02", "blush-pink porcelain roses with gold-leaf flecks and sage-green leaves on a white openwork ceramic piece", 875)),
          ("Crochet", ref_img("crochet-04", "crocheted blue-and-white flowers with pearl centres in a small white pot", 1058))])}</div>
</section>
<section class="sec band blush" aria-labelledby="how-h"><div class="wrap">
  <p class="eyebrow rv">How a business order works</p>
  <h2 class="h2 rv" id="how-h" style="--i:1">From brief <em>to set-up.</em></h2>
  {steps([("Send a brief", "Your company, what you need and the date, on WhatsApp."),
          ("Get options", "A quote in 1 working day, at 2–3 price points."),
          ("Confirm", "We send the final design. Pay to lock in your date."),
          ("Delivery and set-up", "Arranged with you. Repeat accounts get one monthly invoice.")])}
</div></section>
<section class="sec band" aria-label="Sister brand"><div class="wrap">
  <p class="fine rv">Drinks for the same event? Floral Charm is a brand of Born Juicy Pte Ltd: see <a class="txt-link" href="https://bornjuicy.sg/corporate-gifts-singapore/">Born Juicy corporate drinks and gifts</a>.</p>
</div></section>''',
    faq_h="Corporate flowers, <em>answered.</em>",
    faq=[
        ("How fast do you quote for a business order?", "Within 1 working day, with options at 2–3 price points. Send your company, what you need and the date on WhatsApp."),
        ("Can you supply weekly reception flowers?", "Yes. Hotel and office reception flowers can be fresh every week, or preserved pieces swapped monthly."),
        ("Do you invoice companies monthly?", "Yes. Repeat accounts get one monthly invoice."),
        ("Which flowers work best as client gifts?", "Preserved, soap or ceramic flowers, because they need no water and keep for months. Each gift is made to order in your colours, with a card."),
        ("Do you set up florals at events?", "Yes. We make welcome displays, centrepieces and photo-op florals, with delivery and set-up arranged with you. For wedding-setup companies we work unbranded on site."),
    ],
    related=[R_PRES, R_HAND, R_HOME],
    extra_ld=[{"@type": "Service", "@id": f"{SITE}/corporate-flowers-singapore/#service", "name": "Corporate flowers and gifts",
               "serviceType": "Corporate florals", "provider": {"@id": SITE + "/#florist"},
               "areaServed": {"@type": "Country", "name": "Singapore"},
               "description": "Retail and mall displays, corporate event florals and gifts, hotel and office reception flowers, and florals for wedding-setup partners. Quote in 1 working day."}],
))

P.append(dict(
    slug="valentines-day-flowers-singapore", crumb="Valentine's Day flowers",
    title="Valentine's Day Flowers Singapore 2027 | Floral Charm",
    og_title="Valentine's Day flowers in Singapore, 14 Feb 2027 · Floral Charm",
    desc="Pre-order Valentine's Day flowers in Singapore for 14 Feb 2027: ten handmade designs in preserved and soap flowers, from rose hearts to bouquets.",
    eyebrow="Valentine's Day 2027 · pre-order",
    h1="Valentine's Day flowers in Singapore,", h1_em="for 14 Feb 2027.",
    lede="Ten designs in preserved and soap flowers, made by hand to order. Pick a design, a colour and a size, then lock in your date on WhatsApp.",
    wa="Hi Floral Charm! I'd like to pre-order a Valentine's 2027 design.",
    cta="Pre-order for Valentine's", ghost=("/#valentine", "See the gallery"),
    chips=[RATING, "Pre-order · 14 Feb 2027", "Made to order"],
    f1=OWN["sig2"], f2=ref_img("valentine-01", "a heart-shaped box packed with deep red roses, seen from above", 879),
    body=f'''<section class="sec band" aria-labelledby="ten-h"><div class="wrap">
  <p class="eyebrow rv">Valentine's 2027 · the ten designs</p>
  <h2 class="h2 rv" id="ten-h" style="--i:1">Ten ways to say it, <em>for keeps.</em></h2>
  <ol class="vlist rv" style="--i:2"><li><i>V01</i><span>Preserved Flower Bag</span></li><li><i>V02</i><span>Preserved Flower Gift Box</span></li><li><i>V03</i><span>V-Day Special Gift Box</span></li><li><i>V04</i><span>Soap Rose Heart · 52 or 99 roses</span></li><li><i>V05</i><span>Preserved Rose Heart in acrylic</span></li><li><i>V06</i><span>Soap Flower Acrylic Box</span></li><li><i>V07</i><span>33 Roses Bouquet</span></li><li><i>V08</i><span>Soap Bouquet with Teddy</span></li><li><i>V09</i><span>18 Stalks Soap Bouquet</span></li><li><i>V10</i><span>Elegant Swan Collection</span></li></ol>
  <div class="prose rv" style="--i:3;margin-top:26px"><p>Every design is made to order in preserved or soap flowers, so it keeps long after 14 February. Ask us for prices and colours on WhatsApp.</p></div>
  {strip([("Blush roses, black box", ref_img("valentine-02", "twenty-five blush-pink preserved roses packed in a black square box, one loose rose in front", 869)),
          ("Red roses, round box", ref_img("valentine-03", "a round box of tightly packed red roses, seen from above", 1137)),
          ("Red rose dome", ref_img("valentine-04", "a tight dome of red roses rising from a white box", 869)),
          ("Red roses, from our studio", OWN["sig1"])])}
</div></section>
<section class="sec band blush" aria-labelledby="cmp-h"><div class="wrap">
  <p class="eyebrow rv">Preserved or soap?</p>
  <h2 class="h2 rv" id="cmp-h" style="--i:1">Which one <em>suits them?</em></h2>
  <div class="cards c2 rv" style="--i:2">
    <div class="card"><h3>Preserved</h3><dl><dt>Lasts</dt><dd>Many months, often a year or more indoors</dd><dt>Water</dt><dd>None</dd><dt>Best for</dt><dd>Anniversaries, keepsakes</dd></dl></div>
    <div class="card"><h3>Soap</h3><dl><dt>Lasts</dt><dd>Many months, kept dry</dd><dt>Feel</dt><dd>Velvety, rich colour, light scent</dd><dt>Best for</dt><dd>Big statement bouquets, gifts</dd></dl></div>
  </div>
  <p class="fine">More on <a class="txt-link" href="/preserved-flowers-singapore/">preserved flowers</a> and <a class="txt-link" href="/soap-crochet-ceramic-flowers-singapore/">soap flowers</a>.</p>
</div></section>
<section class="sec band" aria-labelledby="own-h"><div class="wrap split">
  <div><p class="eyebrow rv">Make it yours</p><h2 class="h2 rv" id="own-h" style="--i:1">Your colour, <em>your count.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p>Want your own rose bouquet instead of one of the ten designs? The rose builder on our <a href="/#build">homepage</a> lets you pick a colour (ruby red, lilac, blush pink, sky blue, sunshine or midnight), preserved, soap or fresh flowers, and <strong>11, 52 or 99 roses</strong>, then writes the WhatsApp message for you.</p>
    <p>For the ten Valentine's designs, ask us on WhatsApp for colours and prices. We send the final design and price, then you pay to lock in your date.</p>
  </div>
</div></section>''',
    faq_h="Valentine's flowers, <em>answered.</em>",
    faq=[
        ("Can I pre-order Valentine's Day flowers now?", "Yes. Pre-orders for 14 Feb 2027 are taken on WhatsApp. We send the final design and price, and you pay to lock in your date."),
        ("What are the Valentine's 2027 designs?", "Ten designs: a preserved flower bag, two gift boxes, a soap rose heart of 52 or 99 roses, a preserved rose heart in acrylic, a soap flower acrylic box, a 33 roses bouquet, a soap bouquet with teddy, an 18 stalks soap bouquet and the Elegant Swan Collection."),
        ("Should I choose preserved or soap flowers?", "Preserved roses last many months, often a year or more indoors, with no water. Soap roses feel velvety, carry a light scent and keep for many months when kept dry. Soap flowers are decorative, not for washing."),
        ("Can I choose the colour and the number of roses?", "For the ten designs, ask us on WhatsApp for the colours. For your own rose bouquet, the rose builder on our homepage offers ruby red, lilac, blush pink, sky blue, sunshine or midnight, in 11, 52 or 99 roses."),
        ("How much are the Valentine's designs?", "Ask us on WhatsApp for prices and colours. Every design is made to order."),
    ],
    related=[R_PRES, R_HAND, R_CORP],
))

P.append(dict(
    slug="soap-crochet-ceramic-flowers-singapore", crumb="Soap, crochet &amp; ceramic flowers",
    title="Soap, Crochet & Ceramic Flowers Singapore | Floral Charm",
    og_title="Soap, crochet and ceramic flowers in Singapore · Floral Charm",
    desc="Handmade soap-flower, crochet and ceramic bouquets in Singapore. Flowers that keep their shape and colour, made to order. Order on WhatsApp.",
    eyebrow="Handmade flowers",
    h1="Soap, crochet and ceramic flowers", h1_em="in Singapore.",
    lede="Flowers that never wilt: soap roses with a gentle scent, crochet blossoms that last forever and hand-glazed ceramic bouquets, each made by hand to order.",
    wa="Hi Floral Charm! I'd like to ask about your soap, crochet and ceramic flowers.",
    cta="Ask about handmade flowers", ghost=("/#soap", "See the galleries"),
    chips=[RATING, "Same-day delivery available", "Made to order"],
    f1=OWN["sig2"], f2=ref_img("ceramic-05", "glazed ceramic blossoms in sage, plum, coral and yellow on a white wall", 945),
    body=f'''<section class="sec band" aria-labelledby="soap-h"><div class="wrap split">
  <div><p class="eyebrow rv">01 · Soap flowers</p><h2 class="h2 rv" id="soap-h" style="--i:1">Soap roses <em>that stay perfect.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p>Soap-flower roses keep their shape and colour for many months when kept dry. They feel velvety, carry a light scent and never wilt, which makes them our choice for big statement bouquets: 11 roses with baby's breath, 52 roses in five layers, or a heart of 52 or 99 roses.</p>
    <p>They are decorative, not for washing. One Carousell buyer wrote, “Expert flower bouquet maker, would definitely purchase again!” (October 2026, black soap rose bouquet).</p>
  </div>
</div></section>
<section class="sec band blush" aria-labelledby="cro-h"><div class="wrap split">
  <div><p class="eyebrow rv">02 · Crochet flowers</p><h2 class="h2 rv" id="cro-h" style="--i:1">Crochet, <em>made by hand.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p>Our crochet and pipe-cleaner blossoms last forever, and every piece is one of a kind. Buy single stems, or ask for a basket or bouquet made to order in your colours, such as our strawberry basket.</p>
  </div>
</div></section>
<section class="sec band" aria-labelledby="cer-h"><div class="wrap split">
  <div><p class="eyebrow rv">03 · Ceramic flowers</p><h2 class="h2 rv" id="cer-h" style="--i:1">Ceramic petals <em>made to keep.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p>Hand-glazed ceramic blossoms in soft pastels, wrapped in silk. Ceramic bouquets come in small, medium and large. We also make them as <a href="/corporate-flowers-singapore/">client and team gifts</a>.</p>
  </div>
</div>
<div class="wrap">{strip([("Soap", ref_img("soap-01", "pink and white soap-style roses in a small kraft pot tied with pink ribbon", 875)),
          ("Crochet", ref_img("crochet-05", "three crochet tulips in yellow, lilac and blush in a glass bottle on a windowsill", 1183)),
          ("Crochet", ref_img("crochet-01", "crochet sunflower, rose, daisy and lavender stems in two white vases", 869)),
          ("Ceramic", ref_img("ceramic-01", "five glazed ceramic daisies on wire stems in yellow, red, blue, pink and white", 945))])}
  <p class="fine">Every piece is made to order. Your own design is quoted on WhatsApp.</p></div>
</section>''',
    faq_h="Handmade flowers, <em>answered.</em>",
    faq=[
        ("Can I wash with soap flowers?", "No. Soap flowers are decorative, not for washing. They carry a light scent and keep their shape and colour."),
        ("How long do soap flowers last?", "Many months, kept dry. They never wilt and need no water."),
        ("Do crochet flowers last?", "Yes. Our crochet and pipe-cleaner blossoms last forever, and every piece is one of a kind."),
        ("What sizes do ceramic bouquets come in?", "Small, medium and large. Each is hand-glazed in soft pastels and wrapped in silk."),
        ("Can you make my own design?", "Yes. Every piece is made to order in your colours. Send a photo or an idea on WhatsApp and we quote your design."),
    ],
    related=[R_PRES, R_VAL, R_CORP],
))

R_DEL = ("/flower-delivery-singapore/", "Flower delivery", "S$" + FEE_ISLAND + " islandwide, on the date and time you pick.")

DEL_URL = SITE + "/flower-delivery-singapore/"
DEL_WA = "Hi Floral Charm! I'd like flowers delivered. Date:  Time:  Delivery area: "

def fee_table():
    return f'''<table class="fees rv" style="--i:2">
    <caption class="sr">Floral Charm delivery fees in Singapore</caption>
    <thead><tr><th scope="col">Where it's going</th><th scope="col">Delivery fee</th></tr></thead>
    <tbody>
      <tr><th scope="row">Islandwide<small>Most addresses in Singapore</small></th><td class="amt">S${FEE_ISLAND}</td></tr>
      <tr><th scope="row">Town/CBD, Sentosa, Tuas<small>and similar areas: S${FEE_ISLAND} plus S${FEE_EXTRA}</small></th><td class="amt">S${FEE_FAR}</td></tr>
      <tr><th scope="row">Your date and time<small>Ask for a specific day and time</small></th><td class="amt inc">Included</td></tr>
    </tbody>
  </table>'''

def make_card(title, text, href=None, label=None):
    link = f'<p><a class="txt-link" href="{href}">{label}</a></p>' if href else ""
    return f'<div class="card"><h3>{title}</h3><p>{text}</p>{link}</div>'

P.append(dict(
    slug="flower-delivery-singapore", crumb="Flower delivery",
    title="Flower Delivery Singapore | Islandwide S$25 | Floral Charm",
    og_title="Flower delivery in Singapore, S$25 islandwide · Floral Charm",
    desc=f"Flower delivery in Singapore: S${FEE_ISLAND} islandwide, S${FEE_FAR} to town/CBD, Sentosa and Tuas. Pick your date and time. Preserved, soap and fresh flowers.",
    eyebrow="Delivery across Singapore",
    h1="Flower delivery in Singapore,", h1_em=f"S${FEE_ISLAND} islandwide.",
    lede="Preserved, soap, crochet, ceramic and fresh flowers, made in our Geylang Bahru studio and delivered on the day and at the time you ask for.",
    wa=DEL_WA,
    cta="Order for delivery", ghost=("#fees", "See delivery fees"),
    chips=[RATING, f"S${FEE_ISLAND} islandwide", "Your date &amp; time"],
    f1=OWN["sig1"], f2=OWN["sig2"],
    body=f'''<section class="sec band" id="fees" aria-labelledby="fee-h"><div class="wrap">
  <p class="eyebrow rv">Delivery fees</p>
  <h2 class="h2 rv" id="fee-h" style="--i:1">What delivery <em>costs.</em></h2>
  {fee_table()}
  <p class="fine">Not sure which fee your address falls under? Send it to us on WhatsApp and we'll tell you before you pay.</p>
</div></section>
<section class="sec band blush" aria-labelledby="what-h"><div class="wrap">
  <p class="eyebrow rv">What we deliver</p>
  <h2 class="h2 rv" id="what-h" style="--i:1">Everything we make <em>travels.</em></h2>
  <div class="cards c3 rv" style="--i:2">
    {make_card("Fresh bouquets", "For birthdays and events. Fresh flowers last about a week with fresh water every day or two.")}
    {make_card("Preserved flowers", "Real roses in acrylic cases and gift boxes. No water, and they keep for many months.", "/preserved-flowers-singapore/", "See preserved flowers")}
    {make_card("Soap flowers", "Velvety soap roses with a light scent that keep their shape for months when kept dry.", "/soap-crochet-ceramic-flowers-singapore/", "See soap, crochet &amp; ceramic")}
    {make_card("Crochet flowers", "Single stems, baskets and bouquets, made by hand. Every piece is one of a kind.")}
    {make_card("Ceramic bouquets", "Hand-glazed blossoms in soft pastels, wrapped in silk, in small, medium and large.")}
    {make_card("Corporate gifts", "Client and team gifts, reception flowers and event displays.", "/corporate-flowers-singapore/", "See corporate flowers")}
  </div>
  <p class="fine">Every piece is made to order, so the price depends on the design. Browse the <a class="txt-link" href="/#collections">collections</a> and we'll quote yours on WhatsApp.</p>
</div></section>
<section class="sec band" aria-labelledby="how-h"><div class="wrap">
  <p class="eyebrow rv">How to order</p>
  <h2 class="h2 rv" id="how-h" style="--i:1">Order in <em>four steps.</em></h2>
  {steps([("Pick the flowers", "Choose a design from our collections, or send us a photo, a colour or just a vibe."),
          ("Send the details", "On WhatsApp: the delivery address, the date and time you'd like, and your card message."),
          ("Confirm", "We send the final design, the price and the delivery fee. Pay to lock in your date."),
          ("Delivery or pickup", "We deliver on the date and at the time you asked for. Pickup from our studio can also be arranged.")])}
  <p class="fine">Want roses? The rose builder on our <a class="txt-link" href="/#build">homepage</a> writes the WhatsApp message for you.</p>
</div></section>''',
    faq_h="Delivery, <em>answered.</em>",
    faq=[
        ("How much is flower delivery?", f"S${FEE_ISLAND} to most addresses in Singapore. Town and the CBD, Sentosa, Tuas and similar areas are S${FEE_EXTRA} more, so S${FEE_FAR}. Your date and time request is included."),
        ("Do you deliver to Sentosa and the CBD?", f"Yes. Delivery to town and the CBD, Sentosa, Tuas and similar areas is S${FEE_FAR} (S${FEE_ISLAND} plus S${FEE_EXTRA}). If you're not sure which fee applies, send us the address on WhatsApp."),
        ("Can I choose the delivery date and time?", "Yes. Every delivery includes a specific date and time request, at no extra cost. Tell us both when you order on WhatsApp."),
        ("Do preserved flowers need water?", "No. Preserved flowers need no water and no care. Indoors they last many months, often a year or more."),
        ("Can I add a card message?", "Yes. Send us your card message with your order. Every piece arrives gift-ready with a card."),
        ("Do you deliver corporate and bulk orders?", "Yes. Send your company, what you need and the date on WhatsApp. We quote within 1 working day with options at 2–3 price points, and delivery and set-up are arranged with you. See <a class=\"txt-link\" href=\"/corporate-flowers-singapore/\">corporate flowers</a>."),
    ],
    related=[R_PRES, R_HAND, R_CORP],
    extra_ld=[{"@type": "Service", "@id": DEL_URL + "#service", "name": "Flower delivery in Singapore",
               "serviceType": "Flower delivery", "provider": {"@id": SITE + "/#florist"},
               "areaServed": {"@type": "Country", "name": "Singapore"},
               "description": f"Islandwide flower delivery for S${FEE_ISLAND}; S${FEE_FAR} to {FAR_AREAS}. Every delivery includes a specific date and time request.",
               "offers": [
                   {"@type": "Offer", "name": "Islandwide delivery", "price": FEE_ISLAND + ".00", "priceCurrency": "SGD"},
                   {"@type": "Offer", "name": "Delivery to " + FAR_AREAS, "price": FEE_FAR + ".00", "priceCurrency": "SGD"}]}],
))

# ---------------------------------------------------------------- weekly guide articles (FC SEO helper, from 28 Dec 2026)
# Brief: BornJuicy-HQ/sites/SEO-HELPER-BRIEF.md job 4. Each answers one real search question, 500-800 words,
# links to the matching keyword page, goes live only on Nicol's typed yes. Plan: BornJuicy-HQ/sites/FC-GUIDES-PLAN.md.
# Cultural notes are common Singapore custom, written plainly; no prices other than the delivery fee.
GUIDES = ("Flower guides", "/guides/")
CNY_SLUG = "guides/chinese-new-year-flowers-singapore"
CNY_URL = f"{SITE}/{CNY_SLUG}/"
CNY_DATE = "2026-12-22"  # went live 22 Dec 2026
CNY_WA = "Hi Floral Charm! I'd like Chinese New Year flowers. Date:  Colours:  Delivery area: "
CNY_TITLE = "CNY Flowers Singapore 2027: What to Give | Floral Charm"
CNY_DESC = "Chinese New Year 2027 is on 6 Feb. Which CNY flowers mean luck and wealth, what to avoid, and gifts that still look fresh on the 15th day."
R_CNY = ("/" + CNY_SLUG + "/", "Chinese New Year flowers", "What to give for CNY 2027, and what to avoid.")

P.append(dict(
    slug=CNY_SLUG, crumb="Chinese New Year flowers", parents=[GUIDES], date=CNY_DATE,
    title=CNY_TITLE,
    og_title="Chinese New Year flowers in Singapore: what to give in 2027 · Floral Charm",
    desc=CNY_DESC,
    eyebrow="Flower guide · Chinese New Year 2027",
    h1="Chinese New Year flowers in Singapore,", h1_em="what to give in 2027.",
    lede="Chinese New Year 2027 falls on Saturday, 6 February. Here is what each CNY flower means, what to avoid, and how to choose a gift that still looks good on the fifteenth day.",
    wa=CNY_WA,
    cta="Ask about CNY flowers", ghost=("#meanings", "Read the guide"),
    chips=["CNY · 6 Feb 2027", "Made to order", "Corporate quote in 1 working day"],
    f1=OWN["sig1"], f2=ref_img("preserved-06", "four red preserved rose heads in a small white gift box", 1180),
    body=f'''<section class="sec band" aria-labelledby="when-h"><div class="wrap split">
  <div><p class="eyebrow rv">01 · The dates</p><h2 class="h2 rv" id="when-h" style="--i:1">When is <em>CNY 2027?</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p>The Year of the Goat begins on <strong>Saturday, 6 February 2027</strong>. Celebrations last fifteen days and end on Chap Goh Mei, <strong>Saturday, 20 February</strong>.</p>
    <p>Most people in Singapore send flowers in the week before the first day, so the gift is on the table when relatives come to visit. Companies usually order client and team gifts earlier, in January, so they arrive before the office closes for the holidays.</p>
  </div>
</div></section>
<section class="sec dark" id="meanings" aria-labelledby="mean-h"><div class="wrap">
  <p class="eyebrow rv">02 · What the flowers mean</p>
  <h2 class="h2 rv" id="mean-h" style="--i:1">Flowers that carry <em>good wishes.</em></h2>
  <p class="lede rv" style="--i:2">Each traditional CNY flower stands for something. These are the ones you will see in Singapore homes and offices.</p>
  <ul class="blist rv" style="--i:3">
    <li><b>Pussy willow</b><span>Soft silver buds that look like little coins. A wish for growth and prosperity, and a favourite in living rooms.</span></li>
    <li><b>Orchids</b><span>Wealth, good fortune and refinement. Moth orchids are a classic choice for offices and reception desks.</span></li>
    <li><b>Peach blossom</b><span>Romance and a long life. Often chosen by couples and for anyone hoping to meet someone.</span></li>
    <li><b>Plum blossom</b><span>Strength and hope, because it blooms at the end of winter before almost anything else.</span></li>
    <li><b>Chrysanthemums, in yellow or gold</b><span>Long life and gold. Choose warm colours; white chrysanthemums are linked to funerals.</span></li>
    <li><b>Red and gold roses</b><span>Red is the colour of luck and joy at New Year, and gold stands for wealth. A red bouquet is always welcome.</span></li>
  </ul>
</div></section>
<section class="sec band" aria-labelledby="avoid-h"><div class="wrap split">
  <div><p class="eyebrow rv">03 · What to avoid</p><h2 class="h2 rv" id="avoid-h" style="--i:1">Small things <em>people notice.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p><strong>All-white or black wrapping.</strong> White and black are mourning colours. Wrap in red, pink, gold or cream instead.</p>
    <p><strong>Four of anything.</strong> The word for four sounds like the word for death in Mandarin and Cantonese. Eight sounds like prosperity, so 8 stems or 8 roses is a happy number.</p>
    <p><strong>Flowers that fade halfway.</strong> Fresh flowers last about a week, so a bouquet sent before the first day can look tired long before Chap Goh Mei. If you are sending early, or to an office that closes for the holidays, choose something that keeps.</p>
  </div>
</div></section>
<section class="sec band blush" aria-labelledby="keep-h"><div class="wrap split">
  <div><p class="eyebrow rv">04 · Gifts that last all fifteen days</p><h2 class="h2 rv" id="keep-h" style="--i:1">Still perfect <em>on day fifteen.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p>This is why preserved and soap flowers have become popular CNY gifts. <strong>Preserved roses</strong> are real roses that need no water and keep their colour for many months indoors, often a year or more. <strong>Soap roses</strong> keep their shape and colour for many months when kept dry. Both look the same on day fifteen as on day one, and long after.</p>
    <p>In our Geylang Bahru studio we make <a href="/preserved-flowers-singapore/">preserved roses in acrylic cases and gift boxes</a>, soap-flower bouquets and hand-glazed ceramic blossoms, each made to order in your colours. For New Year, ask for red, gold, blush or a mix, and tell us if you would like 8 roses.</p>
    <p>Every piece arrives gift-ready with a card. Send your date and colours on WhatsApp and we will send you the design and price before you pay.</p>
  </div>
</div>
<div class="wrap">{strip([("Red roses, from our studio", OWN["sig1"]),
          ("Preserved", ref_img("preserved-06", "four red preserved rose heads in a small white gift box", 1180)),
          ("Soap", ref_img("soap-03", "blush and white soap roses with baby's breath in a white quilted pot", 1028)),
          ("Ceramic", ref_img("ceramic-02", "blush-pink porcelain roses with gold-leaf flecks and sage-green leaves on a white openwork ceramic piece", 875))])}</div>
</section>
<section class="sec band" aria-labelledby="corp-h"><div class="wrap split">
  <div><p class="eyebrow rv">05 · For clients and teams</p><h2 class="h2 rv" id="corp-h" style="--i:1">CNY gifts <em>for the office.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p>A keepsake that sits on a client's desk for months does more than a hamper that is gone in a day. For corporate CNY orders, send us your company, how many gifts, your colours and the delivery date. We reply within 1 working day with options at 2 to 3 price points, and repeat accounts get one monthly invoice.</p>
    <p>See <a href="/corporate-flowers-singapore/">corporate flowers</a> for reception flowers and event displays too. Drinks for the same event? Our sister brand <a href="https://bornjuicy.sg/corporate-gifts-singapore/">Born Juicy</a> makes corporate drinks and gifts.</p>
  </div>
</div></section>
<section class="sec band blush" aria-labelledby="how-h"><div class="wrap">
  <p class="eyebrow rv">06 · How to order</p>
  <h2 class="h2 rv" id="how-h" style="--i:1">Book your date <em>early.</em></h2>
  {steps([("Pick the flowers", "A design from our collections, or a photo, a colour or a number of roses."),
          ("Send the details", "On WhatsApp: the date, the delivery address and your card message."),
          ("Confirm", "We send the final design and price. Pay to lock in your date."),
          ("Delivery", f"S${FEE_ISLAND} islandwide, on the date and at the time you ask for.")])}
  <p class="fine">Delivery fees for every area are on our <a class="txt-link" href="/flower-delivery-singapore/">flower delivery</a> page.</p>
</div></section>''',
    faq_h="CNY flowers, <em>answered.</em>",
    faq=[
        ("When is Chinese New Year 2027?", "Saturday, 6 February 2027, the start of the Year of the Goat. The fifteen days of celebration end on Chap Goh Mei, Saturday, 20 February 2027."),
        ("Which flowers are lucky for Chinese New Year?", "Pussy willow for growth and prosperity, orchids for wealth and good fortune, peach blossom for romance and long life, plum blossom for strength and hope, and yellow or gold chrysanthemums for long life. Red and gold roses stand for luck and wealth."),
        ("Which colours should I avoid for CNY flowers?", "All-white or black flowers and wrapping, because they are mourning colours. Red, pink, gold and cream are good choices."),
        ("How many roses should I give for Chinese New Year?", "Avoid four, which sounds like the word for death. Eight sounds like prosperity, so 8 roses or 8 stems is a happy number."),
        ("Do preserved flowers last through Chinese New Year?", "Yes. Preserved roses need no water and keep for many months indoors, often a year or more, so they look the same on the fifteenth day as on the first."),
        ("Can you do corporate CNY gifts?", "Yes. Send your company, how many gifts, your colours and the date on WhatsApp. We reply within 1 working day with options at 2 to 3 price points."),
    ],
    related=[R_CORP, R_PRES, R_DEL],
    extra_ld=[{"@type": "Article", "@id": CNY_URL + "#article", "headline": "Chinese New Year flowers in Singapore: what to give in 2027",
               "description": CNY_DESC, "inLanguage": "en-SG", "mainEntityOfPage": {"@id": CNY_URL + "#webpage"},
               "image": [SITE + "/media/sig1-880.webp"], "datePublished": CNY_DATE, "dateModified": CNY_DATE,
               "author": {"@type": "Organization", "name": "Floral Charm", "url": SITE + "/"},
               "publisher": {"@id": SITE + "/#florist"}}],
))

# Guide 2 (week of 4 Jan 2027): "soap flower vs preserved flowers", which Google shows under
# "People also search for" on our own name (21 Dec 2026).
SVP_SLUG = "guides/soap-flowers-vs-preserved-flowers"
SVP_URL = f"{SITE}/{SVP_SLUG}/"
SVP_DATE = "2026-12-22"  # live 22 Dec 2026 (Nicol's yes via Juno)
SVP_TITLE = "Soap Flowers vs Preserved Flowers: Which to Choose | Floral Charm"
SVP_DESC = "Soap flowers or preserved roses? How each is made, how long they last in Singapore's humidity, how they look and feel, and which suits your gift."
R_SVP = ("/" + SVP_SLUG + "/", "Soap vs preserved flowers", "How they differ, how long they last, which to choose.")

P.append(dict(
    slug=SVP_SLUG, crumb="Soap vs preserved flowers", parents=[GUIDES], date=SVP_DATE,
    title=SVP_TITLE,
    og_title="Soap flowers vs preserved flowers: which should you choose? · Floral Charm",
    desc=SVP_DESC,
    eyebrow="Flower guide · soap or preserved?",
    h1="Soap flowers vs preserved flowers,", h1_em="which to choose.",
    lede="Both keep for months and need no water, so which one should you give? Here is how they are made, how they look and feel, how to care for them in Singapore, and which suits each occasion.",
    wa="Hi Floral Charm! I'm choosing between soap and preserved flowers. Occasion:  Colours:  Date: ",
    cta="Ask which suits your gift", ghost=("#compare", "Read the guide"),
    chips=["Made in Singapore", "Made to order", "Preserved &amp; soap"],
    f1=OWN["sig2"], f2=ref_img("soap-03", "blush and white soap roses with baby's breath in a white quilted pot", 1028),
    body=f'''<section class="sec band" aria-labelledby="short-h"><div class="wrap split">
  <div><p class="eyebrow rv">01 · The short answer</p><h2 class="h2 rv" id="short-h" style="--i:1">Real rose, <em>or made to look like one.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p><strong>Preserved roses are real roses.</strong> They are grown, cut at their best and treated so they keep their colour and soft petals without water, for many months and often a year or more indoors.</p>
    <p><strong>Soap flowers are handmade.</strong> Each petal is shaped from thin sheets of scented soap material and built into a rose by hand. They keep their shape and colour for many months when kept dry, and they come in colours no garden grows.</p>
    <p>Pick preserved for a keepsake that is a real rose. Pick soap for a big, bold design with a light scent.</p>
  </div>
</div></section>
<section class="sec band blush" id="compare" aria-labelledby="cmp-h"><div class="wrap">
  <p class="eyebrow rv">02 · Side by side</p>
  <h2 class="h2 rv" id="cmp-h" style="--i:1">How they <em>compare.</em></h2>
  <div class="cards c2 rv" style="--i:2">
    <div class="card"><h3>Preserved</h3><dl><dt>What it is</dt><dd>A real rose, treated to keep</dd><dt>Looks</dt><dd>Exactly like a fresh rose, up close too</dd><dt>Feel</dt><dd>Soft, natural petals</dd><dt>Scent</dt><dd>Very little</dd><dt>Lasts</dt><dd>Many months, often a year or more indoors</dd><dt>Best for</dt><dd>Anniversaries, keepsakes, acrylic cases and domes</dd></dl></div>
    <div class="card"><h3>Soap</h3><dl><dt>What it is</dt><dd>Handmade petals of scented soap material</dd><dt>Looks</dt><dd>Close to a rose, with slightly thicker petals</dd><dt>Feel</dt><dd>Velvety, rich colour</dd><dt>Scent</dt><dd>Light, fades slowly</dd><dt>Lasts</dt><dd>Many months, kept dry</dd><dt>Best for</dt><dd>Statement bouquets, hearts of 52 or 99 roses</dd></dl></div>
  </div>
  <p class="fine">Neither needs water. Soap flowers are decorative, not for washing.</p>
</div>
<div class="wrap">{strip([("Preserved, acrylic case", ref_img("preserved-03", "two blush preserved rose heads in a clear acrylic display case on a pink shelf", 1002)),
          ("Preserved, gift box", ref_img("preserved-06", "four red preserved rose heads in a small white gift box", 1180)),
          ("Soap, quilted pot", ref_img("soap-03", "blush and white soap roses with baby's breath in a white quilted pot", 1028)),
          ("Soap, kraft pot", ref_img("soap-01", "pink and white soap-style roses in a small kraft pot tied with pink ribbon", 875))])}</div>
</section>
<section class="sec band" aria-labelledby="care-h"><div class="wrap split">
  <div><p class="eyebrow rv">03 · Care in Singapore</p><h2 class="h2 rv" id="care-h" style="--i:1">Keep them dry, <em>keep them shaded.</em></h2></div>
  <div class="prose rv" style="--i:2">
    <p>Our weather is the main thing that shortens their life. Damp air softens soap petals and can make preserved petals limp, and strong sun fades both.</p>
    <p><strong>Do:</strong> keep them in a dry or air-conditioned room, out of direct sun, and dust them now and then with a soft brush or a hair dryer on cool.</p>
    <p><strong>Don't:</strong> water them, spray them, or put them in the bathroom, by the kitchen sink or on a sunny windowsill.</p>
    <p>A clear acrylic case or glass dome keeps dust and humidity off, which is why many of our <a href="/preserved-flowers-singapore/">preserved flowers</a> come in one.</p>
  </div>
</div></section>
<section class="sec dark" aria-labelledby="which-h"><div class="wrap">
  <p class="eyebrow rv">04 · Which one for which gift</p>
  <h2 class="h2 rv" id="which-h" style="--i:1">Match it <em>to the moment.</em></h2>
  <ul class="blist rv" style="--i:2">
    <li><b>Anniversary or proposal</b><span>Preserved. A real rose that stays on the shelf for a year or more, best in an acrylic case.</span></li>
    <li><b>A big gesture</b><span>Soap. Our soap rose heart comes in 52 or 99 roses, and soap bouquets carry a light scent.</span></li>
    <li><b>Valentine's Day</b><span>Either. Our ten <a href="/valentines-day-flowers-singapore/">Valentine's 2027 designs</a> are all preserved or soap, so they last long after 14 February.</span></li>
    <li><b>Clients and teams</b><span>Either. Both sit on a desk for months with no care. See <a href="/corporate-flowers-singapore/">corporate flowers</a> for quotes in 1 working day.</span></li>
    <li><b>Still unsure</b><span>Tell us the occasion and colours on WhatsApp and we will suggest one.</span></li>
  </ul>
</div></section>
<section class="sec band blush" aria-labelledby="how-h"><div class="wrap">
  <p class="eyebrow rv">05 · How to order</p>
  <h2 class="h2 rv" id="how-h" style="--i:1">Made to order <em>in our studio.</em></h2>
  <div class="prose rv" style="--i:2"><p>We make both in our Geylang Bahru studio, along with <a href="/soap-crochet-ceramic-flowers-singapore/">crochet and ceramic flowers</a>. Designs we have in stock can go out the same day; custom designs depend on availability, so tell us your date early.</p></div>
  {steps(ORDER_STEPS)}
  <p class="fine">Delivery fees for every area are on our <a class="txt-link" href="/flower-delivery-singapore/">flower delivery</a> page.</p>
</div></section>''',
    faq_h="Soap or preserved, <em>answered.</em>",
    faq=[
        ("Which lasts longer, soap flowers or preserved flowers?", "Both keep for many months. Preserved roses last many months indoors, often a year or more; soap flowers keep their shape and colour for many months when kept dry. Damp air and direct sun shorten the life of both."),
        ("Are preserved flowers real?", "Yes. Preserved roses are real roses, treated so they keep their colour and soft petals without water."),
        ("Do soap flowers smell like soap?", "They carry a light scent that fades slowly over time. Preserved roses have very little scent."),
        ("Can you use soap flowers as soap?", "No. Soap flowers are decorative, not for washing."),
        ("Which is cheaper, soap or preserved flowers?", "It depends on the design and the number of roses. Every piece is made to order, so ask us on WhatsApp for both and compare."),
        ("Can I get soap or preserved flowers delivered today?", "Designs we have in stock can go out the same day. Custom designs depend on availability, so message us on WhatsApp with your date."),
    ],
    related=[R_PRES, R_HAND, R_VAL],
    extra_ld=[{"@type": "Article", "@id": SVP_URL + "#article", "headline": "Soap flowers vs preserved flowers: which should you choose?",
               "description": SVP_DESC, "inLanguage": "en-SG", "mainEntityOfPage": {"@id": SVP_URL + "#webpage"},
               "image": [SITE + "/media/sig2-720.webp"], "datePublished": SVP_DATE, "dateModified": SVP_DATE,
               "author": {"@type": "Organization", "name": "Floral Charm", "url": SITE + "/"},
               "publisher": {"@id": SITE + "/#florist"}}],
))

P.append(dict(
    slug="guides", crumb="Flower guides", date=SVP_DATE,
    title="Flower Guides Singapore | Floral Charm",
    og_title="Flower guides from a Singapore florist · Floral Charm",
    desc="Plain answers from our Singapore flower studio: what to give for Chinese New Year, preserved vs soap flowers, delivery, corporate gifts and more.",
    eyebrow="Flower guides",
    h1="Flower guides from our studio,", h1_em="plain answers.",
    lede="Questions people ask us every week, answered by the people who make the flowers. A new guide every week.",
    wa=GEN_WA,
    cta="Ask us anything", ghost=("#latest", "Read the guides"),
    chips=["Made in Singapore", "Made to order", "Same-day delivery available"],
    f1=OWN["sig1"], f2=OWN["sig2"],
    body=f'''<section class="sec band" id="latest" aria-labelledby="new-h"><div class="wrap">
  <p class="eyebrow rv">Latest guide</p>
  <h2 class="h2 rv" id="new-h" style="--i:1">New <em>this week.</em></h2>
  <div class="cards c2 rv" style="--i:2">
    {make_card("Soap flowers vs preserved flowers", "Real rose or handmade? How each is made, how long it lasts in our humidity, and which suits your gift.", "/" + SVP_SLUG + "/", "Read the comparison")}
    {make_card("Chinese New Year flowers in Singapore", "CNY 2027 is on 6 February. What each flower means, what to avoid, and gifts that still look fresh on the fifteenth day.", "/" + CNY_SLUG + "/", "Read the CNY guide")}
  </div>
</div></section>
<section class="sec band blush" aria-labelledby="buy-h"><div class="wrap">
  <p class="eyebrow rv">Buying guides</p>
  <h2 class="h2 rv" id="buy-h" style="--i:1">Choosing <em>the right flowers.</em></h2>
  <div class="cards c3 rv" style="--i:2">
    {make_card("Preserved flowers", "Real roses in acrylic cases and gift boxes. No water, and they keep for many months.", "/preserved-flowers-singapore/", "Read more")}
    {make_card("Soap, crochet &amp; ceramic", "Handmade flowers that never wilt, and how they differ.", "/soap-crochet-ceramic-flowers-singapore/", "Read more")}
    {make_card("Flower delivery", f"S${FEE_ISLAND} islandwide, on the date and at the time you ask for.", "/flower-delivery-singapore/", "Read more")}
    {make_card("Corporate flowers", "Reception flowers, event displays and client gifts. Quote in 1 working day.", "/corporate-flowers-singapore/", "Read more")}
    {make_card("Valentine's Day 2027", "Ten preserved and soap designs for 14 February, by pre-order.", "/valentines-day-flowers-singapore/", "Read more")}
  </div>
</div></section>''',
    related=[R_SVP, R_CNY, R_DEL],
    extra_ld=[{"@type": "CollectionPage", "@id": SITE + "/guides/#collection", "name": "Flower guides", "url": SITE + "/guides/",
               "hasPart": [{"@id": SVP_URL + "#article"}, {"@id": CNY_URL + "#article"}]}],
))

# The soap/crochet/ceramic page points to the new comparison guide.
next(p for p in P if p["slug"] == "soap-crochet-ceramic-flowers-singapore")["related"] = [R_PRES, R_SVP, R_CORP]

# Corporate page points to the CNY guide (instead of the homepage collections link).
next(p for p in P if p["slug"] == "corporate-flowers-singapore")["related"] = [R_PRES, R_HAND, R_CNY]

for p in P:
    os.makedirs(os.path.join(ROOT, p["slug"]), exist_ok=True)
    with open(os.path.join(ROOT, p["slug"], "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page(p))
    print("wrote", p["slug"])
