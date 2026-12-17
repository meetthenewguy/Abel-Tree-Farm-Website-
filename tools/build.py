"""Generate static pages from the reviewed catalog. Run from repository root."""
from pathlib import Path
import csv
import os
import re
from html import escape as e
import json
plants=json.loads(Path('tools/catalog.json').read_text())
photo_contact='<span class="photo-contact">For current inventory photos, <a href="sms:+15617982087">text</a> or <a href="mailto:abeltreefarm@aol.com">email</a>.</span>'
reference_images=json.loads(Path('tools/reference-images.json').read_text())
def reference_file(slug):
 return reference_images.get(slug,{}).get('file',slug)
# Keep every searchable nursery label, but display equivalent listings once.
def sourcing_options(rows):
 options={}
 for slug,name,latin,cats in rows:
  key=(name.casefold(),latin.split(' · ')[0].split(' (syn.')[0].casefold())
  if key not in options:
   options[key]=[slug,name,latin,cats,[]]
  else:
   current=options[key]
   current[4].append(slug)
   current[3]=' '.join(dict.fromkeys((current[3]+' '+cats).split()))
   if ' · ' in latin and ' · ' not in current[2]:current[2]=latin
 grouped=list(options.values())
 return grouped[:24]+sorted(grouped[24:],key=lambda row:row[1].casefold())

inquiries=sourcing_options(json.loads(Path('tools/inquiries.json').read_text()))
farm_sizes=json.loads(Path('tools/farm-list.json').read_text())
business=json.loads(Path('tools/business.json').read_text())
origin='https://www.abeltreefarm.com/'
release=os.environ.get('ABEL_PRODUCTION')=='1'
seo=json.loads(Path('tools/seo.json').read_text())
token=seo.get('cloudflare_web_analytics_token','')
if token and not re.fullmatch(r'[0-9a-fA-F]{32}',token):
 raise ValueError('Cloudflare Web Analytics token must be 32 hexadecimal characters')
business['image']=origin+'media/hero-gate.webp'
business['@type']='LocalBusiness'
business['@id']=origin+'#farm'
business['sameAs']=['https://instagram.com/abeltreefarm','https://www.facebook.com/profile.php?id=100066695918594']
website={'@type':'WebSite','@id':origin+'#website','url':origin,'name':'Abel Tree Farm','publisher':{'@id':business['@id']}}
def metadata(title,desc,path):
 url=origin+path
 plant=next((p for p in plants if path=='inventory/'+p[0]+'.html'),None)
 plant_image=('media/row'+str(plant[-1][0])+'.webp' if plant and plant[-1] else 'media/'+reference_file(plant[0])+'.webp' if plant and Path('media/'+reference_file(plant[0])+'.webp').exists() else None)
 image=origin+(plant_image or 'images/abel-tree-farm-share-v4.jpg')
 share_meta=''
 if not plant_image:
  address=business['address']
  alt=e(f"Abel Tree Farm logo and watercolor gate at {address['streetAddress']}, {address['addressLocality']}, {address['addressRegion']} {address['postalCode']}")
  share_meta=('<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
              f'<meta property="og:image:type" content="image/jpeg"><meta property="og:image:alt" content="{alt}">'
              f'<meta name="twitter:image:alt" content="{alt}">')
 graph=[{k:v for k,v in business.items() if k!='@context'},website]
 page={'@type':'WebPage','@id':url+'#page','url':url,'name':title,'description':desc,'isPartOf':{'@id':website['@id']},'about':{'@id':business['@id']}}
 if path and path!='404.html':
  crumb={'@type':'BreadcrumbList','@id':url+'#breadcrumbs','itemListElement':[{'@type':'ListItem','position':1,'name':'Abel Tree Farm','item':origin},{'@type':'ListItem','position':2,'name':plant[1] if plant else title.split(' | ')[0],'item':url}]}
  graph.append(crumb)
  page['breadcrumb']={'@id':crumb['@id']}
 if plant:
  # No Offer, inventory count, price or review exists; never fabricate rich-result data.
  entity={'@type':'Thing','@id':url+'#plant','name':plant[1],'alternateName':plant[2].split(' · ')[0],'description':plant[5]+' '+plant[6]}
  if plant_image and plant[0] not in reference_images: entity['image']=image
  graph.append(entity)
  page['mainEntity']={'@id':entity['@id']}
 graph.append(page)
 robots='index,follow,max-image-preview:large' if release and path!='404.html' else 'noindex,follow'
 verification=('<meta name="google-site-verification" content="'+e(seo['google_site_verification'])+'">') if not path and seo.get('google_site_verification') else ''
 return f'<meta name="robots" content="{robots}"><meta name="description" content="{e(desc)}">{verification}<link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:site_name" content="Abel Tree Farm"><meta property="og:locale" content="en_US"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{image}">{share_meta}<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{image}"><script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False).replace("<","\\u003c")}</script>'
def analytics_script():
 if not (release and token): return ''
 return '<script defer src="'+base+'js/analytics.js" data-token="'+e(token)+'"></script>'

icons={'camera':'M3 7h4l2-3h6l2 3h4v13H3z M16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0','list':'M8 5H4v16h16V5h-4 M9 3h6v4H9z M8 12h8 M8 16h6','right':'M4 12h16m-6-6 6 6-6 6','left':'M20 12H4m6-6-6 6 6 6','plus':'M12 4v16M4 12h16','search':'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6','pin':'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0 M15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0','menu':'M3 7h18M3 16h18','phone':'M7 3H4C1 3 4 19 19 21q2 0 2-2v-3l-5-2-2 2q-4-2-6-6l2-2z','close':'M5 5l14 14M19 5 5 19'}
def icon(n):return f'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="{icons[n]}"/></svg>'
def options(sizes,slug):
 rows=list(dict.fromkeys(farm_sizes.get(slug,[])+sizes.split('|')))
 return ''.join(f'<option>{e(s)}</option>' for s in rows)+'<option>Other / advise</option>'
guides=json.loads(Path('tools/guides.json').read_text())
firm='47223228'
captions=[
 "Single-trunk seagrapes spaced in a sunny row","Rounded canopy of a young seagrape","Seagrape in a row beside a grass aisle",
 "Standard buttonwood trees with clear trunks","Dense line of buttonwood shrubs beside a wet nursery aisle","Upright leafy buttonwood shrubs","Potted buttonwoods with exposed trunks beside a grass lane",
 "Arching areca fronds over a container","Green Island ficus lining a shaded path","Low rounded ficus along a grass aisle","Dense round ficus canopy","Ficus clipped above a visible trunk","Green Island ficus beneath taller palms","Upright Green Island ficus in a container",
 "Tall Indian laurels beside a grassy drive","Row of tall full Indian laurels in large containers","A tall Indian laurel with a dense column of foliage","Indian laurels branching close to the ground","Dense potted Japanese yew pines casting shadows across the row"]
def details(p):
 slug,name,latin,cats,sizes,desc,note,spec,photos=p
 ref=reference_images.get(slug)
 illustration=reference_file(slug)
 gallery=[('row'+str(i),'Farm photo') for i in photos]+([(illustration,'Reference image' if ref else 'Illustration')] if Path('media/'+illustration+'.webp').exists() else [])
 src,label=gallery[0] if gallery else (None,None)
 def alt(img): return captions[int(img[3:])-1] if img.startswith('row') else f'Reference image of {ref["taxon"]}' if ref else f'Watercolor of {name}'
 thumbs=''.join(f'<button type="button" data-photo="{base}media/{img}.webp" aria-label="Show {e(alt(img))}" data-description="{e(alt(img))}" data-label="{caption} {i+1}" aria-pressed="{str(i==0).lower()}"><img loading="lazy" src="{base}media/{img}.webp" alt=""></button>' for i,(img,caption) in enumerate(gallery)) if photos and len(gallery)>1 else ''
 caption=(f'Reference image of {e(ref["taxon"])}' if ref and not photos else f'{label} · Reference only')
 visual=(f'<figure><img class="focus" src="{base}media/{src}.webp" alt="{e(alt(src))}"><figcaption>{caption}</figcaption></figure><div class="thumbs">{thumbs}</div>' if gallery else '')
 direct=('<aside class="farm-specs"><b>Farm-provided size and form list</b><ul>'+''.join(f'<li>{e(line)}</li>' for line in farm_sizes.get(slug,[]))+'</ul><small>Farm list supplied December 17, 2026. Confirm current availability; sizes are not a stock guarantee. OA = overall height; GW = gray wood.</small></aside>') if slug in farm_sizes else ''
 example=('<aside><b>Previously listed specifications · <a href="https://www.plantant.com/nursery-availability/1008116/abel-tree-farm" target="_blank" rel="noopener">PlantANT</a></b><ul>'+''.join(f'<li>{e(line)}</li>' for line in spec.split('|'))+'</ul><small>Reference only. Confirm current dimensions, quantities and price with the farm.</small></aside>') if spec else '' 
 return f'''<div class="detail{" no-gallery" if not gallery else ""}">{f"<div>{visual}</div>" if visual else ""}
 <div><small>{cats.replace(' ',' · ')}</small><h2>{name}</h2><i>{latin}</i><p>{desc} {note}</p>{direct}{example}<p class="hint">{photo_contact}</p>
 <form class="add" data-id="{slug}"><label>Requested size<select name="size">{options(sizes,slug)}</select></label><label>Quantity<input name="qty" type="number" value="1" min="1" max="99999" required></label><button class="btn">{icon('plus')} Add to quote</button></form>
 <p class="hint">Sizes are examples. Ask us to confirm stock and price. FDACS firm no. {firm}.</p></div></div>'''
def card(p):
 slug,name,latin,cats,sizes,*_=p
 row={'seagrape':2,'green-buttonwood':5,'green-island-ficus':10,'ficus-nitida':16}.get(slug,p[-1][0] if p[-1] else None)
 image=f'row{row}' if row else reference_file(slug)
 photo='Farm photo' if row else 'Reference image' if slug in reference_images else 'Illustration'
 art=(f'<div class="art"><img src="media/{image}.webp" loading="lazy" width="520" height="400" alt=""><span class="kind">{photo}</span></div>' if Path('media/'+image+'.webp').exists() else f'<div class="art text-art">{icon("camera")}<strong>Photo on request</strong><span>{"<br>".join(e(line) for line in farm_sizes.get(slug,[])[:2])}</span></div>')
 return f'''<article data-cats="{cats}" data-id="{slug}"><a href="inventory/{slug}.html" data-open="{slug}">{art}<div class="cardtext"><h3>{name}</h3><i>{latin}</i><span>{sizes.replace('|',' · ')}</span></div></a><button data-open="{slug}" aria-label="Choose size for {name}">{icon('plus')}</button></article>'''
def shell(content,title,desc,path):
 home=base+'index.html' if base else ''
 return f'''<!doctype html><html lang="en"><head>
 <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)}</title>
 {metadata(title,desc,path)}<meta name="theme-color" content="#163e31">
 <link rel="icon" href="{base}images/abel-logo-a-mark.svg"><link rel="stylesheet" href="{base}css/farm.css?v=2.12">
 </head><body data-base="{base}">
 <a class="skip" href="#main">Skip to content</a>
 <header><div class="wrap bar"><a class="logo" href="{home or '#top'}"><img src="{base}images/abel-logo-a-mark.svg" alt="">Abel Tree Farm</a>
 <nav id="links"><a href="{home}#grow">What we grow</a><a href="{home}#farm">Our family</a><a href="{home}#how">How to buy</a><a href="{home}#contact">Contact</a></nav>
 <a class="phone" aria-label="Call Abel Tree Farm at (561) 798-2087" href="tel:+15617982087">{icon('phone')}<span>(561) 798-2087</span></a>
 <button class="btn quote" data-quote>{icon('list')}<span>Quote<span class="wide"> list</span></span><b class="count">0</b></button>
 <button class="menu" aria-controls="links" aria-expanded="false" aria-label="Menu">{icon('menu')}</button></div></header>
 <main id="main" tabindex="-1"><noscript>For current availability and quotes, call <a href="tel:+15617982087">(561) 798-2087</a>. Enable JavaScript to filter or build a list.</noscript>{content}</main>
 <footer id="contact"><div class="wrap"><div><h2>Visit the farm</h2><p>2695 B Rd, Loxahatchee, FL 33470</p><a href="https://www.google.com/maps/dir/?api=1&amp;destination=2695+B+Rd,+Loxahatchee,+FL+33470">Get directions</a></div>
 <div><b>Call to confirm hours</b><p>Mon–Fri &nbsp; 7:30 am – 4 pm<br>Saturday &nbsp; 7:30 am – noon</p><a href="https://instagram.com/abeltreefarm">Instagram</a> · <a href="https://www.facebook.com/profile.php?id=100066695918594">Facebook</a></div>
 <div><b>Wholesale inquiries</b><p><a href="tel:+15617982087">(561) 798-2087</a> · <a href="sms:+15617982087">Text us</a><br><a href="mailto:abeltreefarm@aol.com">abeltreefarm@aol.com</a></p><a href="{home or '#top'}">Abel Tree Farm LLC</a></div></div>
 <div class="wrap legal"><a href="https://plantpay.fdacs.gov/Active-Nurseries/">FDACS nursery firm no. {firm}</a><div><a href="{base}privacy.html">Privacy &amp; storage</a><a href="{base}wholesale.html">Before you order</a><a href="{base}accessibility.html">Accessibility</a></div></div></footer>
 <dialog aria-label="Plant details or quote list"><button class="close" aria-label="Close">{icon('close')}</button><div id="panel"></div></dialog>
 <script defer src="{base}js/catalog.js?v=2.13"></script>{'<script defer src="js/sourcing.js?v=2.12"></script>' if not path else ''}<script defer src="{base}js/farm.js?v=2.13"></script>{analytics_script()}</body></html>'''
def inquiry_card(p):
 slug,name,latin,cats,aliases=p
 return f'<li data-inquiry-row="{e(slug)}" data-cats="{e(cats)}" data-search="{e(name+" "+latin+" "+cats)}"><div><b>{e(name)}</b>{f'<i>{e(latin)}</i>' if latin else ''}</div><button type="button" data-inquiry="{e(name)}" aria-label="Request {e(name)}">{icon("plus")} Request</button></li>'
base=''
# The quote builder uses the same names and sizes on every plant page.
Path('js/catalog.js').write_text('window.abelCatalog='+json.dumps(plants,ensure_ascii=False,separators=(',',':'))+';\nwindow.abelFarmSizes='+json.dumps(farm_sizes,ensure_ascii=False,separators=(',',':'))+';\n')
Path('js/sourcing.js').write_text('window.abelSourcing='+json.dumps(inquiries,ensure_ascii=False,separators=(',',':'))+';\n')
filters=''.join(f'<button aria-pressed="{str(i==0).lower()}">{c}</button>' for i,c in enumerate(['All','Palms','Trees','Hedges']))
home=f'''<section class="hero" id="top"><img id="scene" fetchpriority="high" src="media/hero-gate.webp" alt="Watercolor of the Abel Tree Farm gate">
 <div class="wrap"><small>Loxahatchee, Florida</small><h1>Wholesale trees,<br><em>palms &amp; hedges.</em></h1>
 <p>We’re a family of growers on 56 acres in Palm Beach County, serving landscape professionals across South Florida.</p>
 <div class="actions"><a class="btn" href="#grow">Browse plants {icon('right')}</a><button class="listlink" data-import>Import a plant list</button></div></div>
 </section>
 <section class="wrap catalog" id="grow"><div class="title"><h2>What we grow</h2><label class="search">{icon('search')}<input type="search" aria-label="Search plants" placeholder="Common or botanical name"></label></div>
 <div class="filters">{filters}<select aria-label="Filter by landscape use" id="use"><option value="">All uses</option><option>Screening</option><option>Coastal</option><option>Shade</option></select><span role="status" id="total">{len(plants)} plants</span><button class="mode" id="mode" aria-label="List view">{icon('list')} <span>List view</span></button></div>
 <p class="hint">Browse farm-listed sizes and previous examples. <span class="ask">Check stock and pricing · <a href="tel:+15617982087">call (561) 798-2087</a>.</span><span class="firm">FDACS firm no. {firm}</span></p>
 <p class="hint">{photo_contact}</p>
 <div class="grid">{''.join(map(card,plants))}</div>
 <section class="inquiry-plants" id="inquiry-plants" aria-labelledby="inquiry-title"><div><h3 id="inquiry-title">More plants to ask about</h3><p>Need something we don’t grow? We can source and deliver additional plants for your project. Browse a focused selection of foliage and a wide range of palms, trees and landscape plants. Botanical names marked for confirmation, sizes, availability and lead times are confirmed with your quote.</p></div>
 <div class="inquiry-controls" hidden><label class="search">{icon('search')}<input type="search" id="inquiry-search" aria-label="Search additional plants" placeholder="Search sourced plants"></label><select id="inquiry-type" aria-label="Additional plant category"><option value="">All categories</option><option>Palms</option><option>Trees</option><option>Hedges</option><option>Foliage</option><option>Flowers</option><option>Groundcovers</option><option>Other</option></select><span id="inquiry-count" role="status"></span></div>
 <ul id="inquiry-results">{''.join(map(inquiry_card,inquiries[:24]))}</ul><p id="inquiry-empty" hidden>No matching sourced plants. Try another search or request an unlisted plant.</p><button id="inquiry-more" type="button" hidden>Show more plants {icon('right')}</button></section>
 <p hidden id="missing">No matches. <button id="reset">Reset filters</button> or <button data-import>request an unlisted plant</button>.</p>
 <div class="end"><span>Have a plant list ready?</span><div class="actions"><button data-import>Import your list {icon('right')}</button><a href="plant-list.csv" download>Download CSV template</a></div></div></section>
 <section id="farm"><div class="wrap story"><div class="field"><img id="row" loading="lazy" src="media/row16.webp" alt="A row of Indian Laurel at Abel Tree Farm">
 <div class="slides"><button aria-label="Previous farm photo">{icon('left')}</button><span aria-live="polite">Indian Laurel · 1 / 6</span><button aria-label="Next farm photo">{icon('right')}</button></div></div>
 <div><small>Our family</small><h2>Four generations<br><em>of growers.</em></h2><p>We’re the Abels. When you visit our farm on B Road, bring your planting plan. Call ahead and we’ll walk the rows together.</p><p>Take a green buttonwood, for example. For a walkway, we’d look for a clear trunk. For privacy, we’d look for branches all the way to the ground.</p><a class="btn" href="#contact">Plan a farm visit {icon('right')}</a></div></div></section>
 <section id="how"><div class="wrap buying"><div><small>Wholesale orders</small><h2>Buying from<br><em>our farm.</em></h2><p>On a bid deadline? Call us with your list.</p><a href="tel:+15617982087">{icon('phone')} (561) 798-2087</a></div><div>
 <details open><summary>How do I request a quote?</summary><p>Choose plants from the catalog or paste a spreadsheet. Include quantities, sizes, job location and your bid deadline. Review your list, then send the draft from your email app.</p><button data-quote>Build a quote list →</button></details>
 <details><summary>Can I see the plants before ordering?</summary><p>Yes. Ask us for current photos or call ahead to walk the rows. We’ll confirm which sizes and quantities are available before you make the trip.</p><a href="#contact">Hours and directions →</a></details>
 <details><summary>What if my plant isn’t listed?</summary><p>Add it to your quote as a custom plant. Tell us whether you need that exact variety or would consider a substitute. We’ll check and let you know.</p><button data-quote>Open quote list →</button></details>
 <details><summary>How do pickup and delivery work?</summary><p>Confirm your pickup time before sending a truck. For delivery inquiries, include the job address, access limits and target date so we can discuss options and cost.</p></details>
 <details><summary>Do you sell to homeowners?</summary><p>We’re a wholesale grower serving landscape professionals. We consider large residential and estate projects by request. Call to confirm hours to discuss your project.</p></details></div></div></section>
 {''.join(f'<template id="{p[0]}">{details(p)}</template>' for p in plants)}'''
Path('index.html').write_text(shell(home,'Abel Tree Farm | Wholesale Trees, Palms & Hedges in Loxahatchee',business['description'],''))
base='../'
paths=['']
for p in plants:
 path='inventory/'+p[0]+'.html'
 paths.append(path)
 related=[x for x in plants if x!=p and set(x[3].split())&set(p[3].split())][:3]
 links=''.join(f'<li><a href="{x[0]}.html">{e(x[1])}</a><i>{e(x[2])}</i></li>' for x in related)
 inner='<section class="wrap specimen"><a href="../index.html#grow">← Plant catalog</a>'+details(p).replace('h2>','h1>')+f'<section class="related"><h2>More plants to explore</h2><ul>{links}</ul><p><a href="../wholesale.html">How wholesale orders work</a> · <a href="../index.html#contact">Visit our Loxahatchee farm</a></p></section></section>' 
 Path(path).write_text(shell(inner,p[1]+' Wholesale | Abel Tree Farm, Loxahatchee FL',p[1]+' ('+p[2]+') at Abel Tree Farm in Loxahatchee, Florida. '+p[5]+' Ask for current wholesale sizes and pricing.',path))
base=''
for slug,(title,intro,sections) in guides.items():
 path=slug+'.html'
 paths.append(path)
 if slug=='privacy' and release and token:
  sections=[(h, 'This site uses Cloudflare Web Analytics to count visits and measure page performance. Cloudflare processes limited technical information, including page and referrer information and browser performance metrics. The quote builder does not send your plant rows, project details or contact fields to analytics. The catalog sets no advertising or tracking cookies. Hosting providers may process IP addresses and request logs. External links have separate privacy practices.' if h=='Cookies, hosting and links' else t) for h,t in sections]
 elif slug=='privacy' and release:
  sections=[(h,t.replace('This private preview requires ChatGPT sign-in. ','') if h=='Cookies, hosting and links' else t) for h,t in sections]
 if slug=='privacy':
  sections=[(h,t+' The catalog emits local browser interaction signals for phone, email and quote actions. These signals are not stored or transmitted to any analytics service.' if h=='Cookies, hosting and links' else t) for h,t in sections]
 if release:
  sections=[(h,t.replace('This preview does not','This website does not').replace(' and the private preview sign-in','')) for h,t in sections]
 blocks=''.join(f'<section><h2>{e(h)}</h2><p>{e(t)}</p></section>' for h,t in sections)
 draft=('<p class="draft">Your written order sets the agreed terms.</p>' if release else '<p class="draft">Draft buyer guide · Your written order sets the agreed terms.</p>') if slug=='wholesale' else ''
 body=f'''<div class="wrap guide"><div><small>Abel Tree Farm</small><h1>{e(title)}</h1><p class="intro">{e(intro)}</p>{draft}
 <div class="help"><b>Talk to the farm</b><a href="tel:+15617982087">(561) 798-2087</a><a href="mailto:abeltreefarm@aol.com">abeltreefarm@aol.com</a></div><a href="index.html#grow">← Back to plants</a></div>
 <div>{blocks}<p class="hint">{"Updated" if release else "Preview"} · December 16, 2026</p></div></div>'''
 Path(path).write_text(shell(body,title+' | Abel Tree Farm',intro,path))
Path('sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>https://www.abeltreefarm.com/'+x+'</loc></url>' for x in paths)+'</urlset>')

with open('plant-list.csv','w',newline='',encoding='utf-8-sig') as out:
 writer=csv.writer(out,lineterminator='\n')
 writer.writerow(['Plant','Quantity','Size','Specifications'])
 for plant in plants:
  writer.writerow([plant[1],'',plant[4].split('|')[0],''])

base='/'
missing='''<section class="wrap guide"><div><small>Page not found · 404</small><h1>This row is empty.</h1><p>We couldn’t find that page. Browse the catalog or call us for help finding a plant.</p><a class="btn" href="/index.html#grow">Browse plants</a></div><div class="field"><img src="/media/hero-gate.webp" alt="Watercolor of the Abel Tree Farm gate"></div></section>'''
Path('404.html').write_text(shell(missing,'Page not found | Abel Tree Farm','Browse the plant catalog or contact the farm.','404.html'))
