"""One time: takes away our doubled CREATE comment from one post, only if the other one is there."""
import sys, urllib.request, urllib.parse, json, os; sys.path.insert(0, 'bot'); import ig
A, POST, MINE, OTHER = 'clubs.create', '18125473940080788', '18041078360856026', '18039038330910921'
def ours():
    out, after = {}, ''
    for _ in range(20):
        r = ig.call(A, POST + '/comments?fields=id,text,username,replies{id}&limit=50' + after)
        for c in r.get('data', []):
            if c.get('username') == A and 'comment create' in c.get('text', '').lower(): out[c['id']] = len((c.get('replies') or {}).get('data', []))
        after = ((r.get('paging') or {}).get('cursors') or {}).get('after')
        if not after or not (r.get('paging') or {}).get('next'): break
        after = '&after=' + after
    return out
o = ours(); print('OURS before (replies)', o)
if MINE in o and OTHER in o and not o[MINE]:
    t = os.environ['IG_TOKEN_CLUBS_CREATE'].strip()
    try:
        with urllib.request.urlopen(urllib.request.Request('https://graph.instagram.com/v23.0/%s?access_token=%s' % (MINE, urllib.parse.quote(t)), method='DELETE'), timeout=60) as r: print('OURS delete', r.status)
    except urllib.error.HTTPError as e: print('OURS delete failed', e.code, e.read().decode()[:300].replace(t, '***'))
    print('OURS after', ours())
else: print('OURS nothing done')
