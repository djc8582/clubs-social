"""How many comments each carousel had after the same time. Counts only."""
import sys, datetime as dt; sys.path.insert(0, 'bot'); import ig
A = 'clubs.create'; P = lambda t: dt.datetime.strptime(t, '%Y-%m-%dT%H:%M:%S%z'); now = dt.datetime.now(dt.timezone.utc)
med = [m for m in ig.call(A, ig.me(A)['user_id'] + '/media?fields=id,caption,media_type,timestamp,like_count,comments_count&limit=40')['data'] if m['media_type'] == 'CAROUSEL_ALBUM']
age = (now - P(med[0]['timestamp'])).total_seconds() / 60; print('PACE age', round(age), 'min')
for m in med[:16]:
    c, after = [], ''
    for _ in range(30):
        g = ig.call(A, m['id'] + '/comments?fields=timestamp,username&limit=50' + after); c += g.get('data', []); after = ((g.get('paging') or {}).get('cursors') or {}).get('after')
        if not after or not (g.get('paging') or {}).get('next'): break
        after = '&after=' + after
    d = [(P(x['timestamp']) - P(m['timestamp'])).total_seconds() / 60 for x in c if x.get('username') != A]
    try: i = {x['name']: x['values'][0]['value'] for x in ig.call(A, m['id'] + '/insights?metric=views,reach,likes,saved,shares,follows')['data']}
    except ig.IG: i = {}
    print('PACE', m['timestamp'][:16], 'then', sum(x <= age for x in d), '3h', sum(x <= 180 for x in d), 'total', len(d), i, (m.get('caption') or '')[:55].replace('\n', ' '))

# checked again Dec 31, 4:41 PM
# Jan 1, 4:11 PM
