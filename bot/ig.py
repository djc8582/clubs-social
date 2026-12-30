"""Instagram (Instagram login, graph.instagram.com). Posts one video as a trial reel.
    python bot/ig.py check        who each key belongs to, and one trial reel uploaded but NOT published
Keys come from the secrets IG_TOKEN_CLUBS_CREATE and IG_TOKEN_NICKBENAKCASTING and are never printed."""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
V = 'v23.0'; G = 'https://graph.instagram.com/' + V + '/'
ACCOUNTS = {'clubs.create': 'IG_TOKEN_CLUBS_CREATE', 'nickbenakcasting': 'IG_TOKEN_NICKBENAKCASTING'}


class IG(RuntimeError): pass


def token(acct):
    t = (os.environ.get(ACCOUNTS[acct]) or '').strip()
    if not t: raise IG('no key for ' + acct)
    return t


def call(acct, path, data=None):
    t = token(acct); url = G + path; body = None
    if data is None: url += ('&' if '?' in url else '?') + 'access_token=' + urllib.parse.quote(t)
    else: body = urllib.parse.urlencode(dict(data, access_token=t)).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=300) as r: return json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        try: x = json.loads(e.read()); x = x.get('error') or x.get('debug_info') or x; m = '%s %s %s' % (x.get('code', ''), x.get('message', ''), x.get('error_user_msg') or '')
        except Exception: m = ''
        raise IG(('HTTP %d %s' % (e.code, m)).replace(t, '***')[:400])


def me(acct):
    r = call(acct, 'me?fields=user_id,username,account_type,followers_count')
    if r.get('username', '').lower() != acct: raise IG('the key for %s belongs to %s' % (acct, r.get('username')))
    return r


def upload(acct, url, caption, trial=True):
    """url: a public link to the mp4 (Instagram fetches it). -> container id, ready to publish. Nothing is visible yet."""
    uid = me(acct)['user_id']; d = dict(media_type='REELS', video_url=url, caption=caption)
    if trial: d['trial_params'] = json.dumps({'graduation_strategy': 'MANUAL'})
    cid = call(acct, uid + '/media', d)['id']
    for _ in range(80):
        s = call(acct, cid + '?fields=status_code,status')
        if s.get('status_code') == 'FINISHED': return uid, cid
        if s.get('status_code') in ('ERROR', 'EXPIRED'): raise IG('Instagram could not use the video: ' + str(s.get('status'))[:200])
        time.sleep(5)
    raise IG('Instagram is still working on the video')


def wait(acct, cid):
    for _ in range(60):
        s = call(acct, cid + '?fields=status_code,status')
        if s.get('status_code') == 'FINISHED': return cid
        if s.get('status_code') in ('ERROR', 'EXPIRED'): raise IG('Instagram could not use a slide: ' + str(s.get('status'))[:200])
        time.sleep(3)
    raise IG('Instagram is still working on the slides')


def carousel(acct, urls, caption, collab=None, ai=False):
    """A normal post for followers. collab: an account that is invited as co-author (it has to accept in the app). -> container, ready to publish"""
    uid = me(acct)['user_id']; kids = [wait(acct, call(acct, uid + '/media', dict(image_url=u, is_carousel_item='true'))['id']) for u in urls]
    return uid, wait(acct, call(acct, uid + '/media', dict(media_type='CAROUSEL', children=','.join(kids), caption=caption, **({'collaborators': json.dumps([collab])} if collab else {}), **({'is_ai_generated': 'true'} if ai else {})))['id'])


def publish(acct, uid, cid):
    mid = call(acct, uid + '/media_publish', dict(creation_id=cid))['id']
    try: link = call(acct, mid + '?fields=permalink').get('permalink', '')
    except IG: link = ''
    return mid, link


def comment(acct, mid, text):
    """Our own first comment, unless we (or a person on the account) already left one that asks for CREATE. Instagram has no way to pin it from here."""
    after = ''
    for _ in range(20):                                                      # every page: a busy post pushes ours far down
        r = call(acct, mid + '/comments?fields=text,from,username&limit=50' + after)
        for c in r.get('data', []):
            if acct in ((c.get('from') or {}).get('username', '').lower(), (c.get('username') or '').lower()) and 'comment create' in (c.get('text') or '').lower(): return ''
        n = ((r.get('paging') or {}).get('cursors') or {}).get('after')
        if not n or not (r.get('paging') or {}).get('next'): break
        after = '&after=' + n
    return call(acct, mid + '/comments', dict(message=text)).get('id', '')


if __name__ == '__main__':
    bad = 0
    for a in ACCOUNTS:
        try: r = me(a); print(a, 'OK', r.get('account_type'), r.get('followers_count'), 'followers', flush=True)
        except IG as e: print(a, 'KEY PROBLEM:', e, flush=True); bad = 1; continue
        try: upload(a, 'https://raw.githubusercontent.com/djc8582/clubs-social/main/casting-list/samples/online-film-projects.mp4', 'test, never published'); print(a, 'trial reel upload OK (not published)', flush=True)
        except (IG, OSError) as e: print(a, 'UPLOAD PROBLEM:', e, flush=True); bad = 1
    sys.exit(bad)
