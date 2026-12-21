#!/usr/bin/env python3
"""Static site generator for fastvapedeliverydubai.com (demo). Run: python3 build.py"""
import json, os, urllib.parse
D = "https://fastvapedeliverydubai.com"
PH_DISP, PH_WA = "052 362 3205", "971523623205"
GA = "G-XXXXXXXXXX"  # TODO replace with real GA4 ID

CATS = [
 dict(slug="disposable-vape-dubai", name="DISPOSABLE VAPE", short="Disposable Vape", img="disposable", badge="",
  title="Disposable Vape Dubai | Elf Bar, Ghost, HQD – From 39 AED",
  desc="Buy authentic disposable vape in Dubai: Elf Bar, Ghost, HQD, Pod Salt, Geek Bar Pulse from 39 AED. 29-minute delivery. Free on box & bulk orders. Call 052 362 3205.",
  h1="Disposable Vape Dubai – Original Brands, 29-Min Delivery", nic="up to 2% nicotine",
  items=[("Elf Bar",39),("Ghost",39),("HQD",44),("Pod Salt",44),("Nasty",39),("Waka",49),("Silvaper",39),("Geek Bar Pulse",49)]),
 dict(slug="strong-vape-dubai", name="STRONG VAPE (5% NICOTINE)", short="Strong Vape", img="strong", badge="🔥 Strong 5%",
  title="Strong Vape Dubai | 5% Nicotine Vozol, Lost Mary – 29 AED+",
  desc="Order strong 5% nicotine vapes in Dubai: Vozol, Waka, Tugboat, Yuoto, Lost Mary, Elf Bar Ice King, iGet & iKnight from 29 AED. Express 29-min delivery. WhatsApp now.",
  h1="Strong Vape Dubai – 5% Nicotine Original Devices", nic="5% nicotine",
  items=[("Vozol",44),("Waka",49),("Tugboat",39),("Yuoto",29),("HQD 1200 Black Ice",29),("Lost Mary",44),("Elf Bar Ice King",49),("iGet",49),("iKnight",54)]),
 dict(slug="shisha-crown-bar-dubai", name="SHISHA VAPE & CROWN BAR", short="Shisha Vape & Crown Bar", img="shisha", badge="⭐ Best Seller",
  title="Al Fakher Crown Bar Dubai | Shisha Vape 40K–80K | 44 AED+",
  desc="Al Fakher Crown Bar Dubai: 60K, 8K, Crystal 40K, Mazaya 50,000 & 80,000 and Kief 35,000 shisha vapes from 44 AED. 100% original, 29-minute delivery. Call 052 362 3205.",
  h1="Al Fakher Crown Bar & Shisha Vape Dubai", nic="shisha-flavour",
  items=[("Al Fakher 60K",54),("Al Fakher 8K",44),("Al Fakher Crystal Crown Bar 40K",49),("Crown Bar 60,000",54),("Mazaya Vape 50,000 & 80,000",54),("Kief 35,000",49)]),
 dict(slug="zero-nicotine-dubai", name="ZERO NICOTINE VAPE (0%)", short="Zero Nicotine Vape", img="zero", badge="🌿 0% Nicotine",
  title="Zero Nicotine Vape Dubai | HQD 0% Nicotine – 59 AED",
  desc="Buy HQD zero nicotine vape in Dubai for 59 AED. 100% nicotine-free, authentic retail box, all popular flavors in stock. Fast 29-minute delivery. WhatsApp 052 362 3205.",
  h1="Zero Nicotine Vape Dubai – 0% Nicotine HQD", nic="0% nicotine",
  items=[("HQD Zero Nicotine",59)]),
 dict(slug="pod-system-dubai", name="POD SYSTEMS & REFILLABLE VAPES", short="Pod Systems & Refillable Vapes", img="pod", badge="",
  title="Pod System Dubai | Vaporesso, Uwell, OXVA, Voopoo – 84 AED+",
  desc="Shop pod systems in Dubai: Vaporesso, Uwell Caliburn, OXVA Xlim and Voopoo from 84 AED. Extra pod free with device, e-liquid available. 29-minute delivery across Dubai.",
  h1="Pod System & Refillable Vape Dubai", nic="refillable",
  items=[("Vaporesso",89),("Uwell Caliburn",84),("OXVA Xlim",94),("Voopoo",89)]),
]
AREAS = ["Dubai Marina","Downtown Dubai","Business Bay","JLT","JVC","Deira","Bur Dubai","Al Barsha","Palm Jumeirah","Mirdif"]
FAQ = [
 ("How fast is vape delivery in Dubai?","We offer 29-minute express delivery across Dubai, including Dubai Marina, Downtown, Business Bay, JLT, JVC, Deira, Bur Dubai, Al Barsha, Palm Jumeirah and Mirdif."),
 ("Are your vapes 100% original?","Yes. Every product is 100% authentic and sold in its official retail box."),
 ("Is delivery free?","Delivery is free on full box and bulk orders. No delivery charge."),
 ("What payment methods do you accept?","Cash, card and bank transfer are all accepted."),
 ("How do I order?","Tap Order on WhatsApp or call 052 362 3205. Your product and price are auto-filled."),
 ("Do I need to be 18+?","Yes. Our products are for adults aged 18 and over only."),
]

def wa(text): return f"https://wa.me/{PH_WA}?text={urllib.parse.quote(text)}"
def slugify(s): return "".join(c.lower() if c.isalnum() else "-" for c in s).strip("-").replace("--","-")

def details(name, c):
    return (f"{name} is an authentic {c['short'].lower()} available for fast delivery in Dubai. Each device arrives in its official retail box, "
            f"so you can be sure of genuine quality, consistent flavour and reliable performance. This range is {c['nic']}, with all popular flavors in stock. "
            f"Order on WhatsApp for 29-minute express delivery across Dubai, with free delivery on box and bulk orders. Pay by cash, card or bank transfer. Adults 18+ only.")

def head(title, desc, path, schema):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{D}{path}">
<meta name="robots" content="index,follow"><meta name="theme-color" content="#0B0B0F">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="{D}{path}"><meta property="og:image" content="{D}/images/hero.webp">
<link rel="icon" href="images/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css">
<script async src="https://www.googletagmanager.com/gtag/js?id={GA}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{GA}');</script>
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head><body>"""

def local_biz():
    return {"@type":"LocalBusiness","@id":D+"/#biz","name":"Fast Vape Delivery Dubai","url":D,"telephone":"+971523623205",
            "image":D+"/images/hero.webp","priceRange":"AED 29 - AED 94","address":{"@type":"PostalAddress","addressLocality":"Dubai","addressCountry":"AE"},
            "areaServed":[{"@type":"City","name":a} for a in AREAS],"openingHours":"Mo-Su 00:00-23:59",
            "paymentAccepted":"Cash, Credit Card, Bank Transfer"}
def faq_schema():
    return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]}

def top(active=""):
    nav = "".join(f'<a href="{c["slug"]}">{c["short"]}</a>' for c in CATS)
    return f"""<div class="ann">✅ 100% Authentic Original Products | 💳 Cash, Card &amp; Bank Transfer | 🚚 Free Delivery on Box &amp; Bulk Orders</div>
<header><a class="logo" href="./"><svg width="26" height="26" viewBox="0 0 24 24" fill="#F59E0B"><path d="M12 2c1 4 6 6 6 12a6 6 0 0 1-12 0c0-3 2-4 3-6 1 2 2 2 2 3 1-3 1-6 1-9z"/></svg>FAST VAPE DELIVERY DUBAI</a>
<nav id="nav">{nav}</nav><div class="hr"><a class="chat" data-track="whatsapp" href="{wa('Hi, I want to order vapes in Dubai')}">💬 Chat Now</a>
<button id="sbtn" aria-label="Search">🔍</button></div></header>
<div id="sbox" hidden><input id="q" placeholder="Search products e.g. Elf Bar, Crown Bar…" autocomplete="off"><div id="res"></div></div>"""

def foot():
    ar = "".join(f'<a href="./#delivery-{slugify(a)}">Vape Delivery {a}</a>' for a in AREAS)
    fq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q,a in FAQ)
    return f"""<section class="wrap"><h2>Frequently Asked Questions</h2><div class="faq">{fq}</div></section>
<section class="trust"><span>✅ 100% Original Stock</span><span>💳 Cash / Card / Bank Transfer</span><span>🚚 Free Delivery on Box/Bulk Orders</span><span>⚡ 29-Min Delivery</span></section>
<footer><h3>Dubai Delivery Areas</h3><div class="areas">{ar}</div>
<p>⚡ 29-Minute Delivery Everywhere in Dubai | Fast Vape Delivery Dubai | 🔞 Must Be 18+ To Purchase</p><p class="c">© 2026 fastvapedeliverydubai.com</p></footer>
<div class="mbar"><a data-track="call" href="tel:+971523623205">📞 Call {PH_DISP}</a><a data-track="whatsapp" class="g" href="{wa('Hi, I want to place an order')}">💬 WhatsApp Order</a></div>
<div id="age" role="dialog" aria-modal="true"><div><h2>Are you 18+?</h2><p>You must be 18 or older to enter this website.</p><button id="yes">Yes, I'm 18+</button><a href="https://www.google.com">No, exit</a></div></div>
<script src="app.js" defer></script></body></html>"""

def card(c, home=True):
    u = c["slug"]; bd = f'<span class="bd">{c["badge"]}</span>' if c["badge"] else ""
    names = " · ".join(n for n,_ in c["items"])
    extra = '<div class="pods"><span>🎁 Extra Pod Free with Device</span><span>💧 E-Liquid Available</span></div>' if c["img"]=="pod" else ""
    return f"""<article class="cat {c['img']}">{bd}{extra}<a href="{u}"><img loading="lazy" src="images/{c['img']}.webp" alt="{c['short']} Dubai – authentic retail boxes and devices" width="656" height="170"></a>
<h3>{c['name']}</h3><p class="sub">{names}</p><a class="btn" href="{u}">👉 Click to View All Products &amp; Prices</a>
<a class="btn g" data-track="whatsapp" href="{wa('Hi, I want to order from '+c['short']+' category')}">💬 Order on WhatsApp</a></article>"""

def home():
    sch = {"@context":"https://schema.org","@graph":[local_biz(),faq_schema(),{"@type":"WebSite","url":D,"name":"Fast Vape Delivery Dubai"}]}
    t="Fast Vape Delivery Dubai | 29-Min Express Delivery & Best Prices"
    d="Order 100% authentic vapes in Dubai with 29-minute express delivery. Al Fakher Crown Bar, Elf Bar, Vozol, Pod Systems & more. Free delivery on box & bulk orders! Call/WhatsApp: 052 362 3205."
    return head(t,d,"/",sch)+top()+f"""<main><section class="hero wrap"><div class="vid"><video autoplay muted loop playsinline preload="none" poster="images/hero.webp"><source src="images/hero.webm" type="video/webm"></video>
<img src="images/hero.webp" alt="Authentic vapes with retail boxes – Al Fakher Crown Bar, Vozol, Elf Bar, Ghost, HQD, Lost Mary, Vaporesso – Vape Delivery Dubai" width="1440" height="304" fetchpriority="high"></div>
<h1>fastvapedeliverydubai.com</h1><h2 class="off">🚚 FREE Delivery on Full Box &amp; Bulk Orders (No Delivery Charge!) | ⚡ 29-Minute Express Delivery Across Dubai | Call / WhatsApp: {PH_DISP}</h2>
<a class="cta" data-track="whatsapp" href="https://wa.me/{PH_WA}">💬 Order via WhatsApp: {PH_DISP}</a></section>
<section class="wrap"><h2 class="sel">⚡ SELECT VAPE CATEGORY</h2><p class="hint">(Click to View All Products &amp; Prices)</p>
<div class="grid">{''.join(card(c) for c in CATS)}</div></section>
<section class="wrap areas-s"><h2>Vape Delivery Across Dubai</h2><p>{''.join(f'<span id="delivery-{slugify(a)}">{a}</span> · ' for a in AREAS)} and more – 29-minute express delivery.</p></section></main>"""+foot()

def catpage(c):
    prods=[]; cards=[]
    for n,p in c["items"]:
        nm = n if c["img"] in("pod","zero") or "Crown" in n or "Mazaya" in n or "Kief" in n or "Al Fakher" in n else n
        prods.append({"@type":"Product","name":f"{nm} Vape Dubai","brand":{"@type":"Brand","name":n.split()[0]},"image":f"{D}/images/{c['img']}.webp",
          "description":details(nm,c),"offers":{"@type":"Offer","priceCurrency":"AED","price":str(p),"availability":"https://schema.org/InStock","url":f"{D}/{c['slug']}"}})
        cards.append(f"""<article class="prod" data-name="{nm}"><img loading="lazy" src="images/{c['img']}.webp" alt="{nm} Vape Delivery Dubai – retail box and device" width="656" height="170">
<h3>{nm}</h3><div class="price">{p} AED</div><p class="stock">✔ All Popular Flavors in Stock</p>
<a class="btn g" data-track="whatsapp" href="{wa(f'Hi, I want to order {nm} – {p} AED')}">💬 Order on WhatsApp</a>
<details><summary>Product Details ▼</summary><p>{details(nm,c)}</p></details></article>""")
    sch={"@context":"https://schema.org","@graph":[local_biz(),faq_schema()]+prods+[{"@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"Home","item":D+"/"},{"@type":"ListItem","position":2,"name":c["short"],"item":f"{D}/{c['slug']}"}]}]}
    return head(c["title"],c["desc"],"/"+c["slug"],sch)+top()+f"""<main class="wrap"><nav class="bc"><a href="./">Home</a> › {c['short']}</nav>
<h1>{c['h1']}</h1><h2 class="off">{c['short']} prices in AED – free delivery on box &amp; bulk orders</h2>
<div class="pg">{''.join(cards)}</div>
<h2>Why Order {c['short']} From Us?</h2><h3>Original products</h3><p>Every item is 100% authentic in official retail packaging.</p>
<h3>Express delivery</h3><p>29-minute delivery across Dubai, free on full box and bulk orders.</p></main>"""+foot()

def w(path, s):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True); open(path,"w",encoding="utf-8").write(s)

w("index.html", home())
for c in CATS: w(f"{c['slug']}.html", catpage(c))
w("images/favicon.svg",'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" fill="#0B0B0F"/><path fill="#F59E0B" d="M12 2c1 4 6 6 6 12a6 6 0 0 1-12 0c0-3 2-4 3-6 1 2 2 2 2 3 1-3 1-6 1-9z"/></svg>')
urls=["/"]+["/"+c["slug"] for c in CATS]
w("sitemap.xml",'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{D}{u}</loc><lastmod>2026-12-21</lastmod><priority>{'1.0' if u=='/' else '0.8'}</priority></url>" for u in urls)+"</urlset>")
w("robots.txt",f"User-agent: *\nAllow: /\nSitemap: {D}/sitemap.xml\n")
w("search.json", json.dumps([{"n":n,"p":p,"u":c["slug"]} for c in CATS for n,p in c["items"]]))
w(".htaccess","RewriteEngine On\nRewriteCond %{HTTPS} off\nRewriteRule ^(.*)$ https://%{HTTP_HOST}/$1 [R=301,L]\nRewriteCond %{REQUEST_FILENAME}.html -f\nRewriteRule ^([^.]+)$ $1.html [L]\n<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/webp \"access plus 1 year\"\nExpiresByType text/css \"access plus 1 month\"\nExpiresByType application/javascript \"access plus 1 month\"\n</IfModule>\n")
print("built")
