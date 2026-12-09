"""Extract SEO/GEO signals from saved HTML files. Usage: python -I extract.py <dir> <name> [<name>...]"""
import sys, re, json, html, os
from html.parser import HTMLParser

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title=None; self.in_title=False
        self.metas=[]; self.links=[]; self.heads=[]; self.cur_head=None
        self.imgs=[]; self.anchors=[]; self.cur_a=None
        self.jsonld=[]; self.in_jsonld=False; self.scripts=0; self.ext_scripts=[]
        self.lang=None; self.text=[]; self.skip=0; self.nodes=0; self.times=[]
        self.styles_inline=0; self.stylesheets=0; self.iframes=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs); self.nodes+=1
        if tag=='html': self.lang=a.get('lang')
        elif tag=='title': self.in_title=True
        elif tag=='meta': self.metas.append(a)
        elif tag=='link': self.links.append(a)
        elif tag in ('h1','h2','h3','h4'): self.cur_head=[tag,'']
        elif tag=='img': self.imgs.append(a)
        elif tag=='a': self.cur_a=[a.get('href',''),'',a.get('rel','')]
        elif tag=='time': self.times.append(a)
        elif tag=='iframe': self.iframes.append(a.get('src',''))
        elif tag=='script':
            self.scripts+=1
            if a.get('type')=='application/ld+json': self.in_jsonld=True; self.jsonld.append('')
            elif a.get('src'): self.ext_scripts.append(a['src'])
            self.skip+=1
        elif tag=='style': self.styles_inline+=1; self.skip+=1
        elif tag in ('nav','header','footer','noscript'): self.skip+=1
    def handle_endtag(self, tag):
        if tag=='title': self.in_title=False
        elif tag in ('h1','h2','h3','h4') and self.cur_head: self.heads.append((self.cur_head[0], ' '.join(self.cur_head[1].split()))); self.cur_head=None
        elif tag=='a' and self.cur_a: self.anchors.append((self.cur_a[0],' '.join(self.cur_a[1].split()),self.cur_a[2])); self.cur_a=None
        elif tag=='script': self.in_jsonld=False; self.skip=max(0,self.skip-1)
        elif tag in ('style','nav','header','footer','noscript'): self.skip=max(0,self.skip-1)
    def handle_data(self, d):
        if self.in_title: self.title=(self.title or '')+d
        if self.in_jsonld: self.jsonld[-1]+=d
        if self.cur_head: self.cur_head[1]+=d
        if self.cur_a: self.cur_a[1]+=d
        if self.skip==0 and not self.in_title: self.text.append(d)

def meta(p, name=None, prop=None):
    for m in p.metas:
        if name and m.get('name','').lower()==name: return m.get('content')
        if prop and m.get('property','').lower()==prop: return m.get('content')
    return None

def types(obj, out):
    if isinstance(obj, dict):
        if '@type' in obj: out.append(obj['@type'] if isinstance(obj['@type'],str) else '/'.join(obj['@type']))
        for v in obj.values(): types(v,out)
    elif isinstance(obj, list):
        for v in obj: types(v,out)

d=sys.argv[1]
for name in sys.argv[2:]:
    path=os.path.join(d,name+'.html')
    raw=open(path,encoding='utf-8',errors='replace').read()
    p=P(); p.feed(raw)
    title=(p.title or '').strip()
    desc=meta(p,'description'); robots=meta(p,'robots')
    canon=[l.get('href') for l in p.links if l.get('rel') and 'canonical' in (l.get('rel') if isinstance(l.get('rel'),str) else ' '.join(l.get('rel')))]
    og={k:meta(p,prop=k) for k in ('og:title','og:description','og:image','og:type','og:url','og:locale')}
    tw={k:meta(p,k) for k in ('twitter:card','twitter:title','twitter:description','twitter:image')}
    hreflang=[l for l in p.links if l.get('hreflang')]
    words=' '.join(' '.join(p.text).split())
    wc=len(words.split())
    imgs_noalt=[i.get('src') or i.get('data-src') for i in p.imgs if not (i.get('alt') or '').strip()]
    lazy=sum(1 for i in p.imgs if i.get('loading')=='lazy')
    fmts={}
    for i in p.imgs:
        s=(i.get('src') or i.get('data-src') or '').split('?')[0].lower()
        ext=s.rsplit('.',1)[-1] if '.' in s[-6:] else '?'
        fmts[ext]=fmts.get(ext,0)+1
    host='viviragradecidos.org'
    internal=[a for a in p.anchors if a[0].startswith('/') or host in a[0]]
    external=[a for a in p.anchors if a[0].startswith('http') and host not in a[0]]
    ext_domains=sorted({re.sub(r'^https?://([^/]+).*',r'\1',a[0]) for a in external})
    generic=[a for a in internal if a[1].lower() in ('leer más','leer mas','ver más','ver mas','click aquí','aquí','aqui','más','mas','read more','ver todo','ver')]
    ld=[]; ld_err=[]
    for s in p.jsonld:
        try:
            o=json.loads(s); t=[]; types(o,t); ld.append(t)
        except Exception as e: ld_err.append(str(e)[:80])
    script_domains=sorted({re.sub(r'^(https?:)?//([^/]+).*',r'\2',s) for s in p.ext_scripts if s.startswith(('http','//'))})
    dates=re.findall(r'"(datePublished|dateModified|article:published_time|article:modified_time)"\s*:\s*"([^"]+)"', raw)
    dates+= [(m.get('property'),m.get('content')) for m in p.metas if (m.get('property') or '').startswith('article:')]
    gen=meta(p,'generator')
    gens=[m.get('content') for m in p.metas if m.get('name')=='generator']
    print('='*100); print(name, '|', path, '| bytes', len(raw.encode('utf-8')))
    print('lang:', p.lang, '| generator:', gens)
    print('TITLE (%d):'%len(title), title)
    print('DESC (%s):'%(len(desc) if desc else 'none'), desc)
    print('ROBOTS meta:', robots, '| canonical:', canon, '| hreflang:', len(hreflang))
    print('OG:', og); print('TW:', tw)
    print('H1 (%d):'%sum(1 for h in p.heads if h[0]=='h1'), [h[1] for h in p.heads if h[0]=='h1'])
    print('H2 (%d):'%sum(1 for h in p.heads if h[0]=='h2'), [h[1] for h in p.heads if h[0]=='h2'][:25])
    print('H3 (%d):'%sum(1 for h in p.heads if h[0]=='h3'), [h[1] for h in p.heads if h[0]=='h3'][:12])
    print('WORDS (body, sin nav/header/footer):', wc)
    print('IMGS:', len(p.imgs), '| sin alt:', len(imgs_noalt), '| lazy:', lazy, '| formatos:', fmts)
    if imgs_noalt: print('   sin alt (muestra):', imgs_noalt[:6])
    print('LINKS internos:', len(internal), '| externos:', len(external), '| dominios ext:', ext_domains[:20])
    print('   anchors genéricos:', len(generic), [a[1] for a in generic][:5])
    print('JSON-LD bloques:', len(p.jsonld), '| tipos:', ld, '| errores parse:', ld_err)
    print('DATES:', dates[:8], '| <time>:', [t.get('datetime') for t in p.times][:4])
    print('SCRIPTS:', p.scripts, '| externos:', len(p.ext_scripts), '| dominios:', script_domains)
    print('IFRAMES:', [i[:80] for i in p.iframes][:6])
    print('NODES(aprox tags):', p.nodes, '| inline <style>:', p.styles_inline, '| stylesheets:', sum(1 for l in p.links if 'stylesheet' in str(l.get('rel'))))
    print('viewport:', meta(p,'viewport'))
    print('TEXT start:', words[:600])
