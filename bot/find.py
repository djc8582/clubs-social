"""Asks Gemini (with Google Search) where real photos for a post can be found. It returns links for a person to open and choose from:
nothing is downloaded, nothing is put into a post. carousel/find.json = {"name": ["what is wanted", ...]}  -> `finds` branch, finds.json"""
import concurrent.futures as cf, json, os, re, sys, urllib.error, urllib.request
MODELS = ['gemini-3.8-flash', 'gemini-3.6-flash', 'gemini-3.5-flash-lite']
ASK = '''Search Google for real, existing photos for the cover of an Instagram post. Do not generate or describe imaginary images.
Wanted: %s
Rules: at least 1500 px on the short side, sharp, no watermark, no text on top, fills a tall 4:5 frame on its own with the main thing in the upper half. Prefer official press photos, studio stills, Getty or Wikimedia Commons pages. No fan art, no AI images.
Only list pages you really found in search. Give the 6 best as JSON and nothing else: [{"page": "https://...", "what": "what the photo shows", "owner": "who took or owns it", "free": "yes, no or unknown", "why": "why it works as a cover"}]'''
STOCK = '''Search Google for real, free stock photographs on pexels.com. Do not imagine any.
Wanted: %s
Rules: only photo pages whose address looks like https://www.pexels.com/photo/some-words-1234567/ that you really found in search. No AI pictures, no illustrations. Dramatic light, close up, one clear subject.
Give up to 10 as JSON and nothing else: [{"page": "https://www.pexels.com/photo/...", "what": "what the photo shows"}]'''


class NoFinder(RuntimeError): pass


def walk(x, texts, urls):
    if isinstance(x, dict):
        if isinstance(x.get('text'), str): texts.append(x['text'])
        if isinstance(x.get('url'), str): urls.append((x['url'], x.get('title') or ''))
        for v in x.values(): walk(v, texts, urls)
    elif isinstance(x, list):
        for v in x: walk(v, texts, urls)


def gemini(prompt, models=None, wait=240):
    """-> (text, [(url, title)] it really looked at)"""
    key = (os.environ.get('GEMINI_API_KEY') or '').strip(); err = ''
    for m in (models or MODELS) if key and 'gemini' not in _dry else []:
        q = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/interactions', json.dumps(dict(model=m, input=prompt, tools=[{'type': 'google_search'}])).encode(), {'x-goog-api-key': key, 'Content-Type': 'application/json'})
        try: r = json.loads(urllib.request.urlopen(q, timeout=wait).read())
        except urllib.error.HTTPError as e:
            e_ = 'Gemini %s %d %s' % (m, e.code, e.read()[:500].decode('utf8', 'replace').replace(key, '***').replace('\n', ' ')); print(e_); err += e_
            if e.code in (402, 429) and 'credit' in e_: _dry.add('gemini'); open('/tmp/dry', 'a').write('GEMINI_API_KEY\n'); break
            continue
        except OSError as e: err = type(e).__name__; continue
        t, u = [], []; walk(r, t, u); return '\n'.join(t), list(dict.fromkeys(u))
    return openai(prompt, wait, err)


_dry = set()


def openai(prompt, wait, err=''):
    """The same search done by OpenAI, for when Gemini is out of credit or down."""
    import post
    key = (os.environ.get('OPENAI_API_KEY') or '').strip()
    if not key: raise NoFinder(err or 'no key')
    tool = dict(type='web_search', **({'filters': {'allowed_domains': ['pexels.com']}} if 'pexels.com' in prompt else {}))
    for m in post.MODELS:
        q = urllib.request.Request('https://api.openai.com/v1/responses', json.dumps(dict(model=m, input=prompt, tools=[tool], include=['web_search_call.action.sources'], **({} if m.startswith('gpt-4') else {'reasoning': {'effort': 'low'}}))).encode(), {'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
        try: r = json.loads(urllib.request.urlopen(q, timeout=max(wait, 150)).read()).get('output')
        except urllib.error.HTTPError as e: err = 'OpenAI %s %d %s' % (m, e.code, re.sub(r'sk-\S+', '***', e.read()[:300].decode('utf8', 'replace').replace(key, '***').replace('\n', ' '))); print(err); continue
        except OSError as e: err = type(e).__name__; continue
        t, u = [], []; walk(r, t, u); return '\n'.join(t), list(dict.fromkeys(u))
    raise NoFinder(err)


def parse(text):
    for m in re.finditer(r'\[\s*\{.*?\}\s*\]', text, re.S):
        try: return [x for x in json.loads(m[0]) if str(x.get('page', '')).startswith('http')]
        except ValueError: pass
    return []


def alive(url):
    """Is there really a page? (chatbots invent links)"""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (clubs-social)'}), timeout=30) as r: return 'opens' if 'html' in (r.headers.get('Content-Type') or '') else 'not a page'
    except urllib.error.HTTPError as e: return 'dead' if e.code in (404, 410) else 'could not check (%d)' % e.code
    except (OSError, ValueError): return 'dead'


def find(want):
    text, seen = gemini(STOCK % want[6:] if want.startswith('stock:') else ASK % want); got = parse(text)
    with cf.ThreadPoolExecutor(6) as ex: st = list(ex.map(lambda x: alive(x['page']), got))
    return dict(want=want, options=[dict(x, check=c) for x, c in zip(got, st) if c not in ('dead', 'not a page')], searched=[u for u, _ in seen][:12], raw='' if got else text[:1500])


if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = {}
    for name, wants in json.load(open(os.path.join(root, 'carousel', 'find.json'))).items():
        try: out[name] = [find(w) for w in wants]
        except NoFinder as e: sys.exit('stopped: %s' % e)
        for f in out[name]: print('==', name, '|', f['want']); [print('  ', x['check'], '|', x['page'], '|', x.get('what', '')) for x in f['options']]
    os.makedirs('/tmp/finds', exist_ok=True); json.dump(out, open('/tmp/finds/finds.json', 'w'), indent=1, ensure_ascii=False)
