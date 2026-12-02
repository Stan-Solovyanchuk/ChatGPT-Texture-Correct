#!/usr/bin/env python3
"""Technical SEO lint for the static site in public/. Exits 1 on any failure."""
import re,json,sys,os,glob
from html.parser import HTMLParser
ROOT='public';BASE='https://texture-correct.vercel.app'
pages={}
for f in glob.glob(ROOT+'/**/*.html',recursive=True):
    rel=os.path.relpath(f,ROOT)
    if rel=='404.html' or rel.startswith('google'):continue
    url='/' if rel=='index.html' else '/'+rel[:-5]
    if url.endswith('/index'):url=url[:-6] or '/'
    pages[url]=f
sm=open(ROOT+'/sitemap.xml').read()
smurls=set(re.findall(r'<loc>(.*?)</loc>',sm))
fails=[];warn=[]
def F(u,m):fails.append(f'{u}: {m}')
def W(u,m):warn.append(f'{u}: {m}')
titles={};descs={}
for url,f in sorted(pages.items()):
    s=open(f).read()
    t=re.search(r'<title>(.*?)</title>',s,re.S);d=re.search(r'<meta name="description" content="(.*?)"',s)
    c=re.search(r'<link rel="canonical" href="(.*?)"',s)
    if not t:F(url,'no title')
    else:
        tt=t.group(1)
        if len(tt)>65:W(url,f'title {len(tt)} chars')
        if tt in titles:F(url,'duplicate title with '+titles[tt])
        titles[tt]=url
    if not d:F(url,'no meta description')
    else:
        if not 70<=len(d.group(1))<=165:W(url,f'description {len(d.group(1))} chars')
        if d.group(1) in descs:F(url,'duplicate description')
        descs[d.group(1)]=url
    exp=BASE+(url if url!='/' else '/')
    if not c or c.group(1)!=exp:F(url,f'canonical {c.group(1) if c else None} != {exp}')
    if exp not in smurls and not url.startswith('/app'):F(url,'missing from sitemap')
    if len(re.findall(r'<h1[ >]',s))!=1:F(url,'h1 count %d'%len(re.findall(r'<h1[ >]',s)))
    for k in ('og:title','og:description','og:image','og:url','twitter:card'):
        if k not in s:F(url,'missing '+k)
    if 'name="viewport"' not in s:F(url,'no viewport')
    if '<html lang=' not in s:F(url,'no lang')
    for m in re.finditer(r'<img\b[^>]*>',s):
        tag=m.group(0)
        if 'alt=' not in tag:F(url,'img without alt')
        if 'width=' not in tag or 'height=' not in tag:W(url,'img without width/height')
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>',s,re.S):
        try:json.loads(m.group(1))
        except Exception as e:F(url,'bad JSON-LD '+str(e))
    if 'application/ld+json' not in s:W(url,'no structured data')
    for h in re.findall(r'<a [^>]*href="(/[^"#?]*)',s):
        h2=h.rstrip('/') or '/'
        if h2 not in pages and not os.path.exists(ROOT+h) and h2 not in ('/app',):
            F(url,'broken internal link '+h)
    if url!='/' and not re.search(r'BreadcrumbList',s) and not url.startswith('/app'):W(url,'no breadcrumb schema')
for u in smurls:
    p=u.replace(BASE,'') or '/'
    if p!='/' and p.rstrip('/') not in pages:F('sitemap',f'{u} has no page')
print(f'{len(pages)} pages checked')
for w in warn:print('WARN',w)
for f in fails:print('FAIL',f)
sys.exit(1 if fails else 0)
