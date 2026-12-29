#!/usr/bin/env python3
"""Draw a Clubs carousel: python render.py example.json out/
Needs: pip install playwright pillow, and Chrome (or: playwright install chromium).
Text markup: _italic_  *bold*  \\n = line break. Photos are paths relative to the JSON file.
The numbers below were measured against live @clubs.create slides (about 1px average error).
Change them only after comparing with a live post."""
import html, io, json, pathlib, re, sys
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent
F, A = (ROOT / 'fonts').as_uri(), (ROOT / 'assets').as_uri()
CSS = '''@font-face{font-family:F;src:url(%F/fraunces-latin-full-normal.woff2);font-weight:100 900}
@font-face{font-family:F;font-style:italic;src:url(%F/fraunces-latin-full-italic.woff2);font-weight:100 900}
@font-face{font-family:A;src:url(%F/archivo-latin-standard-normal.woff2);font-weight:100 900;font-stretch:62% 125%}
@font-face{font-family:P;src:url(%F/playfair-display-latin-wght-normal.woff2);font-weight:400 900}
/* H is a STAND-IN for the cover headline font. Replace it when Nick names the real one. */
@font-face{font-family:H;src:url(%F/noto-serif-display.woff2);font-weight:100 900;font-stretch:62% 100%}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#fff;color:#111;-webkit-font-smoothing:antialiased}
.abs{position:absolute}.k{font:700 21.5px/1 A;font-stretch:125%;letter-spacing:.265em;text-transform:uppercase;white-space:pre}
.t{font-family:F;font-variation-settings:"opsz" 36,"SOFT" 0,"WONK" 0;letter-spacing:-.02em;font-weight:450}
.intro{font-size:56px;line-height:63.2px;left:64.5px;width:886px}.line{font-size:58.4px;line-height:66.4px;left:63px;width:884px;color:#fff;font-weight:400;letter-spacing:-.009em}
.body{font-size:41px;line-height:48.5px;left:75.5px;width:908px;letter-spacing:-.019em;font-weight:420}.body p{margin-bottom:50.4px}.body b{font-weight:700;font-size:40.3px;letter-spacing:-.009em}
.logo{display:flex;align-items:center;gap:12px;font:400 42px/1 P;letter-spacing:-.045em}.logo img{height:38px;width:171px}
.h{left:58px;top:836px;width:925px;color:#fff;font:600 104px/101.5px H;font-stretch:87%;letter-spacing:-.035em;text-shadow:0 2px 7px rgba(0,0,0,.45)}
/* covers say just the word Clubs, no clover, like the live posts */
.w{right:82px;top:62px;color:#fff;font:530 59px/1 H;font-stretch:87%;letter-spacing:-.025em;text-shadow:0 1px 5px rgba(0,0,0,.35)}'''.replace('%F', F)

def rich(s):
    s = html.escape(s, quote=False)
    return re.sub(r'_(.+?)_', r'<i>\1</i>', re.sub(r'\*(.+?)\*', r'<b>\1</b>', s)).replace('\n', '<br>')
LOGO = f'<img src="{A}/clubs-caps-black.png">'
def UP(d): return max(0, d['text'].count('\n') - 3) * 101          # a fifth line pushes the headline up
def slide(d, base):
    t, k = d['type'], html.escape(d.get('kicker', '')); ph = (base / d['photo']).resolve().as_uri() if d.get('photo') else ''
    if t == 'cover': b = f'''<div class=abs style="inset:0;background:#000 url({ph}) center/cover"></div><div class=abs style="inset:0;background:linear-gradient(180deg,rgba(0,0,0,.25) 0,rgba(0,0,0,0) 18%,rgba(0,0,0,0) 42%,rgba(8,8,12,.72) 63%,rgba(8,8,12,.95) 100%)"></div><div class="abs w">Clubs</div><div class="abs k" style="left:61px;top:{777 - UP(d)}px;letter-spacing:8.6px;color:#fff">{k}</div><div class="abs h" style="width:{960 if chr(10) in d["text"] else 925}px;top:{836 - UP(d)}px">{rich(d['text'])}</div>'''
    elif t == 'intro': b = f'''<div class="abs k" style="left:71px;top:75px">{k}</div><div class=abs style="left:73px;top:125px;width:934px;height:2px;background:#111"></div><div class="abs t intro" style="top:{d.get('top', 398)}px">{rich(d['text'])}</div><div class="abs logo" style="left:77px;top:1233px">{LOGO}</div><div class="abs k" style="right:103px;top:1246px;letter-spacing:.14em;font-size:20px">Swipe</div><svg class=abs style="left:981px;top:1248px" width=17 height=16 viewBox="0 0 17 16"><path d="M0 8h14M8.5 2.5 14.5 8l-6 5.5" fill=none stroke=#111 stroke-width=2.6 /></svg>'''
    elif t == 'photo': b = f'''<div class=abs style="inset:0;background:#141414"></div><div class=abs style="left:0;top:0;width:1080px;height:698px;background:url({ph}) center/cover"></div><div class="abs k" style="left:71px;top:786px;letter-spacing:9.75px;color:#fff">{k}</div><div class="abs t line" style="top:911px">{rich(d['text'])}</div>'''
    elif t == 'body': b = f'''<div class="abs logo" style="left:457px;top:74px">{LOGO}</div><div class="abs t body" style="top:{d.get('top', 396)}px">{''.join('<p>' + rich(x) + '</p>' for x in d['paras'])}</div>'''
    else: sys.exit(f'unknown slide type: {t}')
    return f'<!doctype html><meta charset=utf8><style>{CSS}</style><body>{b}'
# what every past post does: measured on the finished slide, so nothing that looks off can be queued
CHECK = '''d=>{const o=[],q=s=>document.querySelector(s),rows=e=>{const r=document.createRange();r.selectNodeContents(e);const m={};for(const c of r.getClientRects()){const k=Math.round((c.top+c.bottom)/2/14);const y=Object.keys(m).find(z=>Math.abs(z-k)<3)??k;m[y]=m[y]||[9e3,0];m[y][0]=Math.min(m[y][0],c.left);m[y][1]=Math.max(m[y][1],c.right)}return Object.values(m)};
const h=q('.h');if(h){const r=rows(h),w=r.map(x=>x[1]-x[0]);if(r.length<3||r.length>4)o.push('headline has '+r.length+' lines, ours have 3 or 4');if(Math.max(...r.map(x=>x[1]))>1022)o.push('headline is too wide');if(w[w.length-1]<170)o.push('one short word is alone on the last headline line');if(parseFloat(getComputedStyle(h).fontSize)!=104)o.push('headline size changed')}
const t=q('.intro,.line');if(t&&rows(t).length>(t.classList.contains('line')?4:7))o.push('too much text');for(const e of document.querySelectorAll('.t,.k,.logo,.w')){const b=e.getBoundingClientRect();if(b.right>1050||b.left<40)o.push('text leaves the margins')}
const b=q('.body');if(b&&!q('.logo img').naturalWidth)o.push('the logo is missing');return o}'''
def main(spec, out):
    bad = []
    spec, out = pathlib.Path(spec).resolve(), pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); slides = json.loads(spec.read_text())['slides']; tmp = (out / '_slide.html').resolve()
    with sync_playwright() as p:
        try: br = p.chromium.launch(channel='chrome')
        except Exception: br = p.chromium.launch()
        pg = br.new_page(viewport=dict(width=1080, height=1350))
        for i, d in enumerate(slides, 1):
            f = out / f'slide_{i:02d}.jpg'
            if d['type'] == 'fixed': Image.open(ROOT / 'assets' / d['file']).convert('RGB').save(f, quality=95); continue
            tmp.write_text(slide(d, spec.parent), encoding='utf8'); pg.goto(tmp.as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200)
            low = pg.evaluate("()=>Math.max(...[...document.querySelectorAll('.t,.h')].map(e=>e.getBoundingClientRect().bottom),0)")
            for w in pg.evaluate(CHECK, d): bad.append('slide %d: %s' % (i, w))
            if low > (1205 if d['type'] == 'intro' else 1290): bad.append(f'slide {i}: text runs too low ({low:.0f}px)')
            Image.open(io.BytesIO(pg.screenshot())).convert('RGB').save(f, quality=95)
        br.close()
    tmp.unlink(missing_ok=True); print(len(slides), 'slides in', out)
    if [d['type'] for d in slides[-2:]] != ['fixed', 'fixed'] or slides[0]['type'] != 'cover' or slides[1]['type'] != 'intro': bad.append('the slides are not in the usual order')
    for b in bad: print('NOT LIKE OUR POSTS', b)
    if bad: sys.exit(3)
if __name__ == '__main__': main(*sys.argv[1:3])
