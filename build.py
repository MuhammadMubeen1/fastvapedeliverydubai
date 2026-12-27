#!/usr/bin/env python3
"""Static site generator for fastvapedeliverydubai.com. Reads data.json. Run: python3 build.py"""
import datetime, html, json, os, urllib.parse

DATA = json.load(open("data.json", encoding="utf-8"))
S = DATA["settings"]
D = S["domain"].rstrip("/")
PH_DISP, PH_WA = S["phone_display"], S["phone_wa"]
GA = S["ga_id"]
CATS = DATA["categories"]
BRANDS = S["brands"]
AREAS = DATA["areas"]
FAQ = DATA["faq"]
MULTI = ["Al Fakher", "Elf Bar", "Lost Mary", "Geek Bar", "Pod Salt"]

def esc(v): return html.escape(str(v), quote=True)
def brand(n): return next((m for m in MULTI if n.startswith(m)), n.split()[0] if n.split() else n)
def wa(text): return f"https://wa.me/{PH_WA}?text={urllib.parse.quote(text)}"
def slugify(s): return "".join(c.lower() if c.isalnum() else "-" for c in s).strip("-").replace("--", "-")

def pimg(item, c):
    src = (item.get("img") or "").strip()
    if src and os.path.exists(src):
        return src, True
    if src and src.startswith("images/"):
        return src, True
    return c.get("card_img") or f"images/{c['img']}.webp", False

def details(item, c):
    custom = (item.get("details") or "").strip()
    if custom:
        return custom
    name = item["name"]
    alias = " (also searched as Ignight)" if name.startswith("Ignite") else ""
    return (f"{name}{alias} is an authentic {c['short'].lower()} available for fast delivery in Dubai. Each device arrives in its official retail box, "
            f"so you can be sure of genuine quality, consistent flavour and reliable performance. This range is {c['nic']}, with all popular flavors in stock. "
            f"Order on WhatsApp for 29-minute express delivery across Dubai, with free delivery on box and bulk orders. Pay by cash, card or bank transfer. Adults 18+ only.")

def price_range():
    prices = [int(i["price"]) for c in CATS for i in c["items"] if str(i.get("price", "")).isdigit()]
    return f"AED {min(prices)} - AED {max(prices)}" if prices else "AED 29 - AED 94"

def head(title, desc, path, schema):
    t, d = esc(title), esc(desc)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title><meta name="description" content="{d}"><link rel="canonical" href="{D}{path}">
<meta name="robots" content="index,follow"><meta name="theme-color" content="#0B0B0F">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:type" content="website"><meta property="og:url" content="{D}{path}"><meta property="og:image" content="{D}/images/hero-poster.webp">
<link rel="icon" href="images/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css">
<script async src="https://www.googletagmanager.com/gtag/js?id={esc(GA)}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{esc(GA)}');</script>
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head><body>"""

def local_biz():
    return {"@type": "LocalBusiness", "@id": D + "/#biz", "name": "Fast Vape Delivery Dubai", "url": D, "telephone": "+" + PH_WA,
            "image": D + "/images/hero-poster.webp", "priceRange": price_range(),
            "address": {"@type": "PostalAddress", "addressLocality": "Dubai", "addressCountry": "AE"},
            "areaServed": [{"@type": "City", "name": a} for a in AREAS], "openingHours": "Mo-Su 00:00-23:59",
            "paymentAccepted": "Cash, Credit Card, Bank Transfer"}

def faq_schema():
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in FAQ]}

def top():
    nav = "".join(f'<a href="{esc(c["slug"])}">{esc(c["short"])}</a>' for c in CATS)
    return f"""<div class="ann">{esc(S["announcement"])}</div>
<header><a class="logo" href="./"><svg width="26" height="26" viewBox="0 0 24 24" fill="#F59E0B"><path d="M12 2c1 4 6 6 6 12a6 6 0 0 1-12 0c0-3 2-4 3-6 1 2 2 2 2 3 1-3 1-6 1-9z"/></svg>{esc(S["site_name"])}</a>
<nav id="nav">{nav}</nav><div class="hr"><a class="chat" data-track="whatsapp" href="{wa('Hi, I want to order vapes in Dubai')}">💬 Chat Now</a>
<button id="sbtn" aria-label="Search">🔍</button></div></header>
<div id="sbox" hidden><input id="q" placeholder="Search products e.g. Elf Bar, Crown Bar…" autocomplete="off"><div id="res"></div></div>"""

def foot():
    ar = "".join(f'<a href="./#delivery-{slugify(a)}">Vape Delivery {esc(a)}</a>' for a in AREAS)
    fq = "".join(f"<details><summary>{esc(f['q'])}</summary><p>{esc(f['a'])}</p></details>" for f in FAQ)
    return f"""<section class="wrap"><h2>Frequently Asked Questions</h2><div class="faq">{fq}</div></section>
<section class="trust"><span>✅ 100% Original Stock</span><span>💳 Cash / Card / Bank Transfer</span><span>🚚 Free Delivery on Box/Bulk Orders</span><span>⚡ 29-Min Delivery</span></section>
<footer><h3>Dubai Delivery Areas</h3><div class="areas">{ar}</div>
<p>⚡ 29-Minute Delivery Everywhere in Dubai | Fast Vape Delivery Dubai | 🔞 Must Be 18+ To Purchase</p><p class="c">© 2026 {esc(S["domain_heading"])}</p></footer>
<div class="mbar"><a data-track="call" href="tel:+{esc(PH_WA)}">📞 Call {esc(PH_DISP)}</a><a data-track="whatsapp" class="g" href="{wa('Hi, I want to place an order')}">💬 WhatsApp Order</a></div>
<div id="age" role="dialog" aria-modal="true"><div><h2>Are you 18+?</h2><p>You must be 18 or older to enter this website.</p><button id="yes">Yes, I'm 18+</button><a href="https://www.google.com">No, exit</a></div></div>
<script src="app.js" defer></script></body></html>"""

def card(c):
    u = esc(c["slug"])
    bd = f'<span class="bd">{esc(c["badge"])}</span>' if c.get("badge") else ""
    names = " · ".join(esc(i["name"]) for i in c["items"])
    extra = '<div class="pods"><span>🎁 Extra Pod Free with Device</span><span>💧 E-Liquid Available</span></div>' if c["img"] == "pod" else ""
    cimg = esc(c.get("card_img") or f"images/{c['img']}.webp")
    return f"""<article class="cat {esc(c['img'])}">{bd}{extra}<a href="{u}"><img loading="lazy" src="{cimg}" alt="{esc(c['short'])} Dubai – authentic retail boxes and devices" width="{1800 if c['img']=='pod' else 1200}" height="{560 if c['img']=='pod' else 480}"></a>
<h3>{esc(c['name'])}</h3><p class="sub">{names}</p><a class="btn" href="{u}">👉 Click to View All Products &amp; Prices</a>
<a class="btn g" data-track="whatsapp" href="{wa('Hi, I want to order from '+c['short']+' category')}">💬 Order on WhatsApp</a></article>"""

def home():
    sch = {"@context": "https://schema.org", "@graph": [local_biz(), faq_schema(), {"@type": "WebSite", "url": D, "name": "Fast Vape Delivery Dubai"}]}
    return head(S["home_title"], S["home_desc"], "/", sch) + top() + f"""<main><section class="hero wrap"><div class="vid"><img src="images/hero-poster.webp" alt="Real product photos – authentic vapes with retail boxes – Al Fakher Crown Bar, Vozol, Elf Bar, Ghost, HQD, Lost Mary, Vaporesso, OXVA Xlim, Voopoo, Uwell Caliburn – Vape Delivery Dubai" width="1600" height="600" fetchpriority="high"><video autoplay muted loop playsinline poster="images/hero-poster.webp" aria-hidden="true"><source src="images/hero.mp4" type="video/mp4"></video></div>
<h2 class="brands-h">🔥 Products We Have In Stock</h2><div class="marquee"><p class="track">{''.join(f'<span>{esc(b)}</span>' for b in BRANDS)}</p></div>
<h1>{esc(S["domain_heading"])}</h1><h2 class="off">{esc(S["hero_subtitle"])}</h2>
<a class="cta" data-track="whatsapp" href="https://wa.me/{esc(PH_WA)}">💬 Order via WhatsApp: {esc(PH_DISP)}</a></section>
<section class="wrap"><h2 class="sel">⚡ SELECT VAPE CATEGORY</h2><p class="hint">(Click to View All Products &amp; Prices)</p>
<div class="grid">{''.join(card(c) for c in CATS)}</div></section>
<section class="wrap areas-s"><h2>Vape Delivery Across Dubai</h2><p>{''.join(f'<span id="delivery-{slugify(a)}">{esc(a)}</span> · ' for a in AREAS)} and more – 29-minute express delivery.</p></section></main>""" + foot()

def catpage(c):
    prods, cards = [], []
    for item in c["items"]:
        nm, p = item["name"], item["price"]
        src, real = pimg(item, c)
        det = details(item, c)
        prods.append({"@type": "Product", "name": f"{nm} Vape Dubai", "brand": {"@type": "Brand", "name": brand(nm)},
                      "image": f"{D}/{src}", "description": det,
                      "offers": {"@type": "Offer", "priceCurrency": "AED", "price": str(p), "availability": "https://schema.org/InStock", "url": f"{D}/{c['slug']}"}})
        cards.append(f"""<article class="prod" data-name="{esc(nm)}"><img loading="lazy" {'class="sq" ' if real else ''}src="{esc(src)}" alt="{esc(nm)} Vape Delivery Dubai – retail box and device" width="800" height="800">
<h3>{esc(nm)}</h3><div class="price">{esc(p)} AED</div><p class="stock">✔ All Popular Flavors in Stock</p>
<a class="btn g" data-track="whatsapp" href="{wa(f'Hi, I want to order {nm} – {p} AED')}">💬 Order on WhatsApp</a>
<details><summary>Product Details ▼</summary><p>{esc(det)}</p></details></article>""")
    sch = {"@context": "https://schema.org", "@graph": [local_biz(), faq_schema()] + prods + [{"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": D + "/"}, {"@type": "ListItem", "position": 2, "name": c["short"], "item": f"{D}/{c['slug']}"}]}]}
    return head(c["title"], c["desc"], "/" + c["slug"], sch) + top() + f"""<main class="wrap"><nav class="bc"><a href="./">Home</a> › {esc(c['short'])}</nav>
<h1>{esc(c['h1'])}</h1><h2 class="off">{esc(c['short'])} prices in AED – free delivery on box &amp; bulk orders</h2>
<div class="pg">{''.join(cards)}</div>
<h2>Why Order {esc(c['short'])} From Us?</h2><h3>Original products</h3><p>Every item is 100% authentic in official retail packaging.</p>
<h3>Express delivery</h3><p>29-minute delivery across Dubai, free on full box and bulk orders.</p></main>""" + foot()

def w(path, s):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(s)

w("index.html", home())
for c in CATS:
    w(f"{c['slug']}.html", catpage(c))
w("images/favicon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" fill="#0B0B0F"/><path fill="#F59E0B" d="M12 2c1 4 6 6 6 12a6 6 0 0 1-12 0c0-3 2-4 3-6 1 2 2 2 2 3 1-3 1-6 1-9z"/></svg>')
today = datetime.date.today().isoformat()
urls = ["/"] + ["/" + c["slug"] for c in CATS]
w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(
    f"<url><loc>{D}{u}</loc><lastmod>{today}</lastmod><priority>{'1.0' if u == '/' else '0.8'}</priority></url>" for u in urls) + "</urlset>")
w("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /admin\nSitemap: {D}/sitemap.xml\n")
ALIAS = {"Ignite V300": " (Ignight)"}
w("search.json", json.dumps([{"n": i["name"] + ALIAS.get(i["name"], ""), "p": i["price"], "u": c["slug"]} for c in CATS for i in c["items"]]))
w(".htaccess", "RewriteEngine On\nRewriteCond %{HTTPS} off\nRewriteRule ^(.*)$ https://%{HTTP_HOST}/$1 [R=301,L]\nRewriteCond %{REQUEST_FILENAME}.html -f\nRewriteRule ^([^.]+)$ $1.html [L]\n<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/webp \"access plus 1 year\"\nExpiresByType text/css \"access plus 1 month\"\nExpiresByType application/javascript \"access plus 1 month\"\n</IfModule>\n")
print("built")
