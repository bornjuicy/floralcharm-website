# Fact check for the guide pages (/<keyword>-singapore/index.html) against the homepage.
# Fails (exit 1) if a price, the rating, the hours, the closure dates, the address or the phone on a guide page
# differs from the homepage. Source of truth: the homepage JSON-LD (business node, opening hours, menu prices);
# the Carousell rating is not in the homepage JSON-LD, so it is read from the homepage's visible text.
# Run from anywhere:  python tools/seo-pages/check_facts.py   (or pass the site root as the first argument)
import glob, html, json, os, re, sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", ".."))
problems, notes = [], []

# Delivery fees are not on the homepage; they come from Nicol (21 Dec 2026): "for delivery we charge $25 island wide and
# additional $10 for town/sentosa/tuas kind of area. Delivery includes specific date and time request."
# These are the only S$ amounts a guide page may show besides homepage prices; the delivery page must show all three.
DELIVERY_FEES = {"25": "islandwide", "10": "town/CBD, Sentosa, Tuas top-up", "35": "town/CBD, Sentosa, Tuas total"}
DELIVERY_PAGE = "flower-delivery-singapore/index.html"

def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

def ld_nodes(src):
    out = []
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', src, re.S):
        d = json.loads(m.group(1))
        out += d.get("@graph", [d])
    return out

def text_of(src):
    src = re.sub(r"<script\b.*?</script>|<style\b.*?</style>", " ", src, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", src))).replace(" ", " ")

def digits(s):
    return re.sub(r"\D", "", s or "")

home_src = read(os.path.join(ROOT, "index.html"))
home_nodes = ld_nodes(home_src)
biz = next((n for n in home_nodes if str(n.get("@id", "")).endswith(("/#shop", "/#florist"))), None)
if not biz:
    sys.exit("FAIL: no #shop or #florist node in the homepage JSON-LD")
site = biz["url"].rstrip("/")
home_text = text_of(home_src)

# ---- facts from the homepage
addr = biz["address"]
street = addr["streetAddress"]                 # e.g. 68 Geylang Bahru #01-3233
unit = re.search(r"#\d{2}-\d{3,4}", street).group(0)
postal = addr["postalCode"]
phone = digits(biz.get("telephone"))
hours = biz.get("openingHoursSpecification", [])

def t12(hhmm):
    h, m = map(int, hhmm.split(":"))
    return f"{(h % 12) or 12}:{m:02d}{'am' if h < 12 else 'pm'}"

allowed_times = set()
closures = []
for h in hours:
    if h.get("dayOfWeek"):
        allowed_times |= {t12(h["opens"]), t12(h["closes"])}
    elif h.get("validFrom"):
        closures.append((h["validFrom"], h["validThrough"]))

prices = {}  # menu item name -> price
menu = biz.get("hasMenu") or {}
for sec in menu.get("hasMenuSection", []):
    for it in sec.get("hasMenuItem", []):
        prices[it["name"]] = it["offers"]["price"]

rating = re.search(r"(\d\.\d\d) out of 5", home_text)
rating = rating.group(1) if rating else None
review_n = re.search(r"(\d+) Carousell reviews", home_text)
review_n = review_n.group(1) if review_n else None

pages = sorted(glob.glob(os.path.join(ROOT, "*-singapore", "index.html"))
               + glob.glob(os.path.join(ROOT, "guides", "index.html"))
               + glob.glob(os.path.join(ROOT, "guides", "*", "index.html")))  # weekly guide articles (from 28 Dec 2026)
if not pages:
    sys.exit("FAIL: no guide pages found under " + ROOT)

print(f"Fact check: {site}  ({len(pages)} guide pages)")
print(f"  homepage: address '{street}, {postal}', phone +{phone}, hours {sorted(allowed_times) or 'none'}, "
      f"closures {closures or 'none'}, {len(prices)} menu prices, rating {rating or '-'} / {review_n or '-'} reviews")

for p in pages:
    rel = os.path.relpath(p, ROOT).replace("\\", "/")
    src = read(p)
    txt = text_of(src)
    nodes = ld_nodes(src)
    bad_before = len(problems)

    # 1. the business node on the page = the homepage's (address, phone, geo, hours)
    pb = next((n for n in nodes if n.get("@id") == biz["@id"]), None)
    if not pb:
        problems.append(f"{rel}: JSON-LD has no {biz['@id']} node")
    else:
        for k in ["address", "telephone", "geo", "openingHoursSpecification"]:
            if k in biz or k in pb:
                if pb.get(k) != biz.get(k):
                    problems.append(f"{rel}: JSON-LD {k} differs from the homepage")

    # 2. address: every unit number / postcode on the page is the homepage's, and the street address is shown
    for u in set(re.findall(r"#\d{2}-\d{3,4}", txt)):
        if u != unit:
            problems.append(f"{rel}: unit {u} is not the homepage's {unit}")
    for pc in set(re.findall(r"Singapore (\d{6})\b", txt)):
        if pc != postal:
            problems.append(f"{rel}: postcode {pc} is not the homepage's {postal}")
    if street not in txt:
        problems.append(f"{rel}: street address '{street}' not shown")

    # 3. phone: every Singapore number on the page (text, tel: and wa.me links) is the homepage's
    found = set(digits(x) for x in re.findall(r"\+65[ ]?\d{4}[ ]?\d{4}", txt))
    found |= set(re.findall(r"(?:wa\.me/|tel:\+)(65\d{8})", src))
    for f in found:
        f = f if f.startswith("65") else "65" + f
        if f != phone:
            problems.append(f"{rel}: phone {f} is not the homepage's {phone}")

    # 4. hours: every clock time on the page is one of the homepage's opening/closing times
    for t in set(re.findall(r"\b\d{1,2}:\d{2}\s?[ap]m\b", txt, re.I)):
        if t.replace(" ", "").lower() not in allowed_times:
            problems.append(f"{rel}: time {t} is not in the homepage's opening hours {sorted(allowed_times)}")
    if allowed_times and "every day" in home_text and "every day" not in txt and "daily" not in txt:
        notes.append(f"{rel}: no 'every day' wording next to the hours")
    # closure: shown with the homepage's dates while the homepage has a closure
    for a, b in closures:
        d1, d2 = int(a[-2:]), int(b[-2:])
        want = f"{d1}–{d2} Dec"
        if want not in txt and f"{d1} to {d2} Dec" not in txt:
            problems.append(f"{rel}: closure '{want}' (homepage JSON-LD) not shown")
        for m in re.finditer(r"[Cc]losed (?:from )?(\d{1,2})(?:–| to )(\d{1,2}) Dec", txt):
            if (int(m.group(1)), int(m.group(2))) != (d1, d2):
                problems.append(f"{rel}: closure '{m.group(0)}' differs from the homepage ({want})")

    # 5. prices: every S$ amount is a homepage price; every priced menu item matches its homepage price
    page_prices = [v for v in re.findall(r"S\$\s?(\d+(?:\.\d\d)?)", txt) if v not in DELIVERY_FEES]
    if rel == DELIVERY_PAGE:
        for v in DELIVERY_FEES:
            if f"S${v}" not in txt:
                problems.append(f"{rel}: delivery fee S${v} ({DELIVERY_FEES[v]}) not shown")
        for n in nodes:
            for o in n.get("offers", []) if n.get("@type") == "Service" else []:
                if o.get("price", "").split(".")[0] not in ("25", "35"):
                    problems.append(f"{rel}: Service offer price {o.get('price')} is not a delivery fee (25 or 35)")
    for bad in re.findall(r"free deliver\w*|\b2[- ]hour deliver\w*|two[- ]hour deliver\w*", txt, re.I):
        problems.append(f"{rel}: '{bad}' is not an owner-stated delivery fact")
    if not prices and page_prices:
        problems.append(f"{rel}: shows prices {sorted(set(page_prices))} but the homepage JSON-LD has no menu prices")
    for v in set(page_prices):
        if prices and v not in prices.values():
            problems.append(f"{rel}: price S${v} is not a homepage price")
    for n in nodes:
        for sec in [n] + n.get("hasMenuSection", []):
            for it in sec.get("hasMenuItem", []) if isinstance(sec, dict) else []:
                hp = prices.get(it["name"])
                pp = it.get("offers", {}).get("price")
                if hp is None:
                    problems.append(f"{rel}: menu item '{it['name']}' is not on the homepage menu")
                elif pp != hp:
                    problems.append(f"{rel}: '{it['name']}' S${pp} differs from the homepage S${hp}")
    for m in re.finditer(r'<h3>([^<]+)</h3>.*?<p class="pr">S\$([\d.]+)</p>', src, re.S):
        name, pv = html.unescape(m.group(1)).strip(), m.group(2)
        if name in prices and prices[name] != pv:
            problems.append(f"{rel}: card '{name}' S${pv} differs from the homepage S${prices[name]}")

    # 6. rating: same score and review count as the homepage
    for r in set(re.findall(r"\b(\d\.\d\d)\b(?= ?(?:★|out of 5))", txt)):
        if r != rating:
            problems.append(f"{rel}: rating {r} differs from the homepage {rating}")
    for c in set(re.findall(r"(\d+) Carousell reviews", txt)):
        if c != review_n:
            problems.append(f"{rel}: {c} reviews differs from the homepage {review_n}")

    print(f"  {'OK  ' if len(problems) == bad_before else 'FAIL'} {rel}")

for n in notes:
    print("  note:", n)
if problems:
    print(f"\n{len(problems)} problem(s):")
    for x in problems:
        print("  -", x)
    sys.exit(1)
print("\n0 problems: prices, rating, hours, closure, address and phone match the homepage.")
