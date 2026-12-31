"""One project post in the exact form of the past @clubs.create posts (compared with six of them on 2026-12-28).
build(fields) -> slides + caption. check(fields, source) -> what is wrong with the writing. write(project) -> fields, by OpenAI, from the project's own words only."""
import json, os, re, urllib.error, urllib.request
MODELS = ['gpt-6.2-sol', 'gpt-6.1-sol', 'gpt-5.4', 'gpt-4.1']                          # the first one the key can use
FIELDS = ['kicker', 'headline', 'intro', 'intro_italic', 'line_kicker', 'line', 'line_italic', 'project', 'looking', 'extra', 'location', 'own', 'lead', 'about', 'types', 'save', 'send', 'tags']


def build(f, search, ph):
    """ph: three photo numbers. search: the project's title on Clubs."""
    rows = ['The project: ' + f['project'], 'Looking for: ' + f['looking']] + list(f.get('extra') or []) + ['Location: ' + f['location']]
    slides = [dict(type='cover', kicker=f['kicker'], pexels=ph[0], text=f['headline'].rstrip('.') + '.'), dict(type='intro', kicker=f['kicker'], text='%s _%s_' % (f['intro'], f['intro_italic'])),
              dict(type='photo', kicker=f['line_kicker'], pexels=ph[1], text='%s _%s_' % (f['line'], f['line_italic'])), dict(type='body', paras=['\n'.join(rows), '*Full details are on the project page on Clubs.*']),
              dict(type='photo', kicker='How to join', pexels=ph[2], text='The project is live on Clubs. _It’s free to apply, on your phone or on the web._'),
              dict(type='body', paras=['On your phone: download Clubs, search “%s” and tap Apply.' % search, 'On the web: go to clubsapp.org and search the same name.', 'Have your own %s? You can post it on Clubs for free too.' % f['own'], '*Comment CREATE and we’ll DM you the link.*']),
              dict(type='fixed', file='fixed-follow.jpg'), dict(type='fixed', file='fixed-download.jpg')]
    t = f['types']; cap = ('%s. Here’s how to apply.\n\n%s Full details are on the project page.\n\nTo apply, search “%s” on Clubs. It’s free in the app or on the web at clubsapp.org.\n\n'
        'Clubs is a creative collaboration app where you post your %s, review everyone who swipes in, and build your team in one place. Posting your own project is free too.\n\n'
        'Comment CREATE and we’ll DM you the link to the project.\nSave this if %s.\nSend it to the friend who %s.\n\nLink in bio to post your first project.\n\n[%s]') % (f['lead'].rstrip('.'), f['about'], search, '%s, %s, %s or %s' % tuple(t), f['save'].rstrip('.'), f['send'].rstrip('.'), ', '.join(f['tags'] + ['gen z creatives', 'find collaborators', 'clubs app']))
    return slides, cap


def words(s): return set(re.findall(r'[a-z0-9]+', s.lower()))


def check(f, source=None, roles=None):
    """The rules every past post follows. source: the project's own text; nothing with a capital letter or a number may come from anywhere else."""
    bad = []; miss = [k for k in FIELDS if k != 'extra' and not f.get(k)]
    if miss: return ['missing ' + ', '.join(miss)]
    top = dict(kicker=15, headline=68, intro=170, intro_italic=80, line_kicker=14, line=75, line_italic=65, project=95, looking=80, location=40, own=24, lead=150, about=520, save=95, send=95)
    bad += ['%s is too long (%d, at most %d)' % (k, len(f[k]), n) for k, n in top.items() if len(f[k]) > n]
    if ' ' in f['kicker'].strip(): bad.append('kicker must be one word')
    if not 38 <= len(f['headline']): bad.append('headline is too short for four lines')
    if len(re.findall(r'\bSeeks\b', f['headline'])) != 1 or len(re.findall(r'\bseeks\b', f['lead'])) != 1: bad.append('headline needs one "Seeks", lead one "seeks"')
    if len(f['types']) != 4 or not 15 <= len(f['tags']) <= 26: bad.append('4 types, 15 to 26 tags')
    if not re.match(r'(you|your|you’ve|you’re)\b', f['save']): bad.append('save must start with you or your')
    if any(not f[k].rstrip().endswith(('.', '?', '!')) for k in ('intro', 'intro_italic', 'line', 'line_italic', 'about')): bad.append('intro, line and about are whole sentences')
    alls = json.dumps(f, ensure_ascii=False)
    if re.search(r'[—–]|https?:|@|#|\bunleash|\bdelve|\bpassionate|\bvibrant|\bjourney\b|\belevate\b|\bexciting', alls, re.I): bad.append('no dashes, links, handles, hashtags or ad words')
    if "'" in alls: bad.append('curly quotes only')
    if source is not None:
        ok = words(source) | words('NYC New York Brooklyn Manhattan LA Clubs DP DPs Remote Seeks CREATE Online I A An The It') ; txt = ' '.join([f[k] for k in ('intro', 'intro_italic', 'line', 'line_italic', 'project', 'looking', 'location', 'about')] + list(f.get('extra') or []))
        new = {w for w in re.findall(r'(?<![.!?:] )(?<!^)\b[A-Z][a-zA-Z]+|\d+', txt) if w.lower() not in ok and w.lower().rstrip('s') not in ok}
        if new: bad.append('not in the project’s own text: ' + ', '.join(sorted(new)))
        if re.search(r'\b(paid|unpaid|budget|deadline|award|festival|professional)\b', txt, re.I) and not re.search(r'\b(paid|unpaid|budget|deadline|award|festival|professional)\b', source, re.I): bad.append('pay, dates or prizes that the project never mentions')
    if roles and not any(words(r) & words(f['headline'] + ' ' + f['looking']) or words(r.rstrip('s')) & {w.rstrip('s') for w in words(f['headline'] + ' ' + f['looking'])} for r in roles): bad.append('must ask for ' + ', '.join(roles))
    return bad


EX = json.dumps(dict(kicker='Casting', headline='Short Film About Chance Meetings Seeks Writers, Actors and a Camera Op', intro='A short film exploring unexpected encounters in urban life is looking for writers, actors and a camera operator.', intro_italic='The project is fully remote.', line_kicker='The story', line='A short film about unexpected encounters in urban life.', line_italic='The kind that only happen in a city.',
    project='a short film exploring unexpected encounters in urban life', looking='writers, actors and a camera operator', extra=[], location='Remote', own='short film', lead='Short film about chance meetings seeks writers, actors and a camera operator', about='The project is a short film exploring unexpected encounters in urban life. The team is looking for writers, actors and a camera operator, and the project is fully remote.', types=['short film', 'series', 'album', 'play'],
    save='you’ve ever made up a whole backstory for a stranger on the train', send='somehow knows someone at every coffee shop', tags=['short film', 'indie film', 'casting call', 'actors', 'screenwriters', 'writers', 'camera operator', 'cinematographer', 'film crew', 'filmmakers', 'urban stories', 'city life', 'chance encounters', 'narrative film', 'storytelling', 'remote collaboration', 'student film', 'emerging actors']), ensure_ascii=False, indent=1)
RULES = '''You write Instagram carousel posts for Clubs, an app where people post creative projects. Write one for the project below, as JSON with exactly the keys of the example. The example is a real past post: match its voice, lengths and plainness.
- Only facts from the project's text. Never invent a plot, a date, pay, a name, a place, a genre or a role. If the text says little, say little. Never copy its "hey everyone" voice, contact details or typos.
- kicker: one word for who it asks for: Casting (any acting role), Crew, Writers, Musicians, Dancers, Photographers, Animators or Collaborators.
- headline: title case, 45 to 66 characters, "[city if it has one] [what it is] Seeks [who]", if there is room then a comma and a few concrete words. Put a real title in ‘single curly quotes’; a title that only describes the project is not a real title and is never quoted. Never use the same noun twice.
- intro + intro_italic: one or two sentences saying what it is and who it needs, then one short extra fact. line_kicker: "The story" or "The project". line + line_italic: two short sentences.
- project, looking: lower case, no full stop. extra: at most two lines like "The format: engaging and flexible", only when the text gives them. location: NYC, a city, or Remote.
- lead: like the headline as one sentence with "seeks". about: 2 or 3 plain sentences. types: 4 things people post on Clubs, the nearest first.
- save: finishes "Save this if", starts with you or your. send: finishes "Send it to the friend who". Both specific to the subject, dry and warm, never an ad.
- tags: 16 to 22 lower case search phrases. Curly quotes and apostrophes, no dashes, hashtags, handles or links.

EXAMPLE
'''


class NoWriter(RuntimeError): pass


GEMINI = ['gemini-3.8-flash', 'gemini-3.6-flash', 'gemini-3.5-flash-lite']


def ask(messages):
    """Looking at pictures goes to the cheap model, writing to the good one, and each stands in when the other is out of credit or down."""
    import time
    oa = ('https://api.openai.com/v1/chat/completions', 'OPENAI_API_KEY', MODELS); ge = ('https://generativelanguage.googleapis.com/v1beta/openai/chat/completions', 'GEMINI_API_KEY', GEMINI); pics = any(isinstance(m['content'], list) for m in messages); err = 'no key'
    for url, name, models in ((ge, oa) if pics else (oa, ge)):
        key = (os.environ.get(name) or '').strip()
        if not key or name in _dry: continue
        for m in models:
            for turn in range(3):
                q = urllib.request.Request(url, json.dumps(dict(model=m, messages=messages, response_format={'type': 'json_object'})).encode(), {'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
                try:
                    s = json.loads(urllib.request.urlopen(q, timeout=180).read())['choices'][0]['message']['content']; v = json.loads(re.sub(r'^\s*```(?:json)?|```\s*$', '', s)); return v[0] if isinstance(v, list) and v else v
                except urllib.error.HTTPError as e:
                    err = '%s %d %s' % (name[:6], e.code, re.sub(r'(sk-|AIza)\S+', '***', re.sub(r'\s+', ' ', e.read()[:260].decode('utf8', 'replace'))))
                    if e.code in (402, 429) and 'credit' in err: _dry.add(name); print('out of credit:', name); open('/tmp/dry', 'a').write(name + '\n')
                    elif e.code in (429, 500, 503): time.sleep(4 * (turn + 1)); continue
                except (OSError, ValueError, KeyError, IndexError, TypeError) as e: err = type(e).__name__
                break
            if name in _dry: break
    raise NoWriter(err)


_dry = set()


def write(x, title, place, roles):
    """-> fields that pass every check, or None when this project can't be written well."""
    src = 'Title on Clubs: %s\nPlace: %s (%s)\nTags: %s\nAsks for: %s\nText: %s' % (title, 'Remote' if place == 'Online' else place, x['format'], ', '.join(x['tags']), ', '.join(roles), re.sub(r'\S+@\S+|https?:\S+|@\w+', '', x['about'])); msg = [{'role': 'user', 'content': RULES + EX + '\n\nPROJECT\n' + src}]
    for i in range(4):
        f = ask(msg)
        f = json.loads(json.dumps(f, ensure_ascii=False).replace("'", '’')); bad = check(f, src, roles)
        if not bad: return f
        print('rewrite', title, '|', '; '.join(bad)); msg += [{'role': 'assistant', 'content': json.dumps(f, ensure_ascii=False)}, {'role': 'user', 'content': 'Fix only this and send the whole JSON again: ' + '; '.join(bad)}]
    return None
