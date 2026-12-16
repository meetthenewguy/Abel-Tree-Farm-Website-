"""Generate static pages from the reviewed catalog. Run from repository root."""
from pathlib import Path
import csv
from html import escape as e
import json
plants=json.loads(Path('tools/catalog.json').read_text())
business=json.loads(Path('tools/business.json').read_text())
business['image']='https://www.abeltreefarm.com/media/hero-gate.webp'
icons={'list':'M8 5H4v16h16V5h-4 M9 3h6v4H9z M8 12h8 M8 16h6','right':'M4 12h16m-6-6 6 6-6 6','left':'M20 12H4m6-6-6 6 6 6','plus':'M12 4v16M4 12h16','search':'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6','pin':'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0 M15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0','menu':'M3 7h18M3 16h18','phone':'M7 3H4C1 3 4 19 19 21q2 0 2-2v-3l-5-2-2 2q-4-2-6-6l2-2z','close':'M5 5l14 14M19 5 5 19'}
def icon(n):return f'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="{icons[n]}"/></svg>'
def options(sizes):
 return ''.join(f'<option>{s}</option>' for s in sizes.split('|'))+'<option>Other / advise</option>'
def details(p):
 slug,name,latin,cats,sizes,desc,note,spec,photos=p
 gallery=[('row'+str(i),'Farm photo') for i in photos]+[(slug,'Illustration')]
 src,label=gallery[0]
 thumbs=''.join(f'<button type="button" data-photo="{base}media/{img}.webp" aria-label="{caption} {i+1}" aria-pressed="{str(i==0).lower()}"><img loading="lazy" src="{base}media/{img}.webp" alt=""></button>' for i,(img,caption) in enumerate(gallery)) if photos else ''
 example=f'<aside><b>Example from <a href="https://www.plantant.com/nursery-availability/1008116/abel-tree-farm" target="_blank" rel="noopener">PlantANT</a></b><br>{spec}</aside>' if spec else ''
 return f'''<div class="detail"><div><figure><img class="focus" src="{base}media/{src}.webp" alt="{name}"><figcaption>{label} · Reference only</figcaption></figure><div class="thumbs">{thumbs}</div></div>
 <div><small>{cats.replace(' ',' · ')}</small><h2>{name}</h2><i>{latin}</i><p>{desc} {note}</p>{example}
 <form class="add" data-id="{slug}"><label>Requested size<select name="size">{options(sizes)}</select></label><label>Quantity<input name="qty" type="number" value="1" min="1" max="99999" required></label><button class="btn">{icon('plus')} Add to quote</button></form>
 <p class="hint">Sizes are examples. The farm confirms current stock, pricing and timing.</p></div></div>'''
def card(p):
 slug,name,latin,cats,sizes,*_=p
 return f'''<article data-cats="{cats}" data-id="{slug}"><a href="inventory/{slug}.html" data-open="{slug}"><div class="art"><img src="media/{slug}.webp" loading="lazy" width="520" height="400" alt=""></div><div class="cardtext"><h3>{name}</h3><i>{latin}</i><span>{sizes.replace('|',' · ')}</span></div></a><button data-open="{slug}" aria-label="Choose size for {name}">{icon('plus')}</button></article>'''
def shell(content,title,desc,path):
 home=base+'index.html' if base else ''
 return f'''<!doctype html><html lang="en"><head>
 <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)}</title>
 <meta name="robots" content="noindex"><meta name="description" content="{e(desc)}"><meta name="theme-color" content="#163e31">
 <link rel="canonical" href="https://www.abeltreefarm.com/{path}"><meta property="og:title" content="{e(title)}"><meta property="og:image" content="{business['image']}">
 <link rel="icon" href="{base}images/abel-logo-a-mark.svg"><link rel="stylesheet" href="{base}css/farm.css">
 <script type="application/ld+json">{json.dumps(business)}</script></head><body>
 <a class="skip" href="#main">Skip to content</a>
 <header><div class="wrap bar"><a class="logo" href="{home or '#top'}"><img src="{base}images/abel-logo-a-mark.svg" alt="">Abel Tree Farm</a>
 <nav id="links"><a href="{home}#grow">Plant catalog</a><a href="{home}#how">How to buy</a><a href="{home}#farm">Our farm</a><a href="{home}#contact">Contact</a></nav>
 <a class="phone" href="tel:+15617982087">{icon('phone')} (561) 798-2087</a>
 <button class="btn quote" data-quote>{icon('list')}<span>Quote<span class="wide"> list</span></span><b class="count">0</b></button>
 <button class="menu" aria-controls="links" aria-expanded="false" aria-label="Menu">{icon('menu')}</button></div></header>
 <main id="main"><noscript>For current availability and quotes, call <a href="tel:+15617982087">(561) 798-2087</a>. Enable JavaScript to filter or build a list.</noscript>{content}</main>
 <footer id="contact"><div class="wrap"><div><h2>Visit the farm</h2><p>2695 B Rd, Loxahatchee, FL 33470</p><a href="https://www.google.com/maps/dir/?api=1&amp;destination=2695+B+Rd,+Loxahatchee,+FL+33470">Get directions ↗</a></div>
 <div><b>Call before visiting</b><p>Mon–Fri &nbsp; 7:30 am – 4 pm<br>Saturday &nbsp; 7:30 am – noon</p><a href="https://instagram.com/abeltreefarm">Instagram ↗</a> · <a href="https://www.facebook.com/profile.php?id=100066695918594">Facebook ↗</a></div>
 <div><b>Wholesale inquiries</b><p><a href="tel:+15617982087">(561) 798-2087</a> · <a href="sms:+15617982087">Text us</a><br><a href="mailto:abeltreefarm@aol.com">abeltreefarm@aol.com</a></p><a href="{home or '#top'}">Abel Tree Farm LLC</a></div></div></footer>
 <dialog aria-label="Plant details or quote list"><button class="close" aria-label="Close">{icon('close')}</button><div id="panel"></div></dialog>
 <script type="application/json" id="data">{json.dumps(plants)}</script><script defer src="{base}js/farm.js"></script></body></html>'''
base=''
filters=''.join(f'<button aria-pressed="{str(i==0).lower()}">{c}</button>' for i,c in enumerate(['All','Palms','Trees','Hedges','Screening','Coastal','Shade']))
home=f'''<section class="hero" id="top"><img id="scene" fetchpriority="high" src="media/hero-gate.webp" alt="Watercolor of the Abel Tree Farm gate">
 <div class="wrap"><small><span></span>Loxahatchee, Florida</small><h1>Wholesale trees,<br><em>palms &amp; hedges.</em></h1>
 <p>Grown in Palm Beach County for South Florida landscape contractors, designers and estate projects.</p>
 <div class="actions"><a class="btn" href="#grow">Explore plants {icon('right')}</a><button class="btn light" data-import>{icon('list')} Import plant list</button></div></div>
 <div class="slides"><button aria-label="Previous illustration">{icon('left')}</button><span aria-live="polite">01 &nbsp; / &nbsp; 03</span><button aria-label="Next illustration">{icon('right')}</button></div></section>
 <section class="wrap catalog" id="grow"><div class="title"><div><small>Grower’s guide</small><h2>Plant catalog</h2></div><label class="search">{icon('search')}<input type="search" aria-label="Search plants" placeholder="Search common or botanical name"></label></div>
 <div class="filters">{filters}<span role="status" id="total">10 plants</span></div>
 <p class="hint">Sample sizes · Pricing by quote. <a href="tel:+15617982087">Call</a> or <a href="sms:+15617982087">text</a> to confirm counts and lead times. <a class="sheet" href="plant-list.csv" download>Quote template CSV ↓</a></p>
 <div class="grid">{''.join(map(card,plants))}</div><p hidden id="missing">No matches. <button id="reset">Reset filters</button> or <button data-import>request an unlisted plant</button>.</p>
 <div class="end"><span>Already have a planting schedule?</span><button data-import>Import your list {icon('right')}</button></div></section>
 <section id="how"><div class="wrap"><small>Wholesale ordering</small><h2>How to buy</h2><div class="steps">
 <div><small>01</small><h3>Build your list</h3><p>Choose plants and sizes, or paste your own schedule. Include any substitutions you’ll accept.</p><button data-quote>Open quote list →</button></div>
 <div><small>02</small><h3>Confirm the crop</h3><p>Send your list with the job location and target date. Ask us for current counts, pricing and photos of the material.</p><a href="sms:+15617982087">Text the farm ↗</a></div>
 <div><small>03</small><h3>Plan the move</h3><p>Call ahead to walk the rows and select specimens. Confirm pickup or discuss delivery access before scheduling a crew.</p><a href="tel:+15617982087">Call (561) 798-2087 ↗</a></div></div></div></section>
 <section class="wrap story" id="farm"><img loading="lazy" src="media/about-field-grown-rows.webp" alt="Watercolor of field-grown rows"><div><small>Our farm</small><h2>Walk the rows<br><em>in Loxahatchee.</em></h2><p>Choosing a matched row of palms or a specimen for an entry? Bring your plan to the farm. Compare trunk height, branching and spread before you arrange pickup.</p><p>We work with trade buyers across South Florida and consider large residential projects by request.</p><a class="btn" href="#contact">Plan a visit {icon('right')}</a></div></section>
 {''.join(f'<template id="{p[0]}">{details(p)}</template>' for p in plants)}'''
Path('index.html').write_text(shell(home,'Abel Tree Farm | Wholesale Trees, Palms & Hedges in Loxahatchee',business['description'],''))
base='../'
paths=['']
for p in plants:
 path='inventory/'+p[0]+'.html'
 paths.append(path)
 inner='<section class="wrap specimen"><a href="../index.html#grow">← Plant catalog</a>'+details(p).replace('h2>','h1>')+'</section>'
 Path(path).write_text(shell(inner,p[1]+' | Wholesale in Loxahatchee · Abel Tree Farm',p[5]+' Request sizes and pricing from Abel Tree Farm.',path))
Path('sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>https://www.abeltreefarm.com/'+x+'</loc></url>' for x in paths)+'</urlset>')

with open('plant-list.csv','w',newline='',encoding='utf-8-sig') as out:
 writer=csv.writer(out)
 writer.writerow(['Plant','Quantity','Size','Specifications'])
 for plant in plants:
  writer.writerow([plant[1],'',plant[4].split('|')[0],''])
