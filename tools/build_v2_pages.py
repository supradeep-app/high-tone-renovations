import sys,re,html
src,out=sys.argv[1],sys.argv[2]
h=open(src).read()
head=h[:h.index('<body>')]
body_open=h[h.index('<body>'):h.index('<header class="site">')]   # includes svg sprite
header=h[h.index('<header class="site">'):h.index('</header>')+9]
hero=h[h.index('<div class="hero">'):h.index('<div class="vals-b"')]
vals=h[h.index('<div class="vals-b"'):h.index('<div class="trust"')]
quote_sec=h[h.index('<section id="quote"'):h.index('</section>',h.index('<section id="quote"'))+10]
review_sec=h[h.index('<section id="reviews">'):h.index('</section>',h.index('<section id="reviews">'))+10]
about_sec=h[h.index('<section id="about"'):h.index('</section>',h.index('<section id="about"'))+10]
process_sec=h[h.index('<section id="process"'):h.index('</section>',h.index('<section id="process"'))+10]
footer_start=h.index('<footer class="site">',h.index('</main>'))
tail=h[footer_start:]
tail=tail.replace("form.addEventListener('submit',","form&&form.addEventListener('submit',",1)
ddjs='''<script>
(function(){
  var dd=document.querySelector('nav.main .dd'); if(!dd) return;
  var b=dd.querySelector('.dd-btn');
  function set(o){dd.classList.toggle('open',o);b.setAttribute('aria-expanded',o?'true':'false');}
  b.addEventListener('click',function(e){e.stopPropagation();set(!dd.classList.contains('open'));});
  document.addEventListener('click',function(e){if(!dd.contains(e.target))set(false);});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'){set(false);}});
})();
</script>
'''
tail=tail.replace('</body>',ddjs+'</body>',1)

css='''
<style>
/* Multi-page layout: short homepage, clickable service tiles, one page per service. */
.tiles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1rem}
@media (max-width:1000px){.tiles{grid-template-columns:repeat(2,minmax(0,1fr))}}
.tile{display:flex;flex-direction:column;gap:.5rem;padding:1.25rem;background:var(--paper);border:1px solid var(--line);border-radius:6px;text-decoration:none;color:var(--ink);min-height:150px;transition:border-color .15s,transform .15s}
.tile:hover{border-color:var(--ochre);transform:translateY(-2px)}
.tile .icon{width:46px;height:46px;border-radius:4px;background:var(--spruce);color:var(--ochre);display:grid;place-items:center}
.tile h3{font-size:1.2rem;margin:.3rem 0 0}
.tile p{margin:0;color:var(--muted);font-size:.92rem}
.tile .go{margin-top:auto;font-weight:600;font-size:.9rem;color:var(--acc-text)}
@media (max-width:560px){.tile{min-height:0;padding:1rem}.tile p{display:none}.tile h3{font-size:1.05rem}}
section.tight{padding-block:3.5rem}
.mini-review{display:grid;grid-template-columns:auto 1fr auto;gap:1.5rem;align-items:center;background:var(--paper);border:1px solid var(--line);border-top:3px solid var(--ochre);border-radius:6px;padding:1.5rem 1.75rem}
.mini-review .stars{color:var(--acc-text);font-size:1.2rem;letter-spacing:.15em}
.mini-review p{margin:0;font-size:1.1rem}
.mini-review small{display:block;color:var(--muted);margin-top:.3rem}
.mini-review a{font-weight:600;color:var(--acc-text);white-space:nowrap}
@media (max-width:760px){.mini-review{grid-template-columns:1fr;gap:.6rem}}
.cta-band{background:var(--spruce);color:var(--on-spruce);text-align:center}
.cta-band h2{color:var(--on-spruce)}
.cta-band p{color:var(--on-spruce-muted);margin:.6rem auto 1.6rem;max-width:36em}
.cta-band .ctas{display:flex;gap:.8rem;justify-content:center;flex-wrap:wrap}
.page-hero{background:var(--spruce);color:var(--on-spruce)}
.page-hero .wrap{padding-block:3rem 2.6rem;display:grid;grid-template-columns:1.2fr .8fr;gap:2.5rem;align-items:center}
.page-hero h1{font-size:clamp(2.4rem,5.5vw,4rem);text-transform:uppercase;color:var(--on-spruce)}
.page-hero p.lede{color:var(--on-spruce-muted);font-size:1.12rem;margin-top:1rem;max-width:34em}
.crumb{font-family:var(--f-mono);font-size:.78rem;color:var(--on-spruce-muted);margin-bottom:1rem}
.crumb a{color:var(--on-spruce-muted)}
.page-hero .art{border:1px solid var(--spruce-2);border-radius:6px;padding:1.5rem;color:var(--on-spruce-muted);aspect-ratio:4/3;display:grid;place-items:center;position:relative}
.page-hero .art .ph{position:absolute;top:10px;left:10px}
@media (max-width:860px){.page-hero .wrap{grid-template-columns:1fr}.page-hero .art{display:none}}
.two{display:grid;grid-template-columns:1fr 1fr;gap:2.5rem}
@media (max-width:860px){.two{grid-template-columns:1fr}}
.checks{list-style:none;padding:0;margin:0;display:grid;gap:.6rem}
.checks li{padding-left:1.6rem;position:relative}
.checks li::before{content:"";position:absolute;left:0;top:.55em;width:9px;height:9px;background:var(--ochre);transform:rotate(45deg)}
.faq details{border-bottom:1px solid var(--line);padding:.9rem 0}
.faq summary{cursor:pointer;font-weight:600;list-style:none;display:flex;justify-content:space-between;gap:1rem}
.faq summary::after{content:"+";color:var(--acc-text);font-size:1.3rem;line-height:1}
.faq details[open] summary::after{content:"–"}
.faq p{margin:.6rem 0 0;color:var(--muted)}
.steps-mini{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:1rem;counter-reset:s;list-style:none;padding:0;margin:0}
.steps-mini li{counter-increment:s;border-top:3px solid var(--line);padding-top:.8rem;font-weight:600}
.steps-mini li:first-child{border-top-color:var(--ochre)}
.steps-mini li::before{content:counter(s,decimal-leading-zero);display:block;font-family:var(--f-mono);font-size:.78rem;color:var(--acc-text);font-weight:400}
@media (max-width:700px){.steps-mini{grid-template-columns:1fr 1fr}}
.more{display:flex;flex-wrap:wrap;gap:.5rem}
.more a{border:1px solid var(--line);border-radius:99px;padding:.4rem .9rem;text-decoration:none;color:var(--ink);background:var(--paper);font-size:.92rem}
.more a:hover{border-color:var(--ochre)}
nav.main a[aria-current=page]{color:var(--on-spruce)}
/* Services dropdown */
nav.main .dd{position:relative}
nav.main .dd-btn{background:none;border:0;padding:0;font:inherit;font-weight:500;color:var(--on-spruce-muted);cursor:pointer;display:inline-flex;align-items:center;gap:.35rem}
nav.main .dd-btn:hover,nav.main .dd-btn[aria-current=page]{color:var(--on-spruce)}
nav.main .dd-btn::after{content:"";width:.42em;height:.42em;border-right:2px solid var(--ochre);border-bottom:2px solid var(--ochre);transform:translateY(-.15em) rotate(45deg);transition:transform .15s}
nav.main .dd.open .dd-btn::after{transform:translateY(.1em) rotate(-135deg)}
nav.main .sub{display:none;position:absolute;top:calc(100% + .9rem);left:-1rem;min-width:250px;background:var(--spruce);border:1px solid var(--spruce-2);border-top:2px solid var(--ochre);border-radius:0 0 6px 6px;padding:.4rem 0;list-style:none;margin:0;flex-direction:column;align-items:stretch;gap:0;z-index:60}
nav.main .sub::before{content:"";position:absolute;left:0;right:0;top:-1rem;height:1rem}
nav.main .sub a{display:block;padding:.55rem 1.1rem;white-space:nowrap;text-align:left}
nav.main .sub a:hover{background:var(--spruce-2);color:var(--on-spruce)}
nav.main .sub li.all a{color:var(--ochre);font-weight:600;border-bottom:1px solid var(--spruce-2);margin-bottom:.3rem}
nav.main .dd.open .sub{display:flex}
@media (hover:hover) and (min-width:861px){nav.main .dd:hover .sub,nav.main .dd:focus-within .sub{display:flex}}
@media (max-width:860px){
  nav.main .dd-btn{width:100%;justify-content:space-between;padding:.7rem 0}
  nav.main .sub{position:static;min-width:0;border:0;border-left:2px solid var(--ochre);border-radius:0;padding:0 0 .4rem;margin:0 0 .3rem .2rem}
  nav.main .sub::before{display:none}
  nav.main .sub a{padding:.55rem 1rem}
  nav.main .sub li.all a{border-bottom:0;margin:0}
}
@media (max-width:860px){.hero .spec{display:none}}
</style>
'''
head=head.replace('</head>',css+'</head>',1)

services=[
 ('painting','s-paint','Interior & exterior painting','Painting','Clean lines, proper prep and paint that lasts.','Painting',
  ['Walls, ceilings and trim','Cabinets and doors','Exterior siding, fascia and fences','Surface prep, patching and caulking','Color help if you want it'],
  [('Do you move furniture?','Yes. We move and cover furniture and floors, and put everything back when we finish.'),('Interior or exterior first?','Whatever suits your schedule. Exterior work depends on the weather, so we plan around it.'),('Do you supply the paint?','We can, or you can choose your own. Either way the price is agreed in writing first.')]),
 ('drywall','s-wall','Drywall','Drywall','New drywall, repairs and texture matching.','Drywall',
  ['New installs and hanging','Holes, cracks and water-damage repair','Texture matching so patches disappear','Taping, mudding and sanding','Ready-to-paint finish'],
  [('Can you match my existing texture?','Yes. We match common textures such as orange peel and knockdown so repairs blend in.'),('How long does a repair take?','Small patches are often done in a day or two, allowing for drying time between coats.'),('Do you paint after?','Yes, we can paint the repaired area or the whole room.')]),
 ('kitchen-remodels','s-kitchen','Kitchen remodels','Kitchens','Update a dated kitchen or rework the whole layout.','Kitchen remodel',
  ['Cabinets: new, refaced or painted','Countertops and backsplash','Flooring','Lighting, fixtures and electrical','Plumbing for sinks and appliances','Appliance installation'],
  [('How long does a kitchen remodel take?','It depends on the scope. A cabinet and countertop update is quicker than moving walls or plumbing. You get a schedule with the written estimate.'),('Can I still use my kitchen during the work?','Usually not for the main part of the job. We plan it so that period is as short as possible.'),('Do you handle permits?','Yes, where the job needs them, and the work is done to code.'),('Can you install my appliances?','Yes, including hookups for water and power.')]),
 ('bathroom-remodels','s-bath','Bathroom remodels','Bathrooms','From a simple refresh to a full rebuild.','Bathroom remodel',
  ['Showers and tubs','Tile floors and walls','Vanities, sinks and toilets','Plumbing and fixtures','Lighting and ventilation','Accessibility upgrades'],
  [('Can you do more than one bathroom?','Yes. We have remodeled whole houses, including several bathrooms at once.'),('Do you do walk-in showers?','Yes, including waterproofing and tile.'),('Is the work to code?','Yes. Plumbing and electrical work is done to code.')]),
 ('home-extensions','s-ext','Home extensions','Extensions','More living space without moving.','Home extension',
  ['Room additions','Enclosed patios and sunrooms','Garage conversions','Permits and inspections','Matching the existing house'],
  [('Do I need a permit?','Most extensions do. We handle the permit process as part of the job.'),('Will it match my house?','We match roof lines, siding and finishes so it looks like it was always there.')]),
 ('power-washing','s-wash','Power washing','Power washing','Bring back siding, driveways and decks.','Power washing',
  ['House siding','Driveways and walkways','Decks, patios and fences','Prep before painting'],
  [('Is it safe for my siding?','We adjust pressure for the surface so it cleans without damage.'),('Can you paint after washing?','Yes. Washing is the right first step before exterior painting.')]),
 ('landscaping','s-land','Landscaping & outdoor living','Landscaping','Make the outside as good as the inside.','Landscaping',
  ['Yard clean-up','Patios and walkways','Fences and decks','Grading and drainage','Planting beds'],
  [('Do you do one-time clean-ups?','Yes, including overgrown yards on homes that just changed hands.'),('Can you fix drainage problems?','Yes, with grading and drainage work where it is needed.')]),
 ('new-homes','s-home','New home construction','New homes','Ground-up homes built on your lot.','New home',
  ['Planning and permits','Site prep and foundations','Framing through finishes','One point of contact throughout'],
  [('Do I need my own lot?','Yes, we build on your lot.'),('Who is my point of contact?','David, from the first meeting to handing over the keys.')]),
]

def nav(cur):
    def li(u,t): return f'<li><a href="{u}"{" aria-current=\"page\"" if u==cur else ""}>{t}</a></li>'
    svc_cur=cur=='services.html' or any(cur==f'{x[0]}.html' for x in services)
    sub='<li class="all"><a href="services.html">All services</a></li>'+''.join(li(f'{x[0]}.html',x[2].replace('&','&amp;')) for x in services)
    dd=f'<li class="dd"><button class="dd-btn" type="button" aria-expanded="false" aria-controls="svcMenu"{" aria-current=\"page\"" if svc_cur else ""}>Services</button><ul class="sub" id="svcMenu">{sub}</ul></li>'
    lis=li('index.html','Home')+dd+li('about.html','About')+li('reviews.html','Reviews')
    return f'''<header class="site">
  <div class="wrap">
    <a class="brand" href="index.html">{re.search(r'<img [^>]*alt="High Tone Renovations"[^>]*>',header).group(0)}</a>
    <button class="menu-btn" id="menuBtn" aria-expanded="false" aria-controls="mainNav">Menu</button>
    <nav class="main" id="mainNav">
      <ul>
        {lis}
        <li><a class="call" href="tel:+18327592015" aria-label="Call (832) 759-2015">(832) 759-2015</a></li>
        <li><a class="btn btn-primary" href="estimate.html">Free estimate</a></li>
      </ul>
    </nav>
  </div>
</header>'''

def page(fn,title,cur,main):
    hd=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',head,1)
    open(f'{out}/{fn}','w').write(hd+body_open+nav(cur)+'\n<main id="top">\n'+main+'\n</main>\n'+tail)

def tile(slug,icon,title,short,blurb):
    return f'<a class="tile" href="{slug}.html"><span class="icon"><svg width="34" height="24" viewBox="0 0 240 166" aria-hidden="true"><use href="#{icon}"/></svg></span><h3>{title.replace("&","&amp;")}</h3><p>{blurb}</p><span class="go">See details →</span></a>'
tiles=''.join(tile(s,i,t,sh,b) for s,i,t,sh,b,_,_,_ in services)

cta='''<section class="cta-band tight"><div class="wrap">
    <h2>Contact for more information and estimates</h2>
    <p>Tell us what you have in mind. We'll call within 1 to 2 business days to set up a free on-site estimate.</p>
    <div class="ctas"><a class="btn btn-primary" href="estimate.html">Get a free estimate</a><a class="btn btn-ghost" href="tel:+18327592015">Call (832) 759-2015</a></div>
  </div></section>'''

hero2=hero.replace('href="#quote"','href="estimate.html"')
home=hero2+vals+f'''<section class="tight" id="services"><div class="wrap">
    <div class="sec-head"><div><p class="eyebrow">Services</p><h2>What can we help with?</h2></div><p>Tap a service to see what's included.</p></div>
    <div class="tiles">{tiles}</div>
  </div></section>
  <section class="tight" style="padding-top:0"><div class="wrap">
    <div class="mini-review"><span class="stars" aria-label="5 out of 5 stars">★★★★★</span><div><p>"David remodeled the whole thing: kitchen, all 3½ bathrooms, floors, plumbing and electrical. On time, prompt and responsive."</p><small>Supradeep A. · Kingwood · Full home remodel</small></div><a href="reviews.html">Read the review →</a></div>
  </div></section>
  '''+cta
page('index.html','High Tone Renovations | Painting, Remodels, Landscaping &amp; New Homes in Houston','index.html',home)

page('services.html','Services | High Tone Renovations','services.html',f'''<div class="page-hero"><div class="wrap"><div><p class="crumb"><a href="index.html">Home</a> / Services</p><h1>Our services</h1><p class="lede">Painting, drywall, remodels, extensions, power washing, landscaping and new homes around Houston.</p></div></div></div>
  <section class="tight"><div class="wrap"><div class="tiles">{tiles}</div></div></section>'''+cta)

for s,i,t,sh,b,val,incl,faq in services:
    others=''.join(f'<a href="{s2}.html">{t2.replace("&","&amp;")}</a>' for s2,_,t2,*_ in services if s2!=s)
    lis=''.join(f'<li>{x}</li>' for x in incl)
    fq=''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q,a in faq)
    T=t.replace('&','&amp;')
    main=f'''<div class="page-hero"><div class="wrap">
      <div><p class="crumb"><a href="index.html">Home</a> / <a href="services.html">Services</a> / {T}</p>
        <h1>{T}</h1><p class="lede">{b} Serving Houston, Kingwood and surrounding areas.</p>
        <div class="ctas" style="display:flex;gap:.8rem;flex-wrap:wrap;margin-top:1.6rem"><a class="btn btn-primary" href="estimate.html?service={val.replace(' ','%20')}">Get a free estimate</a><a class="btn btn-ghost" href="tel:+18327592015">Call (832) 759-2015</a></div></div>
      <div class="art"><span class="ph">Photo coming soon</span><svg viewBox="0 0 240 166" width="100%" aria-hidden="true"><use href="#{i}"/></svg></div>
    </div></div>
  <section class="tight"><div class="wrap two">
      <div><p class="eyebrow">What's included</p><h2 style="margin-bottom:1.2rem">What we do</h2><ul class="checks">{lis}</ul></div>
      <div class="faq"><p class="eyebrow">Questions</p><h2 style="margin-bottom:.6rem">Common questions</h2>{fq}</div>
  </div></section>
  <section class="tight process-band"><div class="wrap"><p class="eyebrow">How it works</p><h2 style="margin-bottom:1.4rem">Five simple steps</h2>
      <ol class="steps-mini"><li>Free site visit</li><li>Written estimate</li><li>Plan &amp; schedule</li><li>The work</li><li>Walkthrough</li></ol></div></section>
  {cta}
  <section class="tight"><div class="wrap"><p class="eyebrow">Other services</p><div class="more">{others}</div></div></section>'''
    page(f'{s}.html',f'{T} in Houston | High Tone Renovations','services.html',main)

page('about.html','About | High Tone Renovations','about.html',about_sec.replace('class="process-band"','class="tight"')+cta)
page('reviews.html','Reviews | High Tone Renovations','reviews.html',review_sec+cta)
est=quote_sec.replace('<section id="quote" class="contact-band">','<section id="quote" class="contact-band tight">')
est+='''<script>{const s=new URLSearchParams(location.search).get('service');if(s){const r=[...document.querySelectorAll('input[name=service]')].find(x=>x.value===s);if(r)r.checked=true;}}</script>'''
page('estimate.html','Free estimate | High Tone Renovations','estimate.html',est)
print('ok')
