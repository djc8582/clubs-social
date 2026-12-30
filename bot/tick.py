"""One turn of the clock (tick.yml keeps turning it): waits up to 50 s for a tap in the group, then posts what is due.
Trial reels post by themselves and the group gets a copy. Casting carousels post by themselves too, and the group is
reminded to add the audio. A carousel with status 'waiting' is a draft instead: one line with a Post button, nothing posts until it is tapped. /pause and /resume are obeyed silently.
When something goes wrong the run fails, and GitHub mails the owner."""
import datetime as dt, os, subprocess, sys, tempfile, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ask, ig, photos, scan, state, tg
LATE = dt.timedelta(hours=3)


def read(s):
    for u in tg.call('getUpdates', offset=s['offset'], timeout=int(os.environ.get('WAIT', 0)), allowed_updates=['message', 'callback_query']):
        s['offset'] = u['update_id'] + 1; c = u.get('callback_query'); m = (c or {}).get('message') or u.get('message') or {}
        if (m.get('chat') or {}).get('id') != s['chat']: continue
        if m.get('migrate_to_chat_id'): s['chat'] = m['migrate_to_chat_id']
        if c:
            q = next((q for q in s['queue'] if 'post:' + q['id'] == c.get('data')), None); say = 'That one is already handled.'
            if q and q['status'] == 'draft': q['status'] = 'new'; q['slot'] = dt.datetime.now(dt.timezone.utc).isoformat(); say = 'Posting to @%s. Give it a minute.' % q['account']
            try: tg.call('answerCallbackQuery', callback_query_id=c['id'], text=say)
            except RuntimeError: pass
            continue
        try:
            if ask.answer(s, m): continue
        except (RuntimeError, OSError) as e: print('photo', str(e)[:200]); continue
        t = (m.get('text') or '').split('@')[0].strip().lower()
        if t in ('/pause', '/resume'): s['paused'] = t == '/pause'; print(t)


def drafts(s):
    """One line per new draft, at its time."""
    now = dt.datetime.now(dt.timezone.utc)
    for q in list(s['queue']):
        if q['status'] != 'waiting' or now < dt.datetime.fromisoformat(q['slot']) or s['paused']: continue
        q['status'] = 'draft'; state.save(s, True, 'draft ' + q['id'])                     # written first, so it is never sent twice
        q['msg'] = tg.call('sendMessage', chat_id=s['chat'], text='new draft is on clubs - ' + q['title'], link_preview_options={'is_disabled': True}, reply_markup={'inline_keyboard': [[{'text': 'See it', 'url': q['page']}, {'text': 'Post', 'callback_data': 'post:' + q['id']}]]})['message_id']


def show(s, q):
    if q['style'] == 'carousel':                                              # the buttons turn into the link where the song is added
        kb = {'inline_keyboard': [[{'text': 'Open it to add the audio', 'url': q['link'] or 'https://www.instagram.com/' + q['account']}]]}
        try:
            if q.get('msg'): tg.call('editMessageReplyMarkup', chat_id=s['chat'], message_id=q['msg'], reply_markup=kb)
        except RuntimeError as e: print('telegram', str(e)[:200])
        try: tg.call('sendMessage', chat_id=s['chat'], text='new %s is on clubs - %s\n\nadd the audio: open it, Edit, Add audio\nthen pin our “Comment create” comment%s' % ('culture post' if '-culture-' in q['id'] else 'casting call' if q.get('kick') == 'Casting call' else 'project post', q['title'], '\nthen accept the collab on @%s' % q['collab'] if q.get('collab') else ''), link_preview_options={'is_disabled': True}, reply_markup=kb)
        except RuntimeError as e: print('telegram', str(e)[:200])
        return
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
        if q['id'].startswith('car-auto-') and scan.gone(q['id'][9:]): q['status'] = 'dropped'; bad.append('%s was closed on Clubs, so it was not posted' % q['id']); continue
        try: uid, cid = ig.carousel(q['account'], q['urls'], q['caption'], q.get('collab'), bool(q.get('ai'))) if q['style'] == 'carousel' else ig.upload(q['account'], q['url'], q['caption'])           # not visible yet; a video is always a trial reel
        except ig.IG as e:
            q['tries'] = q.get('tries', 0) + 1; print('upload', q['id'], e)
            if q.get('collab'): q['collab'] = ''; print('next try without the collab')
            if q['tries'] >= 3: q['status'] = 'failed'; bad.append('%s could not be uploaded: %s' % (q['id'], str(e)[:200]))
            continue
        q['status'] = 'posting'; state.save(s, True, 'posting ' + q['id'])          # written down first: a crash can never post it twice
        try: mid, link = ig.publish(q['account'], uid, cid)
        except Exception as e: q['status'] = 'unsure'; bad.append('%s was not confirmed: look at @%s, it is not tried again (%s)' % (q['id'], q['account'], str(e)[:150])); continue
        q.update(status='posted', media=mid, link=link, at=now.isoformat()[:16]); state.save(s, True, 'posted ' + q['id']); print('posted', q['id'], link); show(s, q)
    return bad


def ask_create(s):
    """The comment under every carousel, the same words as always. The Clubs app itself leaves it on every post within 5 minutes, so this is only the backup:
    it looks after 15 minutes and writes it if it is missing. Tried 3 times, for posts of the last day."""
    now = dt.datetime.now(dt.timezone.utc)
    for q in list(s['queue']):
        if q['style'] != 'carousel' or q['status'] != 'posted' or q.get('said') or not q.get('media') or q.get('said_tries', 0) >= 3 or not dt.timedelta(minutes=15) < now - dt.datetime.fromisoformat(q['slot']) < dt.timedelta(days=1): continue
        q['said_tries'] = q.get('said_tries', 0) + 1; state.save(s, True, 'comment ' + q['id'])
        try: q['said'] = ig.comment(q['account'], q['media'], 'Comment create and we will send you the link to %s \U0001F44A' % ('Clubs' if '-culture-' in q['id'] else 'find this project')) or 'there'; print('comment', q['id'], q['said'])
        except ig.IG as e: print('comment', q['id'], e)
        state.save(s, True, 'comment ' + q['id'])


def main():
    s = state.load(); before = repr(s)
    for f in (read, drafts, ask.sunday):
        try: f(s)
        except (RuntimeError, OSError) as e: print(e)                         # Telegram being down must not stop the posts
    bad = post(s); ask_create(s); today = dt.date.today(); age = (today - dt.date.fromisoformat(s['keys_made'])).days
    if age >= 50 and age % 3 == 2 and s.get('warned') != today.isoformat(): s['warned'] = today.isoformat(); bad.append('The Instagram keys are %d days old and stop at about 60: make new ones' % age)
    if photos.left(s) < photos.LOW and today.toordinal() % 3 == 0 and s.get('low') != today.isoformat(): s['low'] = today.isoformat(); bad.append('Only %d unseen photos are left: add more to bot/photos.json' % photos.left(s))
    if repr(s) != before: state.save(s, True, 'state')
    f = '/tmp/stats-started'                                                 # the dashboard's numbers, every 20 minutes
    if os.environ.get('GH_TOKEN') and (not os.path.exists(f) or time.time() - os.path.getmtime(f) > 1200): open(f, 'w').close(); subprocess.run(['gh', 'workflow', 'run', 'stats.yml', '--ref', 'main'], capture_output=True)
    w = f + '.watch'   # is the web app up
    if os.environ.get('GH_TOKEN') and (not os.path.exists(w) or time.time() - os.path.getmtime(w) > 900): open(w, 'w').close(); subprocess.run(['gh', 'workflow', 'run', 'watch.yml', '--ref', 'main'], capture_output=True)
    if bad: sys.exit('\n'.join(bad))


if __name__ == '__main__': main()
