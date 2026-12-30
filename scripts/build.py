#!/usr/bin/env python3
"""Build the Sci-Chameleon site from data/stories.json.

Writes:
  public/index.html                  homepage (from templates/index.html)
  public/stories/<slug>/index.html   one page per story
  public/stories/<slug>/card.png     summary card / link-preview image (needs --cards)
  public/sitemap.xml, public/robots.txt

Usage:  python3 scripts/build.py            (pages only)
        python3 scripts/build.py --cards    (pages and summary-card images; needs Playwright + Chrome)
"""
import html, json, os, re, sys, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://sci-chameleon.com'
E = lambda t: html.escape(str(t), quote=True)

stories = json.load(open(os.path.join(ROOT, 'data/stories.json')))
tpl = open(os.path.join(ROOT, 'templates/index.html')).read()

def label(x):
    return {'Published online': 'Published ', 'Journal issue month': 'Issue: '}.get(x['dateType'], 'News date: ')

def link(u, t):
    return f'<a href="{E(u)}" target="_blank" rel="noopener">{E(t)}</a>'

# ---------- homepage ----------
def card(x):
    return (f'<article class="story"><div class="story-top" aria-hidden="true">{E(x["visual"])}</div><div class="story-body">'
            f'<span class="topic">{E(x["topic"])}</span><p class="meta">{label(x)}{E(x["date"])} · <span class="jn">{E(x["journal"])}</span></p>'
            f'<h3><a class="title-link" href="/stories/{x["slug"]}/">{E(x["title"])}</a></h3><div class="meta inst">{E(x["institution"])}</div>'
            f'<p>{E(x["summary"])}</p><a class="read" href="/stories/{x["slug"]}/">Read the research story</a></div></article>')

def feature(x):
    return (f'<div class="feature-visual" aria-hidden="true"><div class="visual-text">{E(x["visual"])}<small>{E(x["topic"])} · research spotlight</small></div></div>'
            f'<div class="feature-content"><span class="topic">Featured research · {E(x["topic"])}</span>'
            f'<p class="meta">{"Published " if x["dateType"]=="Published online" else ""}{E(x["date"])} · <span class="jn">{E(x["journal"])}</span></p>'
            f'<h2>{E(x["title"])}</h2><p>{E(x["summary"])}</p><a class="button" href="/stories/{x["slug"]}/">Read the research story</a></div>')

feat = next((x for x in stories if x.get('featured')), stories[0])
home = (tpl.replace('<!--FEATURE-->', feature(feat))
           .replace('<!--CARDS-->', ''.join(card(x) for x in stories))
           .replace('<!--EDITION-->', 'Latest story · ' + E(stories[0]['date']))
           .replace('/*STORIES*/[]', json.dumps([{k: x[k] for k in ('id','slug','topic','visual','date','dateType','journal','title','institution','summary')} for x in stories], ensure_ascii=False).replace('</', '<\\/')))
open(os.path.join(ROOT, 'public/index.html'), 'w').write(home)

# ---------- shared pieces for story pages ----------
head_css = tpl[tpl.index('<style>'):tpl.index('</style>') + 8]
favicon = re.search(r'<link rel="icon"[^>]*>', tpl).group(0)
header = tpl[tpl.index('<header>'):tpl.index('</header>') + 9]
header = header.replace('href="#home"', 'href="/"').replace('href="#', 'href="/#')
footer = tpl[tpl.index('<footer>'):tpl.index('</footer>') + 9]

article_css = '''<style>
.article{max-width:780px;margin:0 auto;padding:34px 0 60px}
.crumbs{font-size:15px;margin:0 0 6px}.crumbs a{color:var(--gold-deep)}
.article h1{font-size:clamp(34px,5.6vw,52px);line-height:1.18;letter-spacing:0;margin:12px 0 14px}
.standfirst{font-size:20px;line-height:1.5;color:var(--muted);margin:0 0 6px}
.article h2{font-size:clamp(24px,3.6vw,30px);margin:32px 0 10px}
.article p{line-height:1.7}
.summary-card{margin:34px 0 0}.summary-card img{width:100%;height:auto;border:1px solid var(--line);display:block}
.summary-card figcaption{font-size:14px;color:var(--muted);margin-top:8px}
.copy-status{font-size:14px;color:var(--muted);min-height:20px}
</style>'''

def story_page(x):
    url = f'{SITE}/stories/{x["slug"]}/'
    img = f'{SITE}/stories/{x["slug"]}/card.png'
    u = urllib.parse.quote(url, safe='')
    t = urllib.parse.quote(f'{x["title"]} | Sci-Chameleon', safe='')
    title = f'{x["title"]} | Sci-Chameleon'
    doi = f'https://doi.org/{x["doi"]}'
    ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": x['title'], "description": x['summary'],
          "image": [img], "datePublished": x['posted'], "url": url, "mainEntityOfPage": url,
          "author": {"@type": "Organization", "name": "Sci-Chameleon", "url": SITE},
          "publisher": {"@type": "Organization", "name": "Sci-Chameleon", "url": SITE},
          "about": x['topic'],
          "citation": {"@type": "ScholarlyArticle", "identifier": x['doi'], "url": doi, "isPartOf": {"@type": "Periodical", "name": x['journal']}}}
    meta = (f'<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(title)}</title>'
            f'<meta name="description" content="{E(x["summary"])}"><link rel="canonical" href="{url}">'
            f'<meta property="og:type" content="article"><meta property="og:site_name" content="Sci-Chameleon">'
            f'<meta property="og:title" content="{E(x["title"])}"><meta property="og:description" content="{E(x["summary"])}">'
            f'<meta property="og:url" content="{url}"><meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#fff2c4">{favicon}'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>')

    b = f'<p class="crumbs"><a href="/">← Latest research</a></p><span class="topic">{E(x["topic"])}</span>'
    b += f'<h1>{E(x["title"])}</h1><p class="standfirst">{E(x["summary"])}</p>'
    inst = ' · '.join(link(i['url'], i['name']) for i in x['institutions'])
    b += (f'<div class="paper-box"><div class="paper-line"><b>{E(x["journal"])}</b> · {E(x["dateType"])}: {E(x["date"])}</div>'
          f'<div class="paper-line">DOI: {link(doi, x["doi"])}</div><div class="paper-line"><b>Institutions:</b> {inst}</div>'
          f'<a class="button" href="{doi}" target="_blank" rel="noopener">Read the original publication</a></div>')
    b += f'<h2>What did the researchers find?</h2><p>{E(x["finding"])}</p><h2>Why is this idea clever?</h2><p>{E(x["clever"])}</p><h2>What could it mean for everyday life?</h2><p>{E(x["everyday"])}</p>'
    lab = x.get('lab')
    b += f'<section class="lab-box{"" if lab else " nolab"}"><div class="eyebrow">{"Meet the lab" if lab else "The team"}</div>'
    if lab:
        b += f'<h4>{E(lab["name"])}</h4><p class="meta">{E(lab["role"])}</p><p>{E(lab["expertise"])}</p><p>{link(lab["url"], lab.get("urlLabel") or "Visit the lab page →")}</p>'
    elif x.get('team'):
        b += f'<p>{E(x["team"])}</p>'
    fl = 'Co-first authors:' if ' and ' in x['first'] else 'First author:'
    b += f'<p class="first"><b>{fl}</b> {E(x["first"])}{", " + E(x["firstRole"]) if x.get("firstRole") else ""}</p></section>'
    if x.get('press'):
        b += '<h2>In the press</h2><ul class="press">' + ''.join(f'<li>{link(p["url"], p["outlet"])}</li>' for p in x['press']) + '</ul>'
    if x.get('support'):
        b += f'<h2>Funding &amp; support</h2><p>{E(x["support"])}</p>'
    socials = [('LinkedIn', f'https://www.linkedin.com/sharing/share-offsite/?url={u}', 'M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM9 9h3.8v1.7h.05c.53-1 1.83-2.05 3.77-2.05 4.03 0 4.78 2.65 4.78 6.1V21h-4v-5.5c0-1.3-.02-3-1.83-3-1.84 0-2.12 1.43-2.12 2.9V21H9z'),
               ('Facebook', f'https://www.facebook.com/sharer/sharer.php?u={u}', 'M14 8h3V4h-3c-2.8 0-4.5 1.8-4.5 4.6V11H7v4h2.5v9h4v-9h3l.5-4h-3.5V8.8c0-.5.4-.8 1-.8z'),
               ('X', f'https://x.com/intent/post?text={t}&url={u}', 'M17.8 3h3.2l-7 8 8.2 10h-6.4l-5-6.2L5 21H1.8l7.5-8.6L1.4 3H8l4.5 5.7zm-1.1 16.2h1.8L7.4 4.7H5.5z'),
               ('WhatsApp', f'https://wa.me/?text={t}%20{u}', 'M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.6 0-3.1-.4-4.4-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2s.2-1.1.1-1.2-.2-.2-.4-.3z')]
    soc = ''.join(f'<a class="soc" href="{E(h)}" target="_blank" rel="noopener" aria-label="Share on {n}" title="Share on {n}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg></a>' for n, h, d in socials)
    src = x.get('source')
    srcbtn = f'<a class="button secondary" href="{E(src)}" target="_blank" rel="noopener">Research news source</a>' if src and src != doi else ''
    b += f'<div class="actions">{srcbtn}<button class="button secondary" id="copy">Copy story link</button><div class="social"><span>Share</span>{soc}</div></div><p class="copy-status" id="copystatus" aria-live="polite"></p>'
    b += (f'<figure class="summary-card"><img src="card.png" width="1200" height="630" loading="lazy" alt="Summary card: {E(x["title"])}. {E(x["institutions"][0]["name"])}, {E(x["journal"])}, {E(x["date"])}.">'
          f'<figcaption>Summary card. Free to share with a link to this page.</figcaption></figure>')
    script = f'''<script>document.getElementById('copy').onclick=async()=>{{const s=document.getElementById('copystatus');try{{await navigator.clipboard.writeText('{url}');s.textContent='Story link copied.'}}catch(e){{s.textContent='Link: {url}'}}}}</script>'''
    return f'<!doctype html><html lang="en"><head>{meta}{head_css}{article_css}</head><body>{header}<main><article class="article">{b}</article></main>{footer}{script}</body></html>'

for x in stories:
    d = os.path.join(ROOT, 'public/stories', x['slug'])
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w').write(story_page(x))

# ---------- sitemap and robots ----------
urls = [(f'{SITE}/', stories[0]['posted']), (f'{SITE}/policies/', '2026-12-30')] + [(f'{SITE}/stories/{x["slug"]}/', x['posted']) for x in stories]
open(os.path.join(ROOT, 'public/sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc><lastmod>{m}</lastmod></url>\n' for u, m in urls) + '</urlset>\n')
open(os.path.join(ROOT, 'public/robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')

# ---------- summary-card images ----------
if '--cards' in sys.argv:
    import asyncio
    from playwright.async_api import async_playwright
    logo = re.search(r'<a class="brand" href="#home">(.*?)</a>', tpl, re.S).group(1)
    logo_css = ''.join(re.findall(r'\.c[sn](?:,\.cn)?\{[^}]*\}', tpl))
    def card_html(x):
        inst = x['institutions'][0]['name']
        return f'''<!doctype html><html><head><meta charset="utf-8"><style>{logo_css}
body{{margin:0}}.c{{width:1200px;height:630px;box-sizing:border-box;background:#fffdf5;position:relative;overflow:hidden;font-family:Georgia,'Liberation Serif',serif;color:#292a25;padding:64px 80px 56px;display:flex;flex-direction:column}}
.c::before{{content:"";position:absolute;inset:0 0 auto 0;height:14px;background:#d5ad47}}
.rings{{position:absolute;right:-160px;bottom:-200px;width:620px;height:620px;border-radius:50%;background:repeating-radial-gradient(circle,transparent 0 26px,#d5ad4733 27px 29px,transparent 30px 52px)}}
.logo{{font-weight:bold;font-size:44px;letter-spacing:-1px;line-height:1}}.logo .mark{{color:#785b16}}.sr{{display:none}}
.eyebrow{{margin-top:54px;font:bold 22px Arial,'Liberation Sans',sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#785b16}}
h1{{font-weight:400;font-size:62px;line-height:1.08;margin:18px 0 0;max-width:960px;position:relative}}
.foot{{margin-top:auto;display:flex;justify-content:space-between;align-items:end;font:24px Arial,'Liberation Sans',sans-serif;color:#5c5a50;position:relative}}
.foot b{{color:#292a25}}</style></head><body><div class="c"><div class="rings"></div><div class="logo">{logo}</div>
<div class="eyebrow">{E(x["topic"])} · {E(inst)}</div><h1>{E(x["title"])}</h1>
<div class="foot"><div><b>{E(x["journal"])}</b><br>{label(x)}{E(x["date"])}</div><div><b>sci-chameleon.com</b></div></div></div></body></html>'''
    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
            pg = await b.new_page(viewport={'width': 1200, 'height': 630})
            for x in stories:
                await pg.set_content(card_html(x))
                await pg.screenshot(path=os.path.join(ROOT, 'public/stories', x['slug'], 'card.png'))
            await b.close()
    asyncio.run(run())

print(f'Built homepage and {len(stories)} story pages' + (' with summary cards' if '--cards' in sys.argv else ''))
