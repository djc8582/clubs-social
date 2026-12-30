"""Reads the open projects from the public pages of clubsapp.org (no sign-in, no key) into data/projects.json.
Contact details are removed before anything is kept: nobody's name, handle, mail, phone or link is stored."""
import concurrent.futures as cf, datetime as dt, html, json, os, re, sys, time, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'data', 'projects.json')
SITE = 'https://clubsapp.org'; KEEP_DAYS = 75; GENERIC = 'Check out this project on Clubs'          # what a page says when it could not load its own title
TOPICS = 'new-york brooklyn bushwick manhattan queens los-angeles acting film short-film theater theatre comedy improv sketch music band jazz voice-acting voiceover screenwriting directing animation photography dance'.split()


def get(p):
    q = urllib.request.Request(SITE + p, headers={'User-Agent': 'clubs-social (our own site)'})
    with urllib.request.urlopen(q, timeout=30) as r: return r.read().decode('utf8', 'replace')


def text(h): return re.sub(r'[ \t]+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<br\s*/?>|</p>', '\n', h)))).strip()


def clean(s):
    s = re.sub(r'https?://\S+|www\.\S+', '', s); s = re.sub(r'\S+@\S+\.\S+', '', s); s = re.sub(r'(?<!\w)@[\w.]+', '', s)
    return re.sub(r'\+?\d[\d\s().-]{8,}\d', '', s)


def page(code):
    try: h = get('/p/' + code)
    except Exception as e: return None
    t = re.search(r'<h1 class="pp-title">(.*?)</h1>', h, re.S)
    if not t: return None                                       # closed or private
    f = {text(a).lower(): b for a, b in re.findall(r'<dt[^>]*>(.*?)</dt>\s*<dd>(.*?)</dd>', h, re.S)}
    d = re.search(r'<section class="pp-about">.*?</h2>(.*?)</section>', h, re.S); when = re.search(r'datetime="([^"]+)"', f.get('posted', '')); im = re.search(r'<div class="pp-media"><img src="([^"]+)"', h)
    return dict(id=code, title=clean(text(t[1])), place=text(f.get('where', '')), format=text(f.get('format', '')), tags=[text(x) for x in re.findall(r'<a[^>]*>(.*?)</a>', f.get('looking for', ''))],
                posted=(when[1][:10] if when else ''), about=clean(text(d[1]))[:900] if d else '', cover=html.unescape(im[1]) if im else '')


def gone(code):
    """True only when the site answers and the project is closed. When the site does not answer nobody knows, so False."""
    import urllib.error
    try: h = get('/p/%s?r=%d' % (code, int(time.time())))
    except urllib.error.HTTPError as e: return e.code in (404, 410)
    except Exception: return False
    return 'pp-title' not in h and len(h) > 500


def main():
    codes, names = [], {}
    for p in ['/sitemap-projects.xml', '/sitemap-projects'] + ['/find/' + t for t in TOPICS]:
        try: h = get(p)  # a missing page is skipped
        except Exception as e: print(p, type(e).__name__, getattr(e, 'code', '')); continue
        c = re.findall(r'/p/([A-Za-z0-9]{4,16})\b', h); print(p, len(c)); codes += c
        for a, b in re.findall(r'href="/p/([A-Za-z0-9]+)"><span class="t">(.*?)</span>', h, re.S): names[a] = clean(text(b))
    codes = list(dict.fromkeys(codes)); print('projects listed', len(codes)); old = (dt.date.today() - dt.timedelta(days=KEEP_DAYS)).isoformat()
    with cf.ThreadPoolExecutor(3) as ex: got = [x for x in ex.map(page, codes[:700]) if x]
    try: before = json.load(open(OUT))['rows']
    except (OSError, ValueError, KeyError): before = []
    miss = [x for x in before if x['id'] not in {y['id'] for y in got}]              # the site did not answer for these: they stay as they were, unless it says they closed
    with cf.ThreadPoolExecutor(3) as ex: shut = list(ex.map(lambda x: gone(x['id']), miss))
    print('did not answer', len(miss), 'closed', sum(shut)); got += [x for x, c in zip(miss, shut) if not c]
    rows = sorted([x for x in got if x['posted'] >= old], key=lambda x: x['posted'], reverse=True); print('read', len(got), 'recent', len(rows))
    for x in rows:
        if x['title'] == GENERIC and names.get(x['id'], GENERIC) != GENERIC: x['title'] = names[x['id']]
    for turn in range(3):
        bad = [x for x in rows if x['title'] == GENERIC]; print('without a title', len(bad))
        if not bad: break
        time.sleep(20)
        for x in bad:
            try: h = get('/p/%s?r=%d%d' % (x['id'], turn, int(time.time())))
            except Exception: continue
            t = re.search(r'<h1 class="pp-title">(.*?)</h1>', h, re.S)
            if t: x['title'] = clean(text(t[1]))
            time.sleep(.4)
    old_ = {x['id']: x for x in before}; rows = [old_.get(x['id'], x) if x['title'] == GENERIC else x for x in rows]      # a page that came without its title keeps the last good reading
    rows = [x for x in rows if x['title'] != GENERIC]
    if len(rows) < 10: sys.exit('too few projects came back: keeping the last list')
    os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(dict(read=dt.datetime.utcnow().isoformat()[:16], rows=rows), open(OUT, 'w'), indent=0, ensure_ascii=False)


if __name__ == '__main__': main()
