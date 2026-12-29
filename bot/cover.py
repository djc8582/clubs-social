"""Pictures that are about the post. The old covers were weak because the scene followed the anecdote (a steel mill for the Russo brothers) or the mood
(a dark stage for a boxing comedy), and nobody checked them. Now: 1. a brief says what a stranger must recognise, 2. two scenes are made,
3. a judge who sees ONLY the picture has to pick its headline out of six, then scores it. Three rounds; nothing good enough = the post is held back.
Culture covers show the world of the film or show in the headline (a soccer team for Ted Lasso, a model walk-off for Zoolander), never the anecdote. The real people and characters
themselves only come from a photo somebody gives: data/covers/<id>.jpg replaces the cover.
    python bot/cover.py by-the-light shadow-boxer        new pictures for these drafts"""
import base64, concurrent.futures as cf, io, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); import images, post, state
BRIEF = '''You are the photo editor of an Instagram page that posts creative projects looking for people. A cover has one second. Someone who has NOT read the headline should be able to say what the project is.
HEADLINE: %s
FACTS: %s

Answer as JSON:
"subject": the one thing in the headline a stranger must recognise (the boxer, the subway train, the band playing, the city). Not a mood, not a side detail, not film equipment unless the project is about filming.
"must_show": 2 or 3 plain, visible things that make it unmistakable. If the project has a genre (comedy, horror) one of them carries it. If it has a famous city, one of them is that city.
"covers": 2 different scenes for the cover, 35 to 60 words each. Literal and specific: who, doing what, where, what light. The subject is big, about half the picture. Caught in the middle of the action. Something a good photographer would really shoot, a little surprising, never a stock-photo pose, never a lone silhouette in fog.
"inside": 2 scenes, 25 to 45 words each, for two smaller pictures further on: first the story or the work itself, then the people or the place you would join. Different from the cover and from each other.
"decoys": 5 headlines in the same style for OTHER projects: the same page, but each clearly about a different subject, activity or place (never another version of this one).
For a comedy the picture itself has a joke in it that works without words.
Never real or famous people, film characters, costumes, logos, brands or readable text.%s'''
PICK = '''This is the cover picture of an Instagram post, without its headline. Which headline belongs to it? Look only at what is in the picture.
%s
JSON: "pick": the number, "sees": what the picture shows in one sentence'''
SCORE = '''You are the art director of a good magazine. Picture for: "%s"
The headline is laid over the lower third later, so a plain, simple lower third is wanted: never complain about it. The picture does not have to show that people are being looked for, or that something is being filmed.
JSON:
"subject": 0-10, how clearly the picture shows what the headline is about (10: obvious without reading; 5: only the mood fits; 0: something else)
"stop": 0-10, would you stop scrolling. 9 is a cover people send to friends, 7 is good editorial work, 4 is stock photography
"wrong": ONLY a real defect that most people would notice: a broken hand or face, a melted instrument, an extra limb, impossible physics, a black bar, big readable words, a famous face, or something creepy by accident. Taste and framing are not defects. Empty string when there is none, which is usual
"better": one sentence on what to change'''
LOOK = ('Photograph by an editorial photographer on assignment, 35mm lens, natural colour, real skin and fabric, real places with everyday clutter. Clear light with a direction, rich but true colours, sharp subject. Candid: nobody looks at the camera. '
        'Ordinary unknown people. No text, letters, logos, watermarks, famous people, film characters or recognisable costumes.')


def see(path, text, side=768):
    from PIL import Image
    im = Image.open(path).convert('RGB'); im.thumbnail((side, side)); b = io.BytesIO(); im.save(b, 'JPEG', quality=88)
    return post.ask([{'role': 'user', 'content': [{'type': 'text', 'text': text}, {'type': 'image_url', 'image_url': {'url': 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()}}]}])


def num(x):
    m = re.search(r'\d+(\.\d+)?', str(x)); return float(m[0]) if m else 0


def judge(path, headline, decoys):
    """-> (passed, points, note). First blind, then with the headline."""
    c = list(decoys)[:5] + [headline]; random.Random(headline + path).shuffle(c); p = see(path, PICK % '\n'.join('%d. %s' % (i + 1, h) for i, h in enumerate(c))); right = int(num(p.get('pick'))) == c.index(headline) + 1
    v = see(path, SCORE % headline); a, b, w = num(v.get('subject')), num(v.get('stop')), str(v.get('wrong') or '').strip(); ok = right and a >= 7 and b >= 7 and not w
    return ok, a + b + 4 * right - 4 * bool(w), 'blind %s, subject %d, stop %d%s | sees: %s | better: %s' % ('right' if right else 'WRONG', a, b, ', wrong: ' + w if w else '', p.get('sees', ''), v.get('better', ''))


def pictures(headline, facts, s, day, rounds=3):
    """-> [cover prompt, inside prompt, inside prompt] whose pictures passed, or None."""
    note = ''; best = None
    for r in range(rounds):
        b = post.ask([{'role': 'user', 'content': BRIEF % (headline, facts, note)}]); print('brief', b.get('subject'), '|', b.get('must_show')); notes = []
        with cf.ThreadPoolExecutor(2) as ex: got = list(ex.map(lambda sc: judge(images.make(sc, 'cover', images.NEW, s, day, LOOK), headline, b['decoys']), b['covers'][:2]))
        for sc, (ok, pts, why) in zip(b['covers'], got):
            print('cover', 'PASS' if ok else 'no', pts, why, '|', sc[:140]); notes.append('"%s" -> %s' % (sc, why))
            if ok and (best is None or pts > best[0]): best = (pts, sc)
        if best: break
        note = '\n\nThese were tried and turned down, so do something clearly different:\n' + '\n'.join(notes) + (note and '\n' + note.strip().split('\n', 1)[-1])
    if not best: return None
    out = [best[1]]
    for sc in b['inside'][:2]:
        for t in range(3):
            p = images.make(sc, 'photo', images.NEW, s, day, LOOK); v = see(p, SCORE % headline); w = str(v.get('wrong') or '').strip(); print('inside', v.get('subject'), v.get('stop'), w, '|', sc[:110])
            if not w and num(v.get('subject')) >= 5 and num(v.get('stop')) >= 6: break
            sc = post.ask([{'role': 'user', 'content': 'Rewrite this photo scene so that the problem is gone, 25 to 45 words, literal, no text or logos in it. It illustrates "%s". Scene: %s\nProblem: %s %s\nJSON: "scene"' % (headline, sc, w, v.get('better', ''))}])['scene']
        else: return None
        out.append(sc)
    return out


def apply(slides, scenes):
    """Puts the three scenes on the slides in order: cover, first photo, second photo."""
    it = iter(scenes)
    for x in slides:
        if x['type'] in ('cover', 'photo'): [x.pop(k, None) for k in ('pexels', 'px', 'photo', 'img')]; x['ai'] = next(it); x['look'] = 'project'
    return slides


if __name__ == '__main__':
    import datetime as dt
    s = state.load(); day = dt.datetime.now(dt.timezone.utc).date().isoformat(); bad = []; done = {}

    def one(n):
        f = os.path.join(ROOT, 'carousel', 'drafts', n + '.json'); d = json.load(open(f)); h = d['slides'][0]['text'].replace('\n', ' ').rstrip('.'); print('=====', h)
        try: p = pictures(h, d['caption'].split('\n\n')[1], s, day)
        except (images.NoImage, post.NoWriter, KeyError) as e: print('stopped', type(e).__name__, e); p = None
        if not p: bad.append(n); return
        apply(d['slides'], p); done[f] = d
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(one, sys.argv[1:]))
    print('no good picture for', bad)
    state.save(s, True, 'pictures made')                                      # this takes the newest main, so the drafts are written after it
    for f, d in done.items(): json.dump(d, open(f, 'w'), indent=1, ensure_ascii=False)
    state.save(state.load(), True, 'new pictures')
    if any(json.load(open(f)) != d for f, d in done.items()): sys.exit('the new pictures were not saved')
