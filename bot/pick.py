"""Chooses 3 to 5 open projects for one topic from data/projects.json. Strict on purpose: when in doubt a project is left out.
    python bot/pick.py            shows what every topic would give today"""
import datetime as dt, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import worth
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRESH, REST, WIDE = 45, 4, 75                                    # days: how old a post may be, and how long a used project rests
ROLE = [('Lead actor', r'lead (actor|actress|role)|(actor|actress)\w* for (the )?lead|\blead\b(?=[^.]{0,20}(actor|cast))'), ('Voice actors', r'voice[- ]?(over )?(actor|actress|artist|talent)s?|voiceover (artist|talent|actor)s?'),
        ('Actors', r'\bactors?\b|\bactress(es)?\b|\bperformers?\b|\bcast members?\b'), ('Comedians', r'\bcomedians?\b|\bcomics?\b'), ('Writers', r'\bwriters?\b|\bscreenwriters?\b|\bco-?writers?\b'), ('Directors', r'\bdirectors?\b(?! of photo)'),
        ('DPs', r'\bdps?\b|cinematographers?|directors? of photography'), ('Camera operator', r'camera (operator|person|man)'), ('Videographers', r'videographers?'), ('Editors', r'\b(video |film )?editors?\b'), ('Sound', r'sound (person|recordist|mixer|designer|engineer|op)\w*|\baudio engineer'),
        ('Filmmakers', r'\bfilm-?makers?\b'), ('Crew', r'\bcrew\b'), ('Stylist', r'\bstylists?\b'), ('Makeup artist', r'make-?up artists?|\bmua\b'), ('Composer', r'\bcomposers?\b'), ('Producers', r'\bproducers?\b'),
        ('Drummer', r'\bdrummers?\b|\bdrums\b'), ('Bassist', r'\bbassists?\b|\bbass\b'), ('Guitarist', r'\bguitarists?\b|\bguitar\b'), ('Keys', r'\bkeys\b|\bkeyboard(ist)?\b|\bpianists?\b'), ('Singers', r'\bsingers?\b|\bvocalists?\b'), ('Rappers', r'\brappers?\b'),
        ('Musicians', r'\bmusicians?\b'), ('Dancers', r'\bdancers?\b'), ('Animators', r'\banimators?\b'), ('Models', r'\bmodels\b'), ('Photographers', r'\bphotographers?\b'), ('Collaborators', r'\bcollaborators?\b|\bcreatives\b|\bcreative minds\b|\bvisual artists\b')]
ACT = {'Lead actor', 'Voice actors', 'Actors', 'Comedians'}; FILM = ACT | {'Writers', 'Directors', 'DPs', 'Camera operator', 'Videographers', 'Editors', 'Sound', 'Filmmakers', 'Crew', 'Composer', 'Animators', 'Producers', 'Makeup artist', 'Stylist'}
MUSIC = {'Drummer', 'Bassist', 'Guitarist', 'Keys', 'Singers', 'Rappers', 'Musicians', 'Producers', 'Composer'}
NEED = r'looking for|seeking|\bneed(ed|s|ing)?\b|\bwanted\b|\biso\b|in search of|\bcast(ing)?\b|audition|recruit|welcome|ideal for|perfect for|great for|open to|calling all|join (us|me|a|as|if|the|our)|hiring|submit'
SELF = (r"looking to join|want(?:ing)? to join (?:a|an|your)\b|\bi(?:'|’)?m (?:an? )?(?:\w+ ){0,3}(?:actor|actress|model|singer|editor|videographer|photographer|filmmaker|dancer|writer|musician|composer|producer)\b(?!.{0,280}(?:looking for (?!work|people to collab|roles|projects|jobs)|seeking|\bneed|wanted|producing|building|form a band))|\bamateur actor|looking to (?:support|act|get into|gain|build my|break into)|interested in acting|passion for acting|"
        r"i can (?:shoot|edit|act|sing)|let me (?:shoot|edit)|available for|for hire|book me|my (?:services|rates|reel|headshot)|hire me|i(?:'|’)?m open to|big dreams|looking for (?:any |more |some )?(?:work|jobs?|gigs?|roles|opportunit|acting|modeling|projects to)|want to act|experience acting|eager to")
JUNK = (r'hook-?up|\bfwb\b|benefits|\bsex|\bnude|\bsingle\b.{0,12}(?:haha|and ready)|onlyfans|escort|dating|test post|^test$|\bcrypto|\bforex|meet ?up|matcha|networking|workshop|\bclass(?:es)?\b|course|tutor|newsletter|discord|content creators?\b.{0,30}\bclubs\b|clubs is|close quarters|ticket|18\+ only|merry christmas|follow (?:me|us|my)|subscribe|link in bio|owner[- ]operator|looking to connect with')
CRAFT = r'film|short|band|series|comed|sketch|music|video|jam|play|read|anthology|musical|project|scene|script|album|podcast|animation|audition|movie|theat|show|skit|call|casting|crew'
MON = 'jan feb mar apr may jun jul aug sep oct nov dec'.split()
NYC = r'\bnyc\b|new york(?! state)|brooklyn|manhattan|queens|\bbronx\b|bushwick|harlem|\bnyu\b|staten island|ney york|central park|42nd street|columbia univ|tisch|east village|chelsea|ditmas|astoria|tribeca|soho|\b1(?:00|12|04)\d\d\b'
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

# The wide groups: together they reach nearly every real project. They look at the title and tags, and are only strict about what must never be shown.
W = lambda head, short, place, need, photo, say, tags, **k: dict(T(head, short, place, None, need, photo, say, tags), wide=True, **k)
TOPICS.update({
    'nyc-photo': W(['{n} NYC', 'photo projects', 'to join now'], '{n} NYC photo projects', 'nyc', r'photo|portrait|model|fashion|headshot|zine', ['camera'], '{N} New York photo projects', '#nycphotographer #photography #nycmodels #photoshoot', by={'Photographers', 'Models'}),
    'photo': W(['{n} photo projects', 'you can join', 'from anywhere'], '{n} online photo projects', 'online', r'photo|portrait|fashion|headshot|zine', ['camera', 'desk'], '{N} photo projects you can join from anywhere', '#photography #photographers #photochallenge #streetphotography'),
    'comedy': W(['{n} comedy', 'projects that', 'need people'], '{n} comedy projects', 'any', r'comed|sketch|improv|skit|stand-?up|mockumentary|humou?r|satire', ['stage', 'actor'], '{N} comedy projects', '#comedy #sketchcomedy #improv #comedians'),
    'horror': W(['{n} horror and', 'sci-fi projects', 'to join'], '{n} horror and sci-fi projects', 'any', r'horror|thriller|spooky|vampire|mystery|slasher|urban myth|sci-?fi|fantasy|surreal', ['set', 'stage'], '{N} horror and sci-fi projects', '#horrorfilm #indiehorror #scifi #shortfilm'),
    'writers': W(['{n} projects', 'looking for', 'writers'], '{n} projects for writers', 'any', r'writ(?:er|ing)|script|screenplay|poet', ['desk'], '{N} projects for writers', '#writers #screenwriting #screenwriter #writingcommunity', by={'Writers'}),
    'docs': W(['{n} documentary', 'projects', 'to join'], '{n} documentary projects', 'any', r'documentar|interview|diary|archive', ['camera'], '{N} documentary projects', '#documentary #filmmakers #documentaryfilm #storytelling'),
    'music-video': W(['{n} music video', 'projects open', 'right now'], '{n} music video projects', 'any', r'music video|concert|visualizer', ['set', 'band'], '{N} music video projects', '#musicvideo #videographer #filmmakers #musicians'),
    'crew': W(['{n} projects', 'looking for', 'film crew'], '{n} film crew calls', 'any', r'\bdp\b|director of photo|cinematograph|\bcrew\b|gaffer|g&e|boom|videographer|camera', ['camera', 'set'], '{N} film crew calls', '#filmcrew #cinematographer #setlife #indiefilm', by={'DPs', 'Camera operator', 'Videographers', 'Crew', 'Sound'}),
    'post': W(['{n} projects for', 'editors and', 'sound people'], '{n} editing and sound projects', 'any', r'\bedit|sound|composer|scoring|score|foley|remix', ['desk', 'studio'], '{N} editing and sound projects', '#videoeditor #sounddesign #filmcomposer #postproduction', by={'Editors', 'Sound', 'Composer'}),
    'art': W(['{n} art and', 'animation projects', 'to join'], '{n} art and animation projects', 'any', r'animat|illustrat|graphic design|art direction|\bart\b|character design|stop motion|zine|collage', ['desk'], '{N} art and animation projects', '#animation #illustration #artists #collaboration', by={'Animators'}),
    'stage': W(['{n} theater and', 'dance projects', 'to join'], '{n} theater and dance projects', 'any', r'theat|musical|dance|choreograph|one-woman|monologue|drag|\bplay\b|performance', ['stage'], '{N} theater and dance projects', '#theater #dancers #theatre #performers', by={'Dancers'}),
    'weekend': W(['{n} projects', 'you can finish', 'in a weekend'], '{n} weekend projects', 'any', r'weekend|24-hour|48 hours|one-day|one-night|one-hour|single-day|sprint', ['camera', 'desk'], '{N} projects you can finish in a weekend', '#creativechallenge #filmmakers #photochallenge #weekendproject', by=set()),
    'series': W(['{n} web series', 'looking for', 'people'], '{n} web series', 'any', r'web ?series|series|episod|pilot', ['set', 'actor'], '{N} series looking for people', '#webseries #indiefilm #filmmakers #actors', short3='{n} web series now'),
    'films': W(['{n} short films', 'looking for', 'people'], '{n} short films', 'any', r'short film|feature|indie film|\bmovie\b|\bfilm\b', ['set', 'camera'], '{N} short films looking for people', '#shortfilm #indiefilm #filmmakers #castandcrew', short3='{n} short film projects', by=set()),
    'nyc-films': W(['{n} films', 'being made in', 'New York'], '{n} New York films', 'nyc', r'film|movie|cinema|documentar', ['set', 'camera'], '{N} films being made in New York', '#nycfilm #shortfilm #nycfilmmakers #indiefilm'),
    'music': W(['{n} music', 'projects to', 'join now'], '{n} music projects', 'any', r'\bband|\bmusic|song|singer|\bdj\b|\bjam\b|guitar|jazz|r&b', ['band', 'studio'], '{N} music projects', '#musicians #joinaband #songwriters #collab', by=MUSIC - {'Producers', 'Composer'}),
    'la': W(['{n} LA projects', 'looking for', 'people now'], '{n} LA projects', 'la', r'.', ['set', 'stage'], '{N} projects in L.A.', '#losangeles #lafilm #lacreatives #indiefilm', short3='{n} Los Angeles projects'),
    'usa': W(['{n} projects', 'outside New York', 'and LA'], '{n} projects across the US', 'us', r'.', ['set', 'camera'], '{N} projects outside New York and L.A.', '#indiefilm #creatives #filmmakers #collaboration'),
    'world': W(['{n} projects', 'around', 'the world'], '{n} projects around the world', 'world', r'.', ['camera', 'set'], '{N} projects around the world', '#filmmakers #photography #creatives #collaboration'),
    'nyc-mix': W(['{n} New York', 'projects to', 'join now'], '{n} New York projects', 'nyc', r'.', ['stage', 'camera'], '{N} New York projects', '#nyc #nyccreatives #nycartists #collaboration', mix=True),
    'online-mix': W(['{n} projects', 'you can join', 'from home'], '{n} online projects', 'online', r'.', ['desk'], '{N} projects you can join from home', '#creatives #remotecollab #collaboration #artists', mix=True, short3='{n} online creative projects'),
    'mix': W(['{n} projects', 'looking for', 'people'], '{n} creative projects', 'any', r'.', ['camera', 'desk', 'stage'], '{N} projects looking for people', '#creatives #collaboration #filmmakers #musicians', mix=True),
})
NEVER = r'hook-?up|\bfwb\b|with[- ]benefits|\bnudes?\b|onlyfans|escort|hot and nasty|post nut|single haha|ready to rumble|dating (?:app|partner)|\btest post|^test$|\bcrypto|\bforex|merry christmas|close quarters|sell your presets|affiliate|18\+ only'
US = {'Chicago': 'chicago', 'Miami': 'miami', 'Florida': r'florida|palm beach|tampa|orlando', 'Dallas': r'dallas|garland', 'Texas': r'texas|austin|houston|\btx\b', 'Atlanta': r'atlanta|georgia|\bga\b', 'Philadelphia': 'phil(?:adelphia|ly)', 'Boston': 'boston', 'Washington DC': r'washington d|\bdc\b', 'San Francisco': r'san francisco|bay area|oakland',
      'Portland': 'portland', 'Seattle': 'seattle', 'Las Vegas': 'vegas', 'Maryland': r'maryland|baltimore', 'Ohio': r'ohio|\boh\b|columbus|cleveland', 'Alabama': r'alabama|mobile county', 'New Jersey': r'new jersey|\bnj\b', 'Upstate New York': r'ellenville|buffalo|rochester|albany|hudson', 'California': r'california|inland empire|ojai|orange county|san diego|\bca\b', 'Detroit': 'detroit', 'Nashville': 'nashville', 'New Orleans': 'new orleans', 'Denver': 'denver'}
WORLD = {'London': 'london', 'Toronto': 'toronto', 'Sydney': 'sydney', 'Berlin': 'berlin', 'Amsterdam': 'amsterdam', 'Helsinki': 'helsinki', 'Cork': 'cork', 'Cairo': 'cairo', 'Dubai': 'dubai', 'Delhi': 'delhi', 'Mumbai': 'mumbai', 'Bangalore': 'bang[ae]l(?:ore|uru)', 'Bhubaneswar': 'bhubaneswar', 'Mexico City': r'mexico city|ciudad de m', 'Bogotá': 'bogot', 'Buenos Aires': 'buenos aires',
         'Paris': 'paris', 'Barcelona': 'barcelona', 'Madrid': 'madrid', 'Montreal': 'montreal', 'Vancouver': 'vancouver', 'Lagos': 'lagos', 'Tokyo': 'tokyo', 'Manchester': 'manchester', 'Dublin': 'dublin', 'Melbourne': 'melbourne', 'Manila': 'manila', 'Jakarta': 'jakarta'}


def has(rx, s): return re.search(rx, s, re.I | re.S) is not None


def where(x):
    if x['format'].lower().startswith('online') or x['place'].lower() in ('anywhere', 'online', 'internet', 'remote', ''): return 'online'
    ny = re.search(NYC, x['place'], re.I); la = re.search(r'los angeles|\bla\b|hollywood|burbank|dtla|venice ca|santa monica|la mirada|pasadena', x['place'], re.I)
    if ny and not (la and la.start() < ny.start()): return 'nyc'               # the place it names first
    if la: return 'la'
    return 'us' if city(x, US) else 'world' if city(x, WORLD) else ''


def city(x, names): return next((n for n, rx in names.items() if has(r'\b(?:' + rx + ')', x['place'])), '')


ONCE = r"""\b(?:one|single|1)[- ](?:day|night|evening|hour|afternoon|weekend)\b(?! shoot)|\b(?:24|48|72)[- ]?h(?:ou)?rs?\b|\b(?:in|over|for) (?:a|the|one) (?:day|weekend|night)\b|\b(?:quick,? fun|one|single) (?:\w+ )?session\b|\bweekend (?:\w+ ){0,2}(?:photo\w*|short|screenplay|film|group|exchange|challenge|swap|writing|jam|sprint|workshop|session)|\bspend (?:a|the) (?:day|night|evening|weekend)\b|\b(?:a|one) (?:night|evening|day) of\b|\bchallenge night\b|\bcasual day\b"""
AGAIN = r'\b(?:weekly|monthly|biweekly|recurring|ongoing|regularly)\b|\b(?:every|each) (?:day|night|week|weekend|month|other|mon|tues|wednes|thurs|fri|satur|sun)'
ONCE_DAYS = 7


def past(x, today):
    """True when the post talks about a shoot or deadline that has gone by."""
    if worth.over(x, today): return True
    s = (x['title'] + ' ' + x['about']).lower(); post = dt.date.fromisoformat(x['posted']); got = []
    for m, d in re.findall(r'\b(' + '|'.join(MON) + r')[a-z]*\.? (\d{1,2})(?:st|nd|rd|th)?\b', s):
        try:
            c = dt.date(post.year, MON.index(m) + 1, int(d)); got.append(c if c >= post - dt.timedelta(20) else c.replace(year=post.year + 1))
        except ValueError: pass
    for m, d in re.findall(r'\b(1[0-2]|0?[1-9])/(3[01]|[12]\d|0?[1-9])\b', s):
        try: c = dt.date(post.year, int(m), int(d)); got.append(c if c >= post - dt.timedelta(20) else c.replace(year=post.year + 1))
        except ValueError: pass
    if got: return max(got) < today
    if has(ONCE, s) and not has(AGAIN, s) and (today - post).days > ONCE_DAYS: return True            # happens once and gives no date: after a week it has probably happened
    if today.month not in (9, 10, 11) and has(r'\bautumn\b|\bfall (?:colou?rs|foliage|landscapes?|leaves|season)\b|\bnew york fall\b', s): return True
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
    s = re.sub(r'\s*[-–—|(]+\s*(?:dp|actor|crew|writer|director)[\'’]?s? only\)?$', '', s, flags=re.I)
    if len(s) > 42:
        h = re.split(r'\s*[|–—:]\s*|\s+-\s+', s)[0].strip()
        if len(h) >= 5: s = h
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
    return 'Los Angeles' if w == 'la' else city(x, US) or city(x, WORLD)


def blocked(x, today):
    """Why a project can never be in a reel ('' when it can)."""
    s = x['title'] + ' . ' + x['about']; n = title(x['title']); w = n.split()
    if not 0 <= (today - dt.date.fromisoformat(x['posted'])).days <= WIDE: return 'age'
    if has(NEVER, s): return 'never'
    if len(w) == 1: return 'title is a name'                          # one word says nothing on a card, and it is often somebody's name
    if past(x, today): return 'date has passed'
    if len(x['about']) < 25 or not x['tags']: return 'empty'
    if not 5 <= len(n) <= 44 or has(r'^test\b|\btest$|\d\d ?- ?\d\d|\[', n): return 'title'
    if len(w) <= 3 and all(k[:1].isupper() for k in w) and not has(CRAFT + r'|photo|art|fashion|radio|dance|world|story|stories|shots?|styles?|voice|dj|writ|cinematograph|production|times', n) and not any(has(r'\b' + re.escape(k[:-1] if len(k) > 5 else k), x['about']) for k in w): return 'title is a name'
    return ''


def wide(x, t, today):
    if t['place'] != 'any' and where(x) != t['place']: return 'place or age'
    b = blocked(x, today)
    if b: return b
    if has(SELF, x['title'] + ' . ' + x['about']) != bool(t.get('offers')): return 'offers themselves'
    if t.get('by') is not None and not has(t['need'], x['title']) and not set(roles(x, set())) & t['by']: return 'other subject'      # a stray tag is not enough
    return '' if has(t['need'], x['title'] + ' , ' + ' , '.join(x['tags'])) or set(roles(x, set())) & (t.get('by') or set()) else 'other subject'


def tagline(x):
    """What it is about, from its own tags, when it names no roles."""
    ti = x['title'].lower(); g = [k for k in x['tags'] if len(k) <= 22 and not has(NYC, k) and k.lower() not in ti and not city(dict(place=k), US) and not city(dict(place=k), WORLD) and not has('los angeles', k)] or x['tags']; g = g[:2]
    g = [re.sub(r'\b(Nyc|Dj|Bts|R&b|Sfx|Dp|3d|2d|Nyu|g&e|ios)\b', lambda m: m[1].upper(), k, flags=re.I) for k in g]; return ', '.join([g[0][:1].upper() + g[0][1:]] + g[1:])


def ok(x, t, today):
    s = x['title'] + ' . ' + x['about']
    if t.get('wide'): return wide(x, t, today)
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
        if x['id'] in skip or not worth.score(x) or ok(x, t, today): continue
        if x['id'] in used and (today - dt.date.fromisoformat(used[x['id']])).days < REST: continue
        n_ = title(x['title'])
        k_ = set(re.findall(r'\w{3,}', n_.lower())) or {n_.lower()}
        if any(k_ <= z or z <= k_ for z in seen): continue                   # the same thing posted twice
        seen.append(k_); r = [] if t.get('offers') else roles(x, t['want'] or set())[:3]
        out.append(dict(id=x['id'], title=n_, roles=r, needs=', '.join([r[0]] + [k if k in ('DPs',) else k.lower() for k in r[1:]]) if r else tagline(x), place=place(x), format=x['format'], posted=x['posted'], cover=x['cover'], want=worth.score(x), rest=used.get(x['id'], '')))
    out.sort(key=lambda i: i['posted'], reverse=True); out.sort(key=lambda i: -i['want']); out.sort(key=lambda i: i['rest'])                     # never used first, then the ones people want most, then newest
    return out[:n]


def choose(used, topics, day, skip=(), dealer=False, not_=()):
    """The topic that shows the most projects nobody has seen in a reel yet. -> (topic, items) or None"""
    best = None
    for k, t in TOPICS.items():
        if k in not_ or (dealer and t.get('listonly')): continue
        last = topics.get(k); gap = (day - dt.date.fromisoformat(last)).days if last else 60
        if gap < 2: continue
        items = pick(k, used, day, skip) if not dealer else [i for i in pick(k, used, day, skip, 14) if i['roles'] and i['roles'][0] != 'Collaborators'][:5]      # the dealer says who each one needs, so it must say so itself
        if len(items) < 3: continue
        new = sum(not i['rest'] for i in items); score = new * 2 + len(items) * .5 + min(gap, 20) * .12 - (2.5 if t.get('mix') else 0) + (1.2 if k in ('nyc-casting', 'nyc-film', 'nyc-music') else 0) + (min(3, sum(bool(set(i['roles']) & ACT) for i in items)) * 1.3 if dealer else 0)
        if best is None or score > best[0]: best = (score, k, items)
    return best and best[1:]


if __name__ == '__main__':
    d = json.load(open(os.path.join(ROOT, 'data', 'projects.json')))['rows']; today = dt.date.today(); good = [x for x in d if not blocked(x, today)]
    if '-v' in sys.argv:
        for x in d:
            if blocked(x, today): print('no:', blocked(x, today), '|', x['title'][:60], '|', x['place'][:20])
    used, topics, seen = {}, {}, set()                          # a rehearsal: which projects would be shown over the next days
    for i in range(30):
        day = today + dt.timedelta(1 + i // 2); taken = [k for k, v in used.items() if v == day.isoformat()]; c = choose(used, topics, today + dt.timedelta(1), taken, i % 2 == 0, [k for k, v in topics.items() if (day - dt.date.fromisoformat(v)).days < 2])
        if not c: break
        k, items = c; topics[k] = day.isoformat(); new = [x for x in items if x['id'] not in seen]; seen |= {x['id'] for x in items}; used.update({x['id']: day.isoformat() for x in items})
        print(day, k, 'new', len(new), 'of', len(items), 'total', len(seen), '/', len(good)); [print('      ', x['title'], '|', x['needs'], '|', x['place'], x['format']) for x in items] if '-v' in sys.argv else None
