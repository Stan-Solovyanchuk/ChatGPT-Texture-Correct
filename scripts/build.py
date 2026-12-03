#!/usr/bin/env python3
"""Generates material pages, blog posts, blog index, and sitemap into public/. Run: python3 scripts/build.py"""
import json,os,datetime
ROOT=os.path.join(os.path.dirname(__file__),'..','public')
SITE='https://texture-correct.vercel.app'
TODAY='2026-12-02'
ARTM='<meta property="article:published_time" content="2026-12-02">\n<meta property="article:modified_time" content="2026-12-02">\n<meta property="article:author" content="Texture Correct">'
ORG={"@type":"Organization","name":"Texture Correct","url":SITE+"/","logo":{"@type":"ImageObject","url":SITE+"/og.png"}}
NAV='<nav><a class="mark" href="/">Texture Correct</a><a href="/app">Open the tool</a><a href="/materials">Materials</a><a href="/blog">Blog</a></nav>'
FOOT='<footer>Texture Correct runs entirely in your browser. Your images are not uploaded anywhere. Not affiliated with OpenAI. <a href="/">Home</a> · <a href="/app">Tool</a> · <a href="/materials">Materials</a> · <a href="/blog">Blog</a> · <a href="/why-ai-images-look-too-smooth">Guide</a></footer>'
BA='''<div class="ba"><figure><picture><source type="image/webp" srcset="/img/concrete-before-640.webp 640w, /img/concrete-before.webp 994w" sizes="(max-width:700px) 100vw, 700px"><img src="/img/concrete-before.jpg" width="994" height="724" alt="AI-generated dark concrete wall covered in scribbly, hair-like artificial grain" loading="lazy"></picture><figcaption>Before: ChatGPT output</figcaption></figure><figure><picture><source type="image/webp" srcset="/img/concrete-after-640.webp 640w, /img/concrete-after.webp 994w" sizes="(max-width:700px) 100vw, 700px"><img src="/img/concrete-after.jpg" width="994" height="724" alt="The same concrete wall after Texture Correct, with the scribble pattern replaced by an irregular, pitted concrete surface" loading="lazy"></picture><figcaption>After: Texture Correct</figcaption></figure></div>'''

def seo_title(t):
    full=t+' | Texture Correct'
    if len(full)<=60:return full
    if len(t)<=60:return t
    return t[:57].rsplit(' ',1)[0]+'...'

def page(path,title,desc,h1,body,jsonld,og='/og.jpg',kind='article'):
    url=SITE+('/'+path if path else '/')
    ld=''.join('<script type="application/ld+json">%s</script>'%json.dumps(j) for j in jsonld)
    html=f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#1c1c1e">
<meta name="author" content="Texture Correct">
<link rel="alternate" type="text/plain" href="/llms.txt" title="Texture Correct summary for language models">
<meta property="og:type" content="{kind}">
{ARTM if kind=="article" else ""}
<meta property="og:site_name" content="Texture Correct">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_US">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{SITE}{og}">
<link rel="stylesheet" href="/style.css">
{ld}
<!-- Google Tag Manager -->
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-TQNCHSNS"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
</script>
</head>
<body>
<main>
{NAV}
<h1>{h1}</h1>
<p class="meta">Updated <time datetime="{TODAY}">December 2, 2026</time> · Free, runs in your browser, no upload</p>
{body}
{FOOT}
</main>
{'<script src="/demo.js"></script>' if 'class="demo"' in body else ''}
</body>
</html>
'''
    out=os.path.join(ROOT,path+'.html') if path else None
    os.makedirs(os.path.dirname(out),exist_ok=True)
    open(out,'w').write(html)

def crumbs(items):
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":SITE+u} for i,(n,u) in enumerate(items)]}
def article(headline,path,desc,typ="Article"):
    return {"@context":"https://schema.org","@type":typ,"headline":headline,"description":desc,"datePublished":TODAY,"dateModified":TODAY,"mainEntityOfPage":{"@type":"WebPage","@id":SITE+'/'+path},"author":ORG,"publisher":ORG,"image":{"@type":"ImageObject","url":SITE+"/og.jpg","width":1200,"height":630},"inLanguage":"en","isAccessibleForFree":True}
def faq(qas):
    return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in qas]}
def faq_html(qas):
    return '<h2>Frequently asked questions</h2>'+''.join('<h3>%s</h3><p>%s</p>'%(q,a) for q,a in qas)
def howto(name,desc,steps,path):
    return {"@context":"https://schema.org","@type":"HowTo","name":name,"description":desc,"totalTime":"PT5M","tool":[{"@type":"HowToTool","name":"Texture Correct (free, in your browser)"}],"step":[{"@type":"HowToStep","position":i+1,"name":st.split('. ')[0].rstrip('.')[:90],"text":st,"url":SITE+'/'+path+'#how-to-fix-it'} for i,st in enumerate(steps)]}

CTA='<a class="cta" href="/app">Open Texture Correct</a>'
CARPET_DEMO='''<div class="demo" style="aspect-ratio:640/512" role="img" aria-label="Carpet before and after">
  <picture><img loading="lazy" decoding="async" src="/img/carpet-before.webp" width="640" height="512" alt="AI-generated beige carpet with a scribbly, swirly artificial pattern"></picture>
  <picture><img loading="lazy" decoding="async" src="/img/carpet-after.webp" width="640" height="512" alt="The same carpet with fine, even fibre texture"></picture>
  <div class="bar"></div>
  <span class="lab" style="left:10px">Before</span><span class="lab" style="right:10px">After</span>
</div>'''

# ---------- materials ----------
M=[
('concrete','Concrete','Concrete','Concrete',
 'AI concrete usually comes out as polished slab, repeating hair-like grain, or a smeared gradient. Real concrete has pinholes (bug holes), small aggregate pits, hairline cracks, trowel marks and uneven staining.',
 ['Select only the concrete, not the floor, trim or objects in front of it.','Choose the Concrete preset. It also removes the scribbly or swirly grain ChatGPT draws on walls.','If the surface has a scribbly or swirly pattern, raise Calm existing pattern toward 100% so the generator\'s fake grain is flattened before new texture is added.','Start at medium intensity. Concrete should look rough but not like sandpaper; lower depth if the lighting starts to look wrong.'],
 'The example on this page is this case: a concrete wall with artificial scribbly grain, fixed with the Concrete preset (concrete style with real concrete photo detail 1.5, fineness 1.5, relief 2, scale 10, intensity 0.25, depth 0.65, density 1, fine grain 0.4, calm at 100% with calm size 9). Use that preset first when the generator\'s pattern, not smoothness, is the problem.'),
('drywall','Drywall','Drywall','Damaged drywall',
 'AI drywall tends to be perfectly flat and uniform, even when the prompt says damaged. Real drywall shows paper facing, joint compound ridges, screw dimples, torn paper, crumbling gypsum and water softening.',
 ['Select the wall area, leaving the damaged edges, holes and exposed gypsum alone if they already look right.','Choose Damaged drywall (pitted style, higher irregularity).','Use a larger scale than for concrete so the texture reads as broken paper and compound, not fine grain.','Add a second pass on the damage itself with a different seed and higher depth.','Keep intensity moderate on undamaged areas; drywall is smoother than people expect outside the damage.'],
 'Useful for restoration, water damage and renovation imagery where the wall must look believably damaged.'),
('plaster','Plaster','Plaster','Rough plaster',
 'AI plaster often looks like smooth paint or a repeating stipple. Real plaster has trowel sweeps, soft undulation, hairline cracks and low, broad relief rather than sharp pits.',
 ['Select the plastered wall.','Choose Rough plaster (fbm style).','Use a medium-to-large scale and low-to-medium depth; plaster relief is soft and broad.','Use a slight stretch and angle to imitate trowel direction if the wall has visible sweeps.','Keep density low so the surface is not overly busy.'],
 'Works for Venetian-style, lime and stucco-type finishes when you want a hand-troweled look.'),
('wood-grain','Wood grain','Wood','Wood',
 'AI wood can look like a printed pattern, with grain that repeats or ignores the board edges. Real wood has fibres that run in one direction, with pores and small ridges along them.',
 ['Select one board or surface at a time so the grain direction can differ.','Choose Wood. It uses stretch to elongate the texture along one axis.','Set the angle to match the grain direction in the image.','Keep scale small to medium; wood fibre is fine detail.','For weathered or reclaimed wood, raise depth and irregularity.'],
 'Because grain direction matters, treat each plank or panel as its own selection when angles differ.'),
('brick','Brick','Brick','Brick',
 'AI brick often has uniform faces and mortar lines that are too clean. Real brick has face pitting, edge chips, uneven mortar depth and weathering.',
 ['Select the brick faces; avoid the mortar joints if they already have depth.','Choose Brick.','Use a medium scale with moderate depth so faces look weathered, not melted.','Run a second light pass over the mortar with a smaller scale and a different seed.','Keep colour variation from the original; the tool keeps overall brightness and colour.'],
 'Good for exterior and heritage imagery where the brickwork needs age.'),
('stone','Natural stone','Stone','Natural stone',
 'AI stone tends to look polished or plastic. Real stone has crystalline grain, pits, fractures and uneven cleft faces.',
 ['Select the stone surface.','Choose Natural stone.','Raise depth for split or cleft faces, lower it for honed surfaces.','Use a medium scale; very fine texture reads as sand.','Re-run with another seed on large surfaces to avoid a visible repeat.'],
 'Applies to walls, paving and countertops that should read as natural rather than manufactured.'),
('asphalt','Asphalt','Asphalt','Asphalt',
 'AI asphalt is often a flat dark gradient. Real asphalt has exposed aggregate, tight granular texture, patches, cracks and oil staining.',
 ['Select the paved area.','Choose Asphalt.','Use a small scale and high density for tight aggregate texture.','Keep depth moderate; harsh relief looks like gravel.','Layer a second pass on worn lanes or edges.'],
 'Useful for roads, driveways and parking lots in generated scenes.'),
('carpet','Carpet','Carpet','Carpet',
 'AI carpet often looks like a flat, blurry colour fill or a printed pattern with no fibre in it. Real carpet has dense short fibres or loops, tiny shadows between tufts, uneven pile direction and wear where it gets walked on.',
 ['Select the carpet only, leaving furniture, skirting boards and the floor edge unselected.','Choose Carpet. It uses a small scale and full density for fibre-sized detail.','Keep depth low to moderate; deep relief looks like grass or fur.','Raise irregularity on worn paths and lower it in sheltered corners so the pile does not look uniform.','Run a second light pass with a different seed if the carpet fills a large part of the image.'],
 'Works for living rooms, offices, hotels and restoration scenes where the carpet needs to read as real fibre, not a flat colour.'),
('water-damage','Water-damaged surfaces','Water damage','Water-damaged surface',
 'AI water damage is often a clean brown stain on a smooth wall. Real damage includes swelling, bubbling paint, peeling, efflorescence, softened material and uneven texture around the stain.',
 ['Select the damaged region and a margin around it.','Choose Water-damaged surface.','Use higher irregularity and depth than for dry surfaces.','Apply a second pass with a different seed on the worst area for layered damage.','Leave the original stain colour; the tool changes surface relief, not hue.'],
 'Common for restoration, insurance and property-damage visuals where the texture has to look credible.'),
]
PAGES=[]
for slug,name,short,preset,problem,steps,note in M:
    path='fix-ai-%s-texture'%slug
    title='Fix AI %s Texture | Texture Correct'%short
    desc='How to fix AI-generated %s that looks too smooth or fake. What real %s looks like and the exact steps to add realistic texture in your browser.'%(short.lower(),short.lower())
    if slug=='carpet':
        EXH=CARPET_DEMO;EXC='A real result: a ChatGPT carpet with a scribbly, swirly pattern, corrected with the Carpet preset. Drag to compare.'
    else:
        EXH=BA;EXC='A real result: a ChatGPT concrete wall with artificial scribbly grain, corrected with the Concrete preset. The metal box and everything outside the wall were left unselected. Settings differ by material.'
    steps_html=''.join('<li>%s</li>'%s for s in steps)
    others=''.join('<li><a href="/fix-ai-%s-texture">%s</a></li>'%(s2,n2) for s2,n2,_,_,_,_,_ in M if s2!=slug)
    low=short.lower()
    qas=[
      ('Why does AI-generated %s look fake?'%low, problem),
      ('How do I fix AI-generated %s without regenerating the image?'%low, 'Open Texture Correct, paint over the %s only and apply the %s preset. %s Everything outside your selection stays exactly as generated, so the composition, lighting and objects you liked are kept.'%(low,preset,steps[1])),
      ('Does Texture Correct upload my image or change the rest of it?','No. It runs entirely in your browser, so the image is not uploaded anywhere, and it only changes pixels inside the area you select. Overall brightness of the selection is preserved, so colour does not shift.'),
      ('Is Texture Correct free?','Yes. It is free to use, needs no account and has no watermark.'),
    ]
    body=f'''<p class="tldr"><strong>Short answer:</strong> AI-generated {low} looks fake because generators average out the fine, irregular detail real {low} has. Select only the {low} in Texture Correct, apply the {preset} preset, and the rest of the image stays untouched.</p>
<p>{problem}</p>
<p>Regenerating the whole image to fix it usually changes the rest of the picture. Texture Correct changes only the surface you select.</p>
{CTA}
<h2 id="how-to-fix-it">How to fix it</h2>
<ol>{steps_html}</ol>
<p>{note}</p>
<h2>Example</h2>
{EXH}
<p class="cap">{EXC}</p>
{faq_html(qas)}
<h2>Other materials</h2>
<ul>{others}</ul>
<h2>Keep reading</h2>
<ul><li><a href="/why-ai-images-look-too-smooth">Why AI images look too smooth, and how to fix them</a></li><li><a href="/blog/how-to-make-chatgpt-images-look-more-realistic">How to make ChatGPT images look more realistic</a></li><li><a href="/blog/does-prompting-for-rough-texture-work">Does prompting for rough texture work?</a></li><li><a href="/materials">All materials</a> · <a href="/blog">Blog</a> · <a href="/app">Open the tool</a></li></ul>'''
    h1='Fix AI-generated %s texture'%low
    page(path,title,desc,h1,body,[article(h1,path,desc,"TechArticle"),howto(h1,desc,steps,path),faq(qas),crumbs([('Home','/'),('Materials','/materials'),(name,'/'+path)])])
    PAGES.append((path,h1,desc,body))

# materials hub
items=''.join('<li><a href="/fix-ai-%s-texture">%s</a></li>'%(s,n) for s,n,_,_,_,_,_ in M)
page('materials','AI Image Texture Fixes by Material | Texture Correct',
 'Guides for fixing smooth, fake-looking AI-generated surfaces by material: concrete, drywall, plaster, wood, brick, stone, asphalt, carpet and water damage.',
 'Fix AI image textures by material',
 f'<p>Each material fails in a different way in AI images, so each needs different settings. Pick the surface you are fixing.</p><ul>{items}</ul>{CTA}',
 [crumbs([('Home','/'),('Materials','/materials')]),{"@context":"https://schema.org","@type":"CollectionPage","name":"AI image texture fixes by material","url":SITE+"/materials","isPartOf":{"@type":"WebSite","name":"Texture Correct","url":SITE+"/"},"mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"name":m[1],"url":SITE+"/fix-ai-%s-texture"%m[0]} for i,m in enumerate(M)]}}],kind='website')

# ---------- blog ----------
P=[
('how-to-make-chatgpt-images-look-more-realistic','How to Make ChatGPT Images Look More Realistic','Practical ways to make ChatGPT-generated images look more realistic, from prompts to fixing smooth or fake surface texture after generation.',
'''<p>ChatGPT images often look right at a glance and wrong up close. The usual giveaways are skin and surfaces that are too clean, repeating patterns, and detail that looks painted on. Some of this you can influence while generating, and some is better fixed afterwards.</p>
<h2>Fix it in the prompt first</h2>
<p>Describe the surface specifically: "board-formed concrete with bug holes and hairline cracks" gives better results than "concrete wall". Ask for natural, uneven lighting and mention a real camera context such as an ordinary phone photo. These help but do not remove the problem, and repeated regeneration changes the composition each time.</p>
<h2>Fix the surface afterwards</h2>
<p>When the composition is right and only a surface is wrong, correct that surface instead of regenerating. Select the area in <a href="/app">Texture Correct</a>, pick the material, and apply. Everything outside the selection stays the same.</p>
<h2>When the texture is the problem, not the lack of it</h2>
<p>Sometimes ChatGPT does not make a surface too smooth. It fills it with scribbly, hair-like or swirly grain. Adding more texture on top makes that worse. The Calm existing pattern setting reduces the fake grain first, then adds new relief. See <a href="/blog/fix-ai-concrete-texture-example">the concrete example</a> and <a href="/materials">material guides</a>.</p>
<h2>Check at 100%</h2>
<p>Zoom to full size before exporting. Realism problems that disappear in a small preview show up in the final image.</p>'''),
('does-prompting-for-rough-texture-work','Does Prompting for Rough Texture Work in AI Images?','Why asking an image generator for rough, damaged or weathered texture often fails, and what to do when the result is still too smooth.',
'''<p>The common advice is to add words like "rough", "weathered" or "damaged" to the prompt. It helps a little. It rarely solves the problem for large flat surfaces such as walls, floors and countertops.</p>
<h2>What goes wrong</h2>
<p>Generators tend to average fine detail. A request for rough concrete can return a surface that is evenly bumpy, glossy, or covered in a tiny repeating pattern. The model is good at the idea of roughness and weak at the irregular, multi-scale variation real surfaces have.</p>
<h2>What to try</h2>
<ul><li>Name specific features: pinholes, trowel marks, peeling paint, exposed aggregate.</li><li>Ask for one surface condition at a time rather than a long list.</li><li>Generate a few variants and pick the best composition, then fix texture afterwards.</li></ul>
<h2>When prompting stops helping</h2>
<p>Keep the version with the right composition and correct the texture locally with <a href="/app">Texture Correct</a>. See the guides for <a href="/fix-ai-concrete-texture">concrete</a>, <a href="/fix-ai-drywall-texture">drywall</a> and <a href="/fix-ai-plaster-texture">plaster</a>.</p>'''),
('ai-images-for-restoration-and-construction-marketing','Using AI Images for Construction and Restoration Marketing','What to watch for when using AI-generated images of damaged walls, flooding and building work in contractor and restoration marketing.',
'''<p>Contractors and restoration companies use AI images when real job photos are not available or cannot be shared. The images need to look credible, because damaged materials are what the audience knows best.</p>
<h2>Where AI images fail in this niche</h2>
<ul><li>Drywall that is perfectly flat around a hole.</li><li>Water damage that is a clean stain with no swelling or peeling.</li><li>Concrete with a repeating grain pattern.</li></ul>
<p>Anyone who works with these materials will notice, and it weakens trust in the page.</p>
<h2>Fix it before publishing</h2>
<p>Select the affected surface and add realistic relief with <a href="/fix-ai-water-damage-texture">water damage</a>, <a href="/fix-ai-drywall-texture">drywall</a> or <a href="/fix-ai-concrete-texture">concrete</a> settings. Compare at full size against a real photo of the same material.</p>
<h2>Be honest about what the image is</h2>
<p>An AI image is an illustration. Do not present it as a photo of a specific job or customer. Follow the disclosure rules of the platforms where you publish. See <a href="/blog/disclosing-ai-images-and-retouching">disclosing AI images and retouching</a>.</p>'''),
('what-real-surface-relief-looks-like','What Real Surface Texture Looks Like, and Why AI Misses It','What makes real concrete, plaster and wood look real: multi-scale detail, irregular spacing, and relief that responds to light.',
'''<p>Real surfaces have detail at several sizes at once: large undulation, medium patches, and fine pits or fibres. The sizes are not evenly spaced, and the pattern does not repeat.</p>
<h2>Three properties worth checking</h2>
<ul><li><strong>Multi-scale detail.</strong> Large, medium and fine features all present.</li><li><strong>Irregularity.</strong> Clusters and gaps instead of even spacing.</li><li><strong>Lighting response.</strong> Relief catches light on one side and shades on the other, consistently with the scene.</li></ul>
<h2>How AI images miss it</h2>
<p>Common failures are a single scale of detail, repeating swirls or hair-like strands, and texture that is painted flat instead of shaped by light.</p>
<h2>How Texture Correct approaches it</h2>
<p>It builds noise at several scales, turns it into a height map, shades it from the gradient like real relief, and keeps the original average brightness and colour. Details are on the <a href="/why-ai-images-look-too-smooth">guide page</a>. Try it on your own image in the <a href="/app">tool</a>.</p>'''),
('disclosing-ai-images-and-retouching','Disclosing AI Images and Retouching: What to Keep in Mind','Short practical notes on labelling AI-generated images and editing them, for businesses publishing generated visuals.',
'''<p>This is general information, not legal advice. Rules differ by platform, country and industry.</p>
<h2>Label generated images accurately</h2>
<p>If an image is AI-generated, do not describe it as a photo of a real job, product or person. Many platforms ask for AI labels on realistic generated content.</p>
<h2>Editing texture is still editing</h2>
<p>Improving surface texture on an AI image does not make it a photograph. Keep the same disclosure you would have used before the edit.</p>
<h2>Advertising and claims</h2>
<p>Do not use generated images to imply results, conditions or work that did not happen. Check the rules of the ad platform and your industry.</p>
<p>For practical fixes see <a href="/blog/how-to-make-chatgpt-images-look-more-realistic">how to make ChatGPT images look more realistic</a>.</p>'''),
]
# example post (the real before/after)
P.append(('fix-ai-concrete-texture-example','Real Example: Fixing ChatGPT Concrete With Artificial Grain','A real before and after: a ChatGPT-generated concrete wall with scribbly artificial grain, fixed with Texture Correct, with the exact settings used.',
f'''<p>This is the problem Texture Correct was built for. ChatGPT generated a dark concrete wall. At a distance it passes. Up close, the surface is covered in scribbly, hair-like strands that no real concrete has.</p>
{BA}
<h2>Settings used</h2>
<ul><li>Selection: the concrete wall only. The electrical box, railing, steps and puddle were not selected.</li><li>Preset: Concrete (concrete style with real concrete photo detail 1.5, fineness 1.5, relief 2, scale 10, intensity 0.25, depth 0.65, density 1, fine grain 0.4, calm size 9).</li><li>Calm existing pattern: 100%.</li></ul>
<h2>Why calm first</h2>
<p>Adding rough texture on top of the scribble pattern would keep the scribbles. The tool subtracts the small-scale pattern first, then adds procedural concrete: fine sand grit, scattered bug holes of different sizes, pale aggregate flecks and soft mottling. It is one pass with one preset. The output above is the unretouched result of one pass.</p>
<p>Try your own image in the <a href="/app">tool</a>, or read the <a href="/fix-ai-concrete-texture">concrete guide</a>.</p>'''))
P=[(a,b,c,d) for a,b,c,d in P]
page_urls=[]
li=''
for slug,title,desc,body in P:
    path='blog/'+slug
    rel=''.join('<li><a href="/blog/%s">%s</a></li>'%(a,b) for a,b,_,_ in P if a!=slug)[:4000]
    tail='<h2>Related reading</h2><ul>%s<li><a href="/why-ai-images-look-too-smooth">Why AI images look too smooth</a></li><li><a href="/materials">Fix textures by material</a></li><li><a href="/app">Open the tool</a></li></ul><p><a href="/blog">All posts</a></p>'%rel
    page(path,seo_title(title),desc,title,'<p class="tldr"><strong>Summary:</strong> '+desc+'</p>'+body+tail,[article(title,path,desc,"BlogPosting"),crumbs([('Home','/'),('Blog','/blog'),(title,'/'+path)])])
    PAGES.append((path,title,desc,body))
    li+='<li><a href="/blog/%s">%s</a><br><span class="cap">%s</span></li>'%(slug,title,desc)
page('blog','Texture Correct Blog: Fixing AI Image Textures',
 'Guides on fixing smooth or fake-looking AI-generated images, realistic surface texture, and using AI visuals responsibly.',
 'Blog',f'<p>Guides on making AI-generated images look real.</p><ul>{li}</ul>{CTA}',[crumbs([('Home','/'),('Blog','/blog')]),{"@context":"https://schema.org","@type":"CollectionPage","name":"Texture Correct Blog","url":SITE+"/blog","mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"name":p[1],"url":SITE+"/blog/"+p[0]} for i,p in enumerate(P)]}}],kind='website')

# sitemap
urls=['','app','why-ai-images-look-too-smooth','materials','blog']+['fix-ai-%s-texture'%m[0] for m in M]+['blog/'+p[0] for p in P]
sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>%s/%s</loc><lastmod>%s</lastmod></url>\n'%(SITE,u,TODAY) for u in urls)+'</urlset>\n'
open(os.path.join(ROOT,'sitemap.xml'),'w').write(sm.replace(SITE+'/</loc>',SITE+'/</loc>'))
print(len(urls),'urls')

# ---------- robots.txt, llms.txt, llms-full.txt ----------
import re,html as _h
BOTS=['GPTBot','OAI-SearchBot','ChatGPT-User','ClaudeBot','Claude-User','Claude-SearchBot','PerplexityBot','Perplexity-User','Google-Extended','Applebot-Extended','Bingbot','CCBot','Bytespider','Amazonbot','meta-externalagent','DuckAssistBot','cohere-ai','MistralAI-User']
rb='# Texture Correct: all crawlers, including AI search and assistant crawlers, are welcome.\n'
rb+=''.join('User-agent: %s\nAllow: /\n\n'%b for b in BOTS)
rb+='User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n'%SITE
open(os.path.join(ROOT,'robots.txt'),'w').write(rb)
def txt(h):
    h=re.sub(r'<(script|style)[^>]*>.*?</\1>','',h,flags=re.S)
    h=re.sub(r'</(p|li|h1|h2|h3|ul|ol|div|figure)>','\n',h);h=re.sub(r'<h[23][^>]*>','\n## ',h);h=re.sub(r'<li[^>]*>','- ',h)
    h=re.sub(r'<[^>]+>','',h);h=_h.unescape(h)
    return re.sub(r'\n{3,}','\n\n',re.sub(r'[ \t]+',' ',h)).strip()
L='# Texture Correct\n\n> Texture Correct is a free tool that runs in your browser and adds realistic surface texture to selected areas of AI-generated images (ChatGPT and others). It fixes surfaces that come out too smooth, or covered in scribbly, swirly artificial grain, without regenerating the picture. Images are never uploaded. It is not affiliated with OpenAI.\n\n'
L+='## Key facts\n\n- Free, no account, no watermark. Works in any modern browser; nothing is uploaded.\n- Only the area you select is changed. Overall brightness of the selection is preserved.\n- Materials with presets: concrete, drywall, plaster, wood, brick, stone, asphalt, carpet, water damage.\n- Goal: realistic AI images with real control over them. Today it fixes surface texture on selected areas; sampling textures from your own photo, editable per-selection layers and optional AI inpainting are planned.\n- Regenerating in an image generator usually gives a different version of the same pattern and can change the rest of the image.\n\n'
L+='## Main pages\n\n- [Texture Correct tool](%s/app): the free in-browser tool.\n- [Home](%s/): overview, before and after examples and FAQ.\n- [Why AI images look too smooth](%s/why-ai-images-look-too-smooth): the cause and the fix.\n- [Fix textures by material](%s/materials): index of material guides.\n- [Blog](%s/blog): longer guides.\n\n'%((SITE,)*5)
L+='## Material guides\n\n'+''.join('- [%s](%s/%s): %s\n'%(h1,SITE,pa,d) for pa,h1,d,_ in PAGES if pa.startswith('fix-ai-'))
L+='\n## Blog posts\n\n'+''.join('- [%s](%s/%s): %s\n'%(h1,SITE,pa,d) for pa,h1,d,_ in PAGES if pa.startswith('blog/'))
L+='\n## Optional\n\n- [Full text of all guides](%s/llms-full.txt)\n- [Sitemap](%s/sitemap.xml)\n'%(SITE,SITE)
open(os.path.join(ROOT,'llms.txt'),'w').write(L)
F='# Texture Correct: full text of guides\n\nSource: %s . Updated %s. Texture Correct is a free, browser-only tool that adds realistic texture to selected areas of AI-generated images.\n\n'%(SITE,TODAY)
for pa,h1,d,b in PAGES:
    F+='---\n\n# %s\nURL: %s/%s\n\n%s\n\n'%(h1,SITE,pa,txt(b))
open(os.path.join(ROOT,'llms-full.txt'),'w').write(F)
