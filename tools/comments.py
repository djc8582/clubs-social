"""Our own comments under the last posts of @clubs.create: when, by whom, how many. Reads only."""
import sys; sys.path.insert(0, 'bot'); import ig, json
uid = ig.me('clubs.create')['user_id']
for m in ig.call('clubs.create', uid + '/media?fields=id,permalink,timestamp&limit=6')['data']:
    c = ig.call('clubs.create', m['id'] + '/comments?fields=id,text,timestamp,from,username&limit=50').get('data', [])
    print('POST', m['timestamp'], m['permalink'], m['id'], len(c))
    for x in c:
        if 'comment create' in (x.get('text') or '').lower(): print('   ', x['id'], x.get('timestamp'), 'from' in x, (x.get('from') or {}).get('username') if (x.get('from') or {}).get('username') in ('clubs.create', 'nickbenakcasting') else '-', x.get('username') == 'clubs.create', repr(x['text'][:80]))
