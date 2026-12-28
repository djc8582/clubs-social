"""Runs every few minutes: reads the group's taps and commands, then posts what is approved and due. Trial reels only."""
import datetime as dt, os, sys, zoneinfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ig, state, tg
NY = zoneinfo.ZoneInfo('America/New_York'); LATE = dt.timedelta(hours=3)
HELP = '/status shows what’s coming up\n/golive turns posting on\n/pause stops posting\n/resume starts it again\n/auto posts casting and story reels without waiting for Approve (Skip still works)\n/manual goes back to needing Approve'


def mark(s, q, line):
    try: tg.call('editMessageCaption', chat_id=s['chat'], message_id=q['msg'], caption=(line + '\n' + q.get('head', '') + '\n\n' + q['caption'])[:1020], reply_markup={'inline_keyboard': [[{'text': 'Approve', 'callback_data': 'ap:' + q['id']}, {'text': 'Skip', 'callback_data': 'sk:' + q['id']}]] if q['status'] in ('new', 'approved', 'skipped') else []})
    except (RuntimeError, KeyError) as e: print('edit', str(e)[:80])


def status(s):
    on = 'Posting is ON.' if s['live'] and not s['paused'] else 'Posting is PAUSED.' if s['live'] else 'Posting is OFF. Send /golive to turn it on.'; up = [q for q in s['queue'] if q['status'] in ('new', 'approved')]
    f = lambda q: dt.datetime.fromisoformat(q['slot']).astimezone(NY).strftime('%a %I:%M %p').replace(' 0', ' ') + ' @%s: %s' % (q['account'], 'approved' if q['status'] == 'approved' else 'goes out by itself' if s['auto'] else 'waiting for Approve')
    return on + '\n' + ('\n'.join(f(q) for q in sorted(up, key=lambda q: q['slot'])) or 'Nothing is lined up.')


def read(s):
    up = tg.call('getUpdates', offset=s['offset'], timeout=0, allowed_updates=['message', 'callback_query', 'my_chat_member']); changed = bool(up)
    for u in up:
        s['offset'] = u['update_id'] + 1; m = u.get('message') or (u.get('callback_query') or {}).get('message') or u.get('my_chat_member') or {}; chat = (m.get('chat') or {})
        if s['chat'] is None and chat.get('type') in ('group', 'supergroup') and chat.get('title') == 'Clubs Posts': s['chat'] = chat['id']; print('group found')
        if m.get('migrate_to_chat_id') and chat.get('id') == s['chat']: s['chat'] = m['migrate_to_chat_id']; continue
        if chat.get('id') != s['chat'] or s['chat'] is None: continue
        if u.get('callback_query'):
            c = u['callback_query']; k, _, i = (c.get('data') or '').partition(':'); q = next((q for q in s['queue'] if q['id'] == i), None); who = (c.get('from') or {}).get('first_name', '')
            if q and q['status'] in ('new', 'approved', 'skipped'): q['status'] = {'ap': 'approved', 'sk': 'skipped'}.get(k, q['status']); mark(s, q, '✅ Approved by ' + who if k == 'ap' else '⏭ Skipped by ' + who)
            try: tg.call('answerCallbackQuery', callback_query_id=c['id'])
            except RuntimeError: pass                                     # too old to answer; the caption already says it
        else:
            t = (m.get('text') or '').split('@')[0].strip().lower()
            if t == '/golive': s['live'], s['paused'] = True, False; tg.say(s, 'Posting is on. Approved reels go out at their time, as trial reels.')
            elif t == '/pause': s['paused'] = True; tg.say(s, 'Paused. Nothing will post until /resume.')
            elif t == '/resume': s['paused'] = False; tg.say(s, status(s))
            elif t == '/auto': s['auto'] = True; tg.say(s, 'Reels will go out by themselves from now on. Tap Skip on any you don’t want.')
            elif t == '/manual': s['auto'] = False; tg.say(s, 'Each reel needs Approve again.')
            elif t == '/status': tg.say(s, status(s))
            elif t in ('/help', '/start'): tg.say(s, HELP)
    return changed


def post(s):
    now = dt.datetime.now(dt.timezone.utc); did = False
    for q in s['queue']:
        due = dt.datetime.fromisoformat(q['slot'])
        if q['status'] == 'posting' and now > due + dt.timedelta(minutes=40):
            q['status'] = 'unsure'; did = True; tg.say(s, 'Something stopped while posting to @%s. Check the account before trying that reel again; I won’t repeat it.' % q['account']); continue
        if q['status'] not in ('new', 'approved') or now < due: continue
        if now > due + LATE: q['status'] = 'missed'; did = True; mark(s, q, 'Not posted: its time passed'); continue
        if not s['live'] or s['paused'] or not (q['status'] == 'approved' or s['auto']): continue
        try: uid, cid = ig.upload(q['account'], q['url'], q['caption'])           # not visible yet
        except ig.IG as e:
            q['tries'] = q.get('tries', 0) + 1; did = True; print('upload', q['id'], e)
            if q['tries'] >= 3: q['status'] = 'failed'; tg.say(s, 'I couldn’t post to @%s: %s' % (q['account'], str(e)[:200]))
            continue
        q['status'] = 'posting'; state.save(s, True, 'posting ' + q['id'])          # written down first: a crash can never post it twice
        try: mid, link = ig.publish(q['account'], uid, cid)
        except Exception as e: q['status'] = 'unsure'; tg.say(s, 'Instagram didn’t confirm the reel for @%s. Check the account; I won’t try it again.' % q['account']); print('publish', str(e)[:200]); state.save(s, True, 'unsure ' + q['id']); continue
        q.update(status='posted', media=mid, link=link, at=now.isoformat()[:16]); state.save(s, True, 'posted ' + q['id']); mark(s, q, 'Posted as a trial reel ' + link)
    return did


def main():
    s = state.load(); before = repr(s); read(s); state.save(s, repr(s) != before, 'read the group'); b = repr(s)
    if s['chat']: post(s)
    age = (dt.date.today() - dt.date.fromisoformat(s['keys_made'])).days
    if age >= 50 and s.get('warned') != dt.date.today().isoformat() and s['chat'] and age % 3 == 2: s['warned'] = dt.date.today().isoformat(); tg.say(s, 'The two Instagram keys stop working about 60 days after they’re made. They’re %d days old, so make new ones soon.' % age)
    if repr(s) != b: state.save(s, True, 'state')


if __name__ == '__main__': main()
