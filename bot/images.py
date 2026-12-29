"""AI scenes for culture carousels (OpenAI). Original images only: no real person, no film still, character, costume, poster, logo or text.
Every image is kept on the drafts branch under its prompt's number, so the same prompt is never paid for twice."""
import base64, hashlib, io, json, os, re, shutil, urllib.error, urllib.request
MODEL, QUALITY, DAY = 'gpt-image-2.6-sunburst', 'high', 90                       # DAY: never more new images than this in a day
SIZE = {'cover': '1344x1680', 'photo': '1632x1056'}
LOOK = ('Photograph from a high-end film magazine, shot on 35mm film with an anamorphic lens. Real light from one clear source, deep blacks, rich restrained colour, fine grain, believable texture and small imperfections. One strong, simple composition with a single subject. '
        'Any person is anonymous: from behind, in silhouette, or too far away to make out a face. No text, letters, logos, watermarks, famous people, film characters or recognisable costumes.')
MORE = ' Something is happening: people caught in the middle of doing it. Never empty chairs, posed furniture or objects laid out for the camera. The picture fills the whole frame: no black bars, no border, no rounded corners.'
FRAME = {'project': 'Vertical, full frame. The subject is large and sits in the upper two thirds. The lower third is the same real place in the same light (street, floor, stage, water), only simpler, because a headline is laid over it later. Do NOT darken it, no black band, no gradient, no vignette, no empty wall in front of the lens.', 'cover': 'Vertical. The subject sits in the upper half and the lower 40 percent is calm and dark, because a headline goes there.', 'photo': 'Wide. The subject is near the centre.'}


def fill(im):
    """Cuts off black bars or a film border the model sometimes adds."""
    import numpy as np
    a = np.asarray(im.convert('L')).astype(int); h, w = a.shape; rows, cols = np.percentile(a, 97, axis=1) > 14, np.percentile(a, 97, axis=0) > 14
    t = int(rows.argmax()); b = h - int(rows[::-1].argmax()); l = int(cols.argmax()); r = w - int(cols[::-1].argmax())
    if t < h * .03 and h - b < h * .03: t, b = 0, h                              # just a dark picture
    if l < w * .03 and w - r < w * .03: l, r = 0, w
    if (b - t) < h * .5 or (r - l) < w * .5: t, b, l, r = 0, h, 0, w
    e = .012; x0, x1, y0, y1 = l + w * e, r - w * e, t + h * e, b - h * e; q = w / h
    if (x1 - x0) / (y1 - y0) > q: d = ((x1 - x0) - (y1 - y0) * q) / 2; x0 += d; x1 -= d
    else: d = ((y1 - y0) - (x1 - x0) / q) / 2; y0 += d; y1 -= d
    return im.crop((int(x0), int(y0), int(x1), int(y1)))


class NoImage(RuntimeError): pass


NEW = '/tmp/ai-new'                                          # pictures made and judged by cover.py in this run


def make(prompt, kind, folder, s, today, look=None):
    """-> path of a jpg"""
    LK = look or LOOK; fr = 'project' if look and kind == 'cover' else kind; k = hashlib.sha256(json.dumps([MODEL, QUALITY, kind, prompt, LK, FRAME[fr]]).encode()).hexdigest()[:16]; p = os.path.join(folder, k + '.jpg')
    if not os.path.exists(p) and os.path.exists(os.path.join(NEW, k + '.jpg')): os.makedirs(folder, exist_ok=True); shutil.copy(os.path.join(NEW, k + '.jpg'), p)
    if os.path.exists(p): return p
    key = (os.environ.get('OPENAI_API_KEY') or '').strip(); used = s.setdefault('ai', {})
    if not key: raise NoImage('there is no OPENAI_API_KEY yet')
    if used.get(today, 0) >= DAY: raise NoImage('the daily image limit is reached')
    q = urllib.request.Request('https://api.openai.com/v1/images/generations', json.dumps(dict(model=MODEL, prompt='%s\n\n%s\n%s' % (prompt, FRAME[fr], LK + MORE), size=SIZE[kind], quality=QUALITY, n=1)).encode(), {'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
    try: r = json.loads(urllib.request.urlopen(q, timeout=400).read())
    except urllib.error.HTTPError as e: raise NoImage(re.sub(r'sk-\S+', '***', 'OpenAI %d: %s' % (e.code, e.read()[:300].decode('utf8', 'replace'))).replace(key, '***'))
    except OSError as e: raise NoImage('OpenAI: no connection')
    from PIL import Image
    used[today] = used.get(today, 0) + 1; os.makedirs(folder, exist_ok=True); w, h = (1080, 1350) if kind == 'cover' else (1080, 698)
    Image.open(io.BytesIO(base64.b64decode(r['data'][0]['b64_json']))).convert('RGB').resize((w, h), Image.LANCZOS).save(p, quality=95); print('image', k, r.get('usage', {}).get('output_tokens', '')); return p
