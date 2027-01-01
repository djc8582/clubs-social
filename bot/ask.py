"""Every Sunday the group is asked for the cover photos of the culture posts that have none. Whoever answers a message with a photo gives that post its cover:
the photo is saved in data/covers/<id>, the post takes the next free 5 PM, and the finished cover comes back to the group. Another photo as an answer replaces it."""
import datetime as dt, glob, io, json, os, shutil, subprocess, urllib.request, zoneinfo
import state, tg
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NY = zoneinfo.ZoneInfo('America/New_York'); HOUR = 17; MIN = (540, 675)
path = lambda i: os.path.join(ROOT, 'carousel', 'drafts', i + '.json')
now = lambda: dt.datetime.now(NY)


def bare(s):
    """Culture posts that are not out and have no given photo."""
    out = []
    for f in sorted(glob.glob(path('culture-*'))):
        d = json.load(open(f)); q = next((q for q in s['queue'] if q['id'] == 'car-' + d['id']), None)
        if (q and q['status'] not in ('new', 'waiting')) or d.get('dropped') or glob.glob(os.path.join(ROOT, 'data', 'covers', d['id'], 'main.*')): continue
        out.append(d)
    return sorted(out, key=lambda d: (bool(d.get('hold')), d.get('when') or '9'))          # the next to go out first


def sunday(s, force=False):
    t = now(); day = t.date().isoformat(); force = force or s.get('ask_now')
    if s['paused'] or s.get('asked') == day or not force and (t.weekday() != 6 or not 11 <= t.hour < 21): return
    late = (t.date() - dt.timedelta(days=3)).isoformat(); ds = [d for d in bare(s) if s.get('asked_for', {}).get(d['id'], '') <= late][:8]; s['asked'] = day; s['ask_now'] = False; s.setdefault('asked_for', {}).update({d['id']: day for d in ds}); state.save(s, True, 'asked for photos')              # written first, so nobody is asked twice
    if not ds: return
    tg.call('sendMessage', chat_id=s['chat'], text='cover photos for the next culture posts (%d). none of them goes out without one\n\nreply to each message below with a photo. tall is best, face in the top half, no text on it. send it as a file if you can, Telegram shrinks photos' % len(ds))
    for d in ds: s.setdefault('asks', {})[str(tg.call('sendMessage', chat_id=s['chat'], text='%s\n\nphoto of: %s%s' % (d['title'], d.get('photo_of') or 'the person or film in the headline', '' if d.get('hold') or not d.get('when') else '\nposts ' + dt.datetime.fromisoformat(d['when']).strftime('%A, %B %-d')), link_preview_options={'is_disabled': True})['message_id'])] = d['id']
    state.save(s, True, 'asked for photos')


def free_day(s, mine):
    """The next day without a carousel and with no culture post the day before or after: one carousel a day, casting and culture in turns."""
    days = lambda f: {dt.datetime.fromisoformat(q['slot']).astimezone(NY).date() for q in s['queue'] if q['style'] == 'carousel' and q['status'] in ('new', 'waiting', 'posted', 'posting') and q['id'] != 'car-' + mine and f(q)}
    full, cult = days(lambda q: True), days(lambda q: '-culture-' in q['id'])
    for f in glob.glob(path('culture-*')):
        d = json.load(open(f)); q = next((q for q in s['queue'] if q['id'] == 'car-' + d['id']), None)
        if d['id'] != mine and not d.get('hold') and not d.get('dropped') and not q and d.get('when'): cult.add(dt.date.fromisoformat(d['when'][:10]))
    one = dt.timedelta(days=1); x = now().date() + one
    while x in full or x in cult or x - one in cult or x + one in cult: x += one
    return x


def answer(s, m):
    """True when this message is an answer to one of ours."""
    i = s.get('asks', {}).get(str((m.get('reply_to_message') or {}).get('message_id')))
    if not i: return False
    say = lambda t: tg.call('sendMessage', chat_id=s['chat'], text=t, reply_parameters={'message_id': m['message_id'], 'allow_sending_without_reply': True})
    doc = m.get('document') or {}; f = doc.get('file_id') if (doc.get('mime_type') or '').startswith('image/') else m['photo'][-1]['file_id'] if m.get('photo') else None
    if not f: return True                                                                  # just talk
    q = next((q for q in s['queue'] if q['id'] == 'car-' + i), None)
    if q and (q['status'] not in ('new', 'waiting') or dt.datetime.fromisoformat(q['slot']) < dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1)): say('that one is already out or about to be, so its cover stays'); return True
    from PIL import Image, ImageOps
    try: im = ImageOps.exif_transpose(Image.open(io.BytesIO(tg.file(f)))).convert('RGB')
    except Exception as e: print('photo', str(e)[:200]); say('that file didn’t open. try a jpg or png'); return True
    if im.width < MIN[0] or im.height < MIN[1]: say('that one is too small (%d x %d). it needs at least %d x %d' % (*im.size, *MIN)); return True
    o = os.path.join(ROOT, 'data', 'covers', i); shutil.rmtree(o, True); os.makedirs(o); im.thumbnail((3000, 3000)); im.save(os.path.join(o, 'main.jpg'), quality=94)
    d = json.load(open(path(i))); ready = not any(x.get('ai') for x in d['slides'][1:])
    if d.get('hold') and ready: d['when'] = '%sT%d:00' % (free_day(s, i).isoformat(), HOUR); d.pop('hold'); json.dump(d, open(path(i), 'w'), indent=1, ensure_ascii=False)
    elif not q:                                                                        # it was only waiting for this photo: its own day, or the next free one when that day has passed or is taken
        w = dt.datetime.fromisoformat(d['when']).replace(tzinfo=NY) if d.get('when') else now()
        if w < now() + dt.timedelta(hours=2) or any(k['style'] == 'carousel' and k['status'] in ('new', 'waiting', 'posting', 'posted') and dt.datetime.fromisoformat(k['slot']).astimezone(NY).date() == w.date() for k in s['queue']):
            d['when'] = '%sT%d:00' % (free_day(s, i).isoformat(), HOUR); json.dump(d, open(path(i), 'w'), indent=1, ensure_ascii=False)
    state.save(s, True, 'cover photo for ' + i); subprocess.run(['gh', 'workflow', 'run', 'drafts.yml', '--ref', 'main'], capture_output=True)
    say('got it, making the cover'); return True


def shown(s, i, jpg, when, hold):
    """The finished cover goes back to the group, if the group gave the photo."""
    if i not in s.get('asks', {}).values() or not os.environ.get('TELEGRAM_BOT_TOKEN'): return
    t = 'here’s the cover. ' + ('it isn’t scheduled yet' if hold else 'it posts %s at 5 PM' % dt.datetime.fromisoformat(when).strftime('%A, %B %-d')) + '\n\nwant a different photo? reply to this with it'
    try: s['asks'][str(tg.call('sendPhoto', ('photo', jpg), chat_id=str(s['chat']), caption=t)['message_id'])] = i
    except RuntimeError as e: print('telegram', str(e)[:200])
