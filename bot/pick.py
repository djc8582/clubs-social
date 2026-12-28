"""Chooses 3 to 5 open projects for one topic from data/projects.json. Strict on purpose: when in doubt a project is left out.
    python bot/pick.py            shows what every topic would give today"""
import datetime as dt, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRESH, REST = 45, 4                                    # days: how old a post may be, and how long a used project rests
ROLE = [('Lead actor', r'lead (actor|actress|role)|(actor|actress)\w* for (the )?lead|\blead\b(?=[^.]{0,20}(actor|cast))'), ('Voice actors', r'voice[- ]?(over )?(actor|actress|artist|talent)s?|voiceover (artist|talent|actor)s?'),
        ('Actors', r'\bactors?\b|\bactress(es)?\b|\bperformers?\b|\bcast members?\b'), ('Comedians', r'\bcomedians?\b|\bcomics?\b'), ('Writers', r'\bwriters?\b|\bscreenwriters?\b|\bco-?writers?\b'), ('Directors', r'\bdirectors?\b(?! of photo)'),
        ('DPs', r'\bdps?\b|cinematographers?|directors? of photography'), ('Camera operator', r'camera (operator|person|man)'), ('Videographers', r'videographers?'), ('Editors', r'\b(video |film )?editors?\b'), ('Sound', r'sound (person|recordist|mixer|designer|engineer|op)\w*|\baudio engineer'),
        ('Filmmakers', r'\bfilm-?makers?\b'), ('Crew', r'\bcrew\b'), ('Stylist', r'\bstylists?\b'), ('Makeup artist', r'make-?up artists?|\bmua\b'), ('Composer', r'\bcomposers?\b'), ('Producers', r'\bproducers?\b'),
        ('Drummer', r'\bdrummers?\b|\bdrums\b'), ('Bassist', r'\bbassists?\b|\bbass\b'), ('Guitarist', r'\bguitarists?\b|\bguitar\b'), ('Keys', r'\bkeys\b|\bkeyboard(ist)?\b|\bpianists?\b'), ('Singers', r'\bsingers?\b|\bvocalists?\b'), ('Rappers', r'\brappers?\b'),
        ('Musicians', r'\bmusicians?\b'), ('Dancers', r'\bdancers?\b'), ('Animators', r'\banimators?\b'), ('Models', r'\bmodels\b'), ('Photographers', r'\bphotographers?\b')]
ACT = {'Lead actor', 'Voice actors', 'Actors', 'Comedians'}; FILM = ACT | {'Writers', 'Directors', 'DPs', 'Camera operator', 'Videographers', 'Editors', 'Sound', 'Filmmakers', 'Crew', 'Composer', 'Animators', 'Producers', 'Makeup artist', 'Stylist'}
MUSIC = {'Drummer', 'Bassist', 'Guitarist', 'Keys', 'Singers', 'Rappers', 'Musicians', 'Producers', 'Composer'}
NEED = r'looking for|seeking|\bneed(ed|s|ing)?\b|\bwanted\b|\biso\b|in search of|\bcast(ing)?\b|audition|recruit|welcome|ideal for|perfect for|great for|open to|calling all|join (us|me|a|as|if|the|our)|hiring|submit'
SELF = (r"\bi(?:'|’)?m (?:an? )?(?:\w+ ){0,3}(?:actor|actress|model|singer|editor|videographer|photographer|filmmaker|dancer|writer|musician|composer|producer)\b(?!.{0,280}(?:looking for (?!work|people to collab|roles|projects|jobs)|seeking|\bneed|wanted|producing|building|form a band))|\bamateur actor|looking to (?:support|act|get into|gain|build my|break into)|interested in acting|passion for acting|"
        r"i can (?:shoot|edit|act|sing)|let me (?:shoot|edit)|available for|for hire|book me|my (?:services|rates|reel|headshot)|hire me|i(?:'|’)?m open to|big dreams|looking for (?:any |more |some )?(?:work|jobs?|gigs?|roles|opportunit|acting|modeling|projects to)|want to act|experience acting|eager to")
JUNK = (r'hook-?up|\bfwb\b|benefits|\bsex|\bnude|\bsingle\b.{0,12}(?:haha|and ready)|onlyfans|escort|dating|test post|^test$|\bcrypto|\bforex|meet ?up|matcha|networking|workshop|\bclass(?:es)?\b|course|tutor|newsletter|discord|content creators?\b.{0,30}\bclubs\b|clubs is|close quarters|ticket|18\+ only|merry christmas|follow (?:me|us|my)|subscribe|link in bio|owner[- ]operator|looking to connect with')
CRAFT = r'film|short|band|series|comed|sketch|music|video|jam|play|read|anthology|musical|project|scene|script|album|podcast|animation|audition|movie|theat|show|skit|call|casting|crew'
MON = 'jan feb mar apr may jun jul aug sep oct nov dec'.split()
NYC = r'\bnyc\b|new york(?! state)|brooklyn|manhattan|queens|\bbronx\b|bushwick|harlem|\bnyu\b|staten island|\b1(?:00|12|04)\d\d\b'
T = lambda head, short, place, want, need, photo, say, tags: dict(head=head, short=short, place=place, want=want, need=need, photo=photo, say=say, tags=tags)
TOPICS = {
    'nyc-casting': T(['{n} NYC', 'casting calls', 'open right now'], '{n} NYC casting calls', 'nyc', ACT, r'film|short|scene|comedy|sketch|skit|play|theat|series|musical|acting|act |actor', ['stage', 'actor'], '{N} New York casting calls', '#nyccasting #castingcall #nycactors #shortfilm'),
    'nyc-film': T(['{n} NYC', 'film projects', 'that need people'], '{n} NYC film projects', 'nyc', FILM - ACT, r'film|movie|cinema|music video|documentary|sketch|series', ['camera', 'set'], '{N} New York film projects', '#nycfilm #filmcrew #indiefilm #shortfilm'),
    'nyc-music': T(['{n} NYC', 'music projects', 'to join now'], '{n} NYC music projects', 'nyc', MUSIC, r'band|music|song|jam|album|record|rap|jazz|beat|r&b|orchestra|drum|gig', ['band', 'studio'], '{N} New York music projects', '#nycmusicians #joinaband #nycmusic #musicians'),
    'online-acting': T(['{n} acting projects', 'you can join', 'from home'], '{n} online acting projects', 'online', ACT, r'film|act|voice|script|scene|read|play|comedy|sketch|series|audio|drama', ['desk', 'actor'], '{N} acting projects you can do from home', '#actors #onlineacting #voiceacting #castingcall'),
    'online-film': T(['{n} film projects', 'you can join', 'from home'], '{n} online film projects', 'online', FILM - ACT, r'film|movie|cinema|documentary|script|screenplay|animation|sketch|series', ['desk', 'camera'], '{N} film projects you can join from home', '#filmmakers #screenwriter #indiefilm #shortfilm'),
    'online-music': T(['{n} music projects', 'you can join', 'from home'], '{n} online music projects', 'online', MUSIC, r'band|music|song|jam|album|record|rap|jazz|beat|r&b|score|track', ['studio', 'desk'], '{N} music projects you can join from home', '#musicians #songwriters #musicproducer #collab'),
    'la-casting': T(['{n} LA projects', 'looking for', 'people now'], '{n} LA projects', 'la', ACT | FILM | MUSIC, r'.', ['set', 'stage'], '{N} projects in L.A.', '#losangeles #lacasting #lafilm #indiefilm'),
}


def has(rx, s): return re.search(rx, s, re.I | re.S) is not None


def where(x):
    if x['format'].lower().startswith('online') or x['place'].lower() in ('anywhere', 'online', 'internet', 'remote', ''): return 'online'
    if has(NYC, x['place']): return 'nyc'
    if has(r'los angeles|\bla\b|hollywood|burbank', x['place']): return 'la'
    return ''


def past(x, today):
    """True when the post talks about a shoot or deadline that has gone by."""
    s = (x['title'] + ' ' + x['about']).lower(); post = dt.date.fromisoformat(x['posted']); got = []
    for m, d in re.findall(r'\b(' + '|'.join(MON) + r')[a-z]*\.? (\d{1,2})(?:st|nd|rd|th)?\b', s):
        try:
            c = dt.date(post.year, MON.index(m) + 1, int(d)); got.append(c if c >= post - dt.timedelta(20) else c.replace(year=post.year + 1))
        except ValueError: pass
    for m, d in re.findall(r'\b(1[0-2]|0?[1-9])/(3[01]|[12]\d|0?[1-9])\b', s):
        try: c = dt.date(post.year, int(m), int(d)); got.append(c if c >= post - dt.timedelta(20) else c.replace(year=post.year + 1))
        except ValueError: pass
    if got: return max(got) < today
    for m in re.findall(r'(?:in|early|mid|late|this|end of|shoot\w*|film\w*)[- ](' + '|'.join(MON) + r')[a-z]*\b', s):
        n = MON.index(m) + 1; y = post.year + (n < post.month - 1)
        if (y, n) < (today.year, today.month): return True
    if has(r'\b(this|next) (week|weekend)\b|\btomorrow\b|\btonight\b', s) and (today - post).days > 9: return True
    if has(r'\bhalloween\b|\bthanksgiving\b|\bchristmas\b', s) and (today - post).days > 12: return True
    return False


def roles(x, want):
    """Who the post asks for, in the order that suits the topic. Sentences that ask, then the 'Looking for' tags."""
    ask = ' '.join(s for s in re.split(r'(?<=[.!?\n])\s+', x['title'] + '. ' + x['about']) if has(NEED, s)); tags = ' , '.join(x['tags']); out = []
    for name, rx in ROLE:
        if has(rx, ask) or has(rx, tags): out.append(name)
    if 'Lead actor' in out and 'Actors' in out: out.remove('Actors')
    if 'Voice actors' in out and 'Actors' in out and not has(r'(?<!voice )(?<!voice-)\bactors?\b', ask): out.remove('Actors')
    if 'Musicians' in out and len(set(out) & MUSIC) > 2: out.remove('Musicians')
    return [r for r in out if r in want] + [r for r in out if r not in want]


def title(s):
    s = re.sub(r'[^\w\s&\'’".,:!?()/#+–—-]', '', s); s = re.sub(r'\s+', ' ', s).strip(' -–—:.,!')
    s = re.sub(r'^(iso( of)?|casting( call)?|looking for|wanted|seeking)\s*[:!–—-]?\s+', '', s, flags=re.I) if len(s) > 20 else s
    m = re.match(r'(?:short film|film|project|feature)\s*[:–—-]\s*(.{4,})$', s, re.I); s = m[1] if m else s
    s = re.sub(r'\s*\((?:short|nyc|remote|online|short film)\)$', '', s, flags=re.I)
    s = re.sub(r'\b(Nyc|Dp|R&b|Nyu|La|Bts|Ugc|Sfx)\b', lambda m: m[1].upper(), re.sub(r"(?<=['’])S\b", 's', s.title())) if s.isupper() and len(s) > 6 else s
    return s[:1].upper() + s[1:]


def place(x):
    w = where(x)
    if w == 'online': return 'Online'
    if w == 'nyc': return 'Brooklyn' if has('brooklyn|bushwick', x['place']) else 'Queens' if has('queens', x['place']) else 'New York'
    return 'Los Angeles' if w == 'la' else x['place'][:24]


def ok(x, t, today):
    s = x['title'] + ' . ' + x['about']
    if where(x) != t['place'] or not 0 <= (today - dt.date.fromisoformat(x['posted'])).days <= FRESH: return 'place or age'
    if has(JUNK, s): return 'junk'
    if has(SELF, s): return 'offers themselves'
    if len(x['about']) < 45 or not has(NEED, s): return 'vague'
    if past(x, today): return 'date has passed'
    if not has(t['need'], s + ' ' + ' '.join(x['tags'])): return 'other subject'
    n = title(x['title'])
    if not 5 <= len(n) <= 42 or len(n.split()) < 2 or has(r"\b(i|i'm|im|me|my|test)\b|\d\d ?- ?\d\d", n): return 'title'
    w = n.split()                                          # two capitalised words that the post never explains are a person's name
    if len(w) == 2 and all(k[:1].isupper() for k in w) and not has(CRAFT, n) and not any(has(r'\b' + re.escape(k), x['about']) for k in w): return 'title is a name'
    if not set(roles(x, t['want'])) & t['want']: return 'roles'
    return ''


def pick(topic, used=None, today=None, skip=(), n=5):
    """used: {id: last day used}. -> list of items ready for the templates (fewer than 3: the topic has to wait)."""
    t = TOPICS[topic]; today = today or dt.date.today(); used = used or {}; out, seen = [], []
    rows = json.load(open(os.path.join(ROOT, 'data', 'projects.json')))['rows']
    for x in rows:
        if x['id'] in skip or ok(x, t, today): continue
        if x['id'] in used and (today - dt.date.fromisoformat(used[x['id']])).days < REST: continue
        n_ = title(x['title'])
        k_ = set(re.findall(r'\w{3,}', n_.lower())) or {n_.lower()}
        if any(k_ <= z or z <= k_ for z in seen): continue                   # the same thing posted twice
        seen.append(k_); r = roles(x, t['want'])[:3]
        out.append(dict(id=x['id'], title=n_, roles=r, needs=', '.join([r[0]] + [k if k in ('DPs',) else k.lower() for k in r[1:]]), place=place(x), format=x['format'], posted=x['posted'], cover=x['cover'], rest=used.get(x['id'], '')))
    out.sort(key=lambda i: i['posted'], reverse=True); out.sort(key=lambda i: i['rest'])                     # never used first, then newest
    return out[:n]


if __name__ == '__main__':
    d = json.load(open(os.path.join(ROOT, 'data', 'projects.json')))['rows']; today = dt.date.today()
    for k, t in TOPICS.items():
        print('==', k)
        for i in pick(k, n=20): print('  ', i['posted'][5:], i['id'], '|', i['title'], '|', i['needs'], '|', i['place'], i['format'])
        if '-v' in sys.argv:
            for x in d:
                w = ok(x, t, today)
                if w and w != 'place or age': print('      no:', w, '|', x['title'][:44], '|', x['about'][:110].replace('\n', ' '))
