#!/usr/bin/env python3
"""Builds the website (separate real pages) from content.json. Run automatically by GitHub."""
import json, re, os, shutil, datetime
from html import escape as E
from urllib.parse import quote

T = json.load(open('templates.json', encoding='utf-8'))
C = json.load(open('content.json', encoding='utf-8'))
S, H, A = C.get('settings', {}), C.get('hero', {}), C.get('about', {})
P, V, B = C.get('projects', []), C.get('services', []), C.get('posts', [])
BASE = (S.get('site_url') or 'https://makeitwithsteve.com.ng').rstrip('/')
WA = re.sub(r'\D', '', str(S.get('whatsapp', '')))
EM = S.get('email', '')
NAME = 'Make It With Steve'
OUT = '_site'

def img(p): return '/' + quote(str(p).lstrip('/'), safe='/') if p else ''
def ok(u): return bool(re.match(r'https?://', str(u or ''), re.I))
def slug(t): return re.sub(r'^-+|-+$', '', re.sub(r'[^a-z0-9]+', '-', str(t or '').lower()))
def fm(t): return re.sub(r'\*\*(.+?)\*\*', r'<b style="color:var(--ink)">\1</b>', E(t))
def plain(t): return re.sub(r'\*\*|\[([^\]]+)\]\([^)]*\)', lambda m: m.group(1) or '', str(t or ''))
def fm2(t):
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', E(t))
    return re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
def md(t):
    out = []
    for b in re.split(r'\n{2,}', str(t or '')):
        b = b.strip()
        if not b: continue
        if b.startswith('## '): out.append('<h2>' + fm2(b[3:]) + '</h2>')
        elif re.match(r'[-*]\s', b): out.append('<ul>' + ''.join('<li>' + fm2(re.sub(r'^[-*]\s*', '', l)) + '</li>' for l in b.split('\n')) + '</ul>')
        else: out.append('<p>' + fm2(b).replace('\n', '<br>') + '</p>')
    return ''.join(out)
def trim(t, n=155):
    t = re.sub(r'\s+', ' ', plain(re.sub(r'^##\s*', '', str(t or ''), flags=re.M))).strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip(',;:.') + '…'
def iso(d):
    try: return datetime.datetime.strptime(str(d).strip(), '%b %d, %Y').strftime('%Y-%m-%d')
    except Exception: return None

def inner(h, i, val): return re.sub(r'(<(\w+)[^>]*\bid="%s"[^>]*>).*?(</\2>)' % i, lambda m: m.group(1) + val + m.group(3), h, count=1, flags=re.S)
def attr(h, i, name, val):
    def f(m):
        tag = m.group(0)
        if re.search(r'\s%s="' % name, tag): return re.sub(r'(\s%s=")[^"]*"' % name, lambda x: x.group(1) + val + '"', tag)
        return tag[:-1] + ' %s="%s">' % (name, val)
    return re.sub(r'<\w+[^>]*\bid="%s"[^>]*>' % i, f, h, count=1)

ROUTES = {'home': '/', 'about': '/about/', 'projects': '/projects/', 'services': '/services/', 'blog': '/blog/', 'contact': '/contact/', 'start': '/start/'}
def links(h): return re.sub(r'href="#(home|about|projects|services|blog|contact|start)"', lambda m: 'href="%s"' % ROUTES[m.group(1)], h)

def th(p): return '<div class="th" style="background-image:url(\'%s\')"></div>' % E(img(p['image'])) if p.get('image') else '<div class="th food">%s</div>' % E(p.get('tagline') or p.get('title'))
def pin(p): return '<div class="in"><h3>%s</h3><small>%s</small></div>' % (E(p.get('title')), E(p.get('kind')))
def post_url(p): return '/blog/%s/' % (p.get('slug') or slug(p.get('title')))

def socials():
    h = ''
    for k, ic, nm in [('x', 'X', 'X'), ('instagram', 'IG', 'Instagram'), ('facebook', 'f', 'Facebook'), ('tiktok', 'TT', 'TikTok'), ('linkedin', 'in', 'LinkedIn'), ('youtube', '▶', 'YouTube')]:
        if ok(S.get(k)): h += '<a href="%s" target="_blank" rel="noopener" aria-label="%s">%s</a>' % (E(S[k]), nm, ic)
    if WA: h += '<a href="https://wa.me/%s" target="_blank" rel="noopener" aria-label="WhatsApp">W</a>' % WA
    if EM: h += '<a href="mailto:%s" aria-label="Email">@</a>' % E(EM)
    return h
SAME = [S[k] for k in ['x', 'instagram', 'facebook', 'tiktok', 'linkedin', 'youtube'] if ok(S.get(k))]

def chrome(active):
    hd = links(T['header']).replace('<a class="on" ', '<a ')
    hd = hd.replace('<a href="%s">' % ROUTES[active], '<a class="on" href="%s">' % ROUTES[active], 1) if active in ROUTES else hd
    return hd, inner(links(T['footer']), 'soc', socials())

def view(name):
    h = T['views'][name]
    if name == 'home':
        h = inner(h, 'hb', '● ' + E(H.get('badge', '')))
        h = inner(h, 'ht', '%s <b>%s</b> %s' % (E(H.get('title_start')), E(H.get('title_accent')), E(H.get('title_end'))))
        h = inner(h, 'hi', E(H.get('intro', '')))
        h = attr(h, 'himg', 'src', E(img(H.get('image'))))
        h = attr(h, 'pimg', 'src', E(img(S.get('photo'))))
        h = inner(h, 'ha', fm(A.get('short', '')))
        h = inner(h, 'hp', ''.join('<a class="card rv" href="/projects/">%s%s</a>' % (th(p), pin(p)) for p in P[:3]))
        h = inner(h, 'hs', ''.join('<div class="card rv"><span class="ic">%s</span><h3>%s</h3><p class="mut" style="font-size:13px">%s</p></div>' % (E(s.get('icon')), E(s.get('title')), E(s.get('description'))) for s in V))
    elif name == 'about':
        h = inner(h, 'ab1', fm(A.get('short', ''))); h = inner(h, 'ab2', fm(A.get('more', '')))
        h = attr(h, 'pimg2', 'src', E(img(S.get('photo'))))
    elif name == 'projects':
        h = inner(h, 'pp', ''.join(('<a class="card rv" href="%s" target="_blank" rel="noopener">' % E(p['url']) if ok(p.get('url')) else '<div class="card rv">') + th(p) + pin(p) + ('</a>' if ok(p.get('url')) else '</div>') for p in P))
    elif name == 'services':
        h = inner(h, 'sp', ''.join('<div class="card pad rv"><span class="ic">%s</span><h3>%s</h3><p class="mut">%s</p>%s<ul>%s</ul><a class="more" href="#contact">Get a quote →</a></div>' % (E(s.get('icon')), E(s.get('title')), E(s.get('description')), ('<p style="margin-top:8px"><b>%s</b></p>' % E(s['price'])) if s.get('price') else '', ''.join('<li>%s</li>' % E(f) for f in s.get('features', []))) for s in V))
    elif name == 'blog':
        h = inner(h, 'bp', ''.join(('<a class="card art rv" href="%s">' % post_url(p) if p.get('body') else '<div class="card art rv">') + '<div class="th"%s></div><div class="in"><h3 style="font-size:15px">%s</h3><small>📅 %s</small></div>' % (' style="background-image:url(\'%s\')"' % E(img(p['image'])) if p.get('image') else '', E(p.get('title')), E(p.get('date'))) + ('</a>' if p.get('body') else '</div>') for p in B))
    elif name == 'contact':
        h = inner(h, 'em', E(EM)); h = inner(h, 'loc', E(S.get('location', '')))
        h = inner(h, 'sel', ''.join('<option>%s</option>' % E(s.get('title')) for s in V))
        h = attr(h, 'wa', 'href', 'https://wa.me/%s?text=%s' % (WA, quote('Hello Steve, I need a website for my business.'))) if WA else h
        h = attr(h, 'wa', 'target', '_blank'); h = attr(h, 'wa', 'rel', 'noopener')
    elif name == 'start':
        bu = (C.get('start') or {}).get('budgets') or ['Under ₦100,000', '₦100,000 – ₦250,000', '₦250,000 – ₦500,000', 'Above ₦500,000', 'Not sure yet']
        h = inner(h, 'bud', ''.join('<label><input type="radio" name="bu" value="%s"><span>%s</span></label>' % (E(b), E(b)) for b in bu))
    return links(h)

def page(path, active, title, desc, body, ld, image=None, typ='website', noindex=False):
    hd, ft = chrome(active)
    url = BASE + path
    im = BASE + (image or img(H.get('image')) or '/hero-mockup.jpg')
    head = ('<!DOCTYPE html><html lang="en-NG"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
        '<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">'
        '<meta name="robots" content="%s"><meta name="theme-color" content="#050B2E">'
        '<meta property="og:type" content="%s"><meta property="og:site_name" content="%s"><meta property="og:locale" content="en_NG">'
        '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:image" content="%s">'
        '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s"><meta name="twitter:image" content="%s">'
        '<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png"><link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">'
        '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">'
        '<link rel="stylesheet" href="/style.css"><noscript><style>.rv,.hgrid>div>*{opacity:1!important;transform:none!important}</style></noscript>'
        '<script type="application/ld+json">%s</script></head>') % (
        E(title), E(desc), url, 'noindex,follow' if noindex else 'index,follow,max-image-preview:large', typ, NAME,
        E(title), E(desc), url, im, E(title), E(desc), im, json.dumps(ld, ensure_ascii=False).replace('</', '<\\/'))
    html = head + '<body data-wa="%s" data-em="%s">%s<main>%s</main>%s<script src="/site.js" defer></script></body></html>' % (WA, E(EM), hd, body, ft)
    d = os.path.join(OUT, path.strip('/'))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(html)

BIZ = {'@type': 'ProfessionalService', '@id': BASE + '/#business', 'name': NAME, 'url': BASE + '/', 'image': BASE + img(H.get('image')),
       'description': plain(H.get('intro', '')), 'areaServed': {'@type': 'Country', 'name': 'Nigeria'}, 'priceRange': '₦₦',
       'founder': {'@type': 'Person', 'name': 'Steve', 'image': BASE + img(S.get('photo'))}}
if WA: BIZ['telephone'] = '+' + WA
if EM: BIZ['email'] = EM
if SAME: BIZ['sameAs'] = SAME
SITE = {'@type': 'WebSite', '@id': BASE + '/#website', 'url': BASE + '/', 'name': NAME, 'inLanguage': 'en-NG'}
def graph(*items): return {'@context': 'https://schema.org', '@graph': list(items)}
svc_names = ', '.join(s.get('title', '') for s in V)

urls = [('/', 1.0)]
page('/', 'home', 'Make It With Steve | Web Designer for Nigerian Businesses', trim(H.get('intro', '')) + ' Chat on WhatsApp for a free quote.', view('home'), graph(BIZ, SITE))
urls += [('/about/', .7)]
page('/about/', 'about', 'About Steve | Web Designer for Nigerian Businesses', trim(A.get('short', '')), view('about'),
     graph(SITE, {'@type': 'AboutPage', 'url': BASE + '/about/', 'about': {'@id': BASE + '/#business'}}), img(S.get('photo')))
urls += [('/services/', .9)]
page('/services/', 'services', 'Website Design Services in Nigeria | Make It With Steve', trim('Website design for Nigerian businesses: %s. Fast, mobile-friendly sites. Free quote on WhatsApp.' % svc_names), view('services'),
     graph(BIZ, {'@type': 'ItemList', 'name': 'Website services', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'Service', 'name': s.get('title'), 'description': s.get('description'), 'provider': {'@id': BASE + '/#business'}, 'areaServed': {'@type': 'Country', 'name': 'Nigeria'}}} for i, s in enumerate(V)]}))
urls += [('/projects/', .7)]
page('/projects/', 'projects', 'Website Projects | Make It With Steve', 'A look at recent websites designed by Steve for businesses in Nigeria.', view('projects'), graph(SITE))
urls += [('/blog/', .8)]
page('/blog/', 'blog', 'Blog | Website Tips for Nigerian Businesses', 'Simple tips to help Nigerian businesses grow online: websites, Google visibility, mobile design and more.', view('blog'), graph(SITE))
urls += [('/contact/', .8)]
page('/contact/', 'contact', 'Contact Steve | Get a Free Website Quote', 'Message Steve on WhatsApp or email to get a free quote for your business website in Nigeria.', view('contact'), graph(BIZ))
urls += [('/start/', .6)]
page('/start/', 'start', 'Start a Website Project | Make It With Steve', 'Answer a few quick questions about your business and send them to Steve on WhatsApp to start your website project.', view('start'), graph(SITE))

for p in B:
    if not p.get('body'): continue
    pth = post_url(p); u = BASE + pth
    h = view('post')
    h = inner(h, 'pd', E(p.get('date', ''))); h = inner(h, 'pt', E(p.get('title')))
    h = attr(h, 'pi', 'style', ("background-image:url('%s')" % E(img(p['image']))) if p.get('image') else 'display:none')
    h = inner(h, 'pbody', md(p['body']))
    h = attr(h, 'pwa', 'href', 'https://wa.me/%s?text=%s' % (WA, quote('Hello Steve, I read your article "%s" and I need a website for my business.' % p['title'])))
    h = attr(h, 'sw', 'href', 'https://wa.me/?text=' + quote('%s %s' % (p['title'], u)))
    art = {'@type': 'Article', 'headline': p['title'], 'author': {'@type': 'Person', 'name': 'Steve'}, 'publisher': {'@id': BASE + '/#business'},
           'mainEntityOfPage': u, 'inLanguage': 'en-NG'}
    if iso(p.get('date')): art['datePublished'] = iso(p['date']); art['dateModified'] = iso(p['date'])
    if p.get('image'): art['image'] = BASE + img(p['image'])
    page(pth, 'blog', p['title'] + ' | Make It With Steve', trim(p['body']), h, graph(art, BIZ), img(p.get('image')), 'article')
    urls.append((pth, .6))

# 404
page('/404-page/', 'home', 'Page not found | Make It With Steve', 'This page does not exist.', '<section><div class="wrap" style="text-align:center;padding:60px 0"><h1 style="color:var(--ink)">Page not found</h1><p class="mut" style="margin:12px 0 22px">The page you are looking for does not exist.</p><a class="btn b-blue" href="/">Go to the home page</a></div></section>', graph(SITE), noindex=True)
shutil.move(os.path.join(OUT, '404-page', 'index.html'), os.path.join(OUT, '404.html')); shutil.rmtree(os.path.join(OUT, '404-page'))

today = datetime.date.today().isoformat()
open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('<url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>\n' % (BASE + u, today, pr) for u, pr in urls) + '</urlset>\n')
open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % BASE)
open(os.path.join(OUT, 'llms.txt'), 'w').write('# %s\n\n> %s Based in Nigeria. Contact: WhatsApp +%s%s.\n\n## Pages\n- [Services](%s/services/): %s\n- [About](%s/about/): About Steve, the web designer\n- [Projects](%s/projects/): Recent website projects\n- [Blog](%s/blog/): Website tips for Nigerian businesses\n- [Contact](%s/contact/): Get a free quote\n\n## Articles\n%s' % (NAME, plain(H.get('intro', '')), WA, (', email ' + EM) if EM else '', BASE, svc_names, BASE, BASE, BASE, BASE, ''.join('- [%s](%s%s)\n' % (p['title'], BASE, post_url(p)) for p in B if p.get('body'))))

# static files
for f in os.listdir('.'):
    if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.svg', '.ico', '.gif', '.css', '.js')): shutil.copy(f, OUT)
if os.path.isdir('images'): shutil.copytree('images', os.path.join(OUT, 'images'), dirs_exist_ok=True)
open(os.path.join(OUT, '.nojekyll'), 'w').write('')
print('Built %d pages' % len(urls))
