"""Runs every few minutes and posts the trial reels that are due, by itself. After each one the group gets the video, its caption and where it went.
/pause and /resume in our Telegram group are obeyed silently. When something goes wrong the run fails, and GitHub mails the owner."""
import datetime as dt, os, sys, tempfile, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ig, state, tg
LATE = dt.timedelta(hours=3)


def read(s):
    for u in tg.call('getUpdates', offset=s['offset'], timeout=0, allowed_updates=['message']):
        s['offset'] = u['update_id'] + 1; m = u.get('message') or {}
        if (m.get('chat') or {}).get('id') != s['chat']: continue
        if m.get('migrate_to_chat_id'): s['chat'] = m['migrate_to_chat_id']
        t = (m.get('text') or '').split('@')[0].strip().lower()
        if t in ('/pause', '/resume'): s['paused'] = t == '/pause'; print(t)


def show(s, q):
    """Trial reels can't be seen on the profile, so the group gets a copy. A problem here never matters to the post."""
    try:
        f = os.path.join(tempfile.mkdtemp(), 'reel.mp4'); urllib.request.urlretrieve(q['url'], f)
        tg.call('sendVideo', ('video', f), chat_id=str(s['chat']), caption=('Trial reel on @%s\n%s\n\n%s' % (q['account'], q['link'], q['caption']))[:1020], supports_streaming='true', width='1080', height='1920')
    except Exception as e: print('telegram', str(e)[:200])


def post(s):
    bad = []; now = dt.datetime.now(dt.timezone.utc)
    for q in list(s['queue']):
        due = dt.datetime.fromisoformat(q['slot'])
        if q['status'] == 'posting': q['status'] = 'unsure'; bad.append('%s stopped while posting: look at @%s, it is not tried again' % (q['id'], q['account'])); continue
        if q['status'] != 'new' or now < due: continue
        if now > due + LATE: q['status'] = 'missed'; print('missed', q['id']); continue
        if not s['live'] or s['paused']: continue
        try: uid, cid = ig.upload(q['account'], q['url'], q['caption'])           # not visible yet, always a trial reel
        except ig.IG as e:
            q['tries'] = q.get('tries', 0) + 1; print('upload', q['id'], e)
            if q['tries'] >= 3: q['status'] = 'failed'; bad.append('%s could not be uploaded: %s' % (q['id'], str(e)[:200]))
            continue
        q['status'] = 'posting'; state.save(s, True, 'posting ' + q['id'])          # written down first: a crash can never post it twice
        try: mid, link = ig.publish(q['account'], uid, cid)
        except Exception as e: q['status'] = 'unsure'; bad.append('%s was not confirmed: look at @%s, it is not tried again (%s)' % (q['id'], q['account'], str(e)[:150])); continue
        q.update(status='posted', media=mid, link=link, at=now.isoformat()[:16]); state.save(s, True, 'posted ' + q['id']); print('posted', q['id'], link); show(s, q)
    return bad


def main():
    s = state.load(); before = repr(s)
    try: read(s)
    except RuntimeError as e: print(e)                                        # Telegram being down must not stop the posts
    bad = post(s); today = dt.date.today(); age = (today - dt.date.fromisoformat(s['keys_made'])).days
    if age >= 50 and age % 3 == 2 and s.get('warned') != today.isoformat(): s['warned'] = today.isoformat(); bad.append('The Instagram keys are %d days old and stop at about 60: make new ones' % age)
    if repr(s) != before: state.save(s, True, 'state')
    if bad: sys.exit('\n'.join(bad))


if __name__ == '__main__': main()
