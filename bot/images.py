"""AI scenes for culture carousels (OpenAI). Original images only: no real person, no film still, character, costume, poster, logo or text.
Every image is kept on the drafts branch under its prompt's number, so the same prompt is never paid for twice."""
import base64, hashlib, io, json, os, re, urllib.error, urllib.request
MODEL, QUALITY, DAY = 'gpt-image-2.6-sunburst', 'high', 24                       # DAY: never more new images than this in a day
SIZE = {'cover': '1344x1680', 'photo': '1632x1056'}
LOOK = ('Photograph from a high-end film magazine, shot on 35mm film with an anamorphic lens. Real light from one clear source, deep blacks, rich restrained colour, fine grain, believable texture and small imperfections. One strong, simple composition with a single subject. '
        'Any person is anonymous: from behind, in silhouette, or too far away to make out a face. No text, letters, logos, watermarks, famous people, film characters or recognisable costumes.')
FRAME = {'cover': 'Vertical. The subject sits in the upper half and the lower 40 percent is calm and dark, because a headline goes there.', 'photo': 'Wide. The subject is near the centre.'}


class NoImage(RuntimeError): pass


def make(prompt, kind, folder, s, today):
    """-> path of a jpg"""
    k = hashlib.sha256(json.dumps([MODEL, QUALITY, kind, prompt, LOOK, FRAME[kind]]).encode()).hexdigest()[:16]; p = os.path.join(folder, k + '.jpg')
    if os.path.exists(p): return p
    key = (os.environ.get('OPENAI_API_KEY') or '').strip(); used = s.setdefault('ai', {})
    if not key: raise NoImage('there is no OPENAI_API_KEY yet')
    if used.get(today, 0) >= DAY: raise NoImage('the daily image limit is reached')
    q = urllib.request.Request('https://api.openai.com/v1/images/generations', json.dumps(dict(model=MODEL, prompt='%s\n\n%s\n%s' % (prompt, FRAME[kind], LOOK), size=SIZE[kind], quality=QUALITY, n=1)).encode(), {'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
    try: r = json.loads(urllib.request.urlopen(q, timeout=400).read())
    except urllib.error.HTTPError as e: raise NoImage(re.sub(r'sk-\S+', '***', 'OpenAI %d: %s' % (e.code, e.read()[:300].decode('utf8', 'replace'))).replace(key, '***'))
    except OSError as e: raise NoImage('OpenAI: no connection')
    from PIL import Image
    used[today] = used.get(today, 0) + 1; os.makedirs(folder, exist_ok=True); w, h = (1080, 1350) if kind == 'cover' else (1080, 698)
    Image.open(io.BytesIO(base64.b64decode(r['data'][0]['b64_json']))).convert('RGB').resize((w, h), Image.LANCZOS).save(p, quality=95); print('image', k, r.get('usage', {}).get('output_tokens', '')); return p
