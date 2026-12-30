"""Before new ones are made: every queued reel and casting post is read again. One with a project that has closed, or that will have passed by the day it posts, is taken out,
and its day goes in /tmp/days so it gets a new one."""
import datetime as dt, json, os, sys, zoneinfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pick, scan, state
NY = zoneinfo.ZoneInfo('America/New_York')


def main():
    s = state.load(); rows = {x['id']: x for x in json.load(open(os.path.join(pick.ROOT, 'data', 'projects.json')))['rows']}; soon = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1); days = set(); shut = {}
    def bad(i, day):
        if i in rows: return 'has passed' if pick.past(rows[i], day) else ''
        if i not in shut: shut[i] = scan.gone(i)
        return 'is closed' if shut[i] else ''
    for q in s['queue']:
        t = dt.datetime.fromisoformat(q['slot'])
        ids = q.get('ids') or ([q['id'][9:]] if q['id'].startswith('car-auto-') else [])
        if q['status'] != 'new' or t < soon or not ids: continue
        day = t.astimezone(NY).date(); why = {i: bad(i, day) for i in ids}
        if not any(why.values()): continue
        q['status'] = 'dropped'; days.add(day.isoformat()); print('out:', q['id'], [(rows.get(i, {}).get('title', i), w) for i, w in why.items() if w])
        for i in ids: s['used'][i] = '2026-01-01'                    # free again (a removed key would come back in the merge)
        if q.get('topic'): s['topics'][q['topic']] = '2026-01-01'
    if days: state.save(s, True, 'took out posts whose projects closed or passed')
    open('/tmp/days', 'w').write(' '.join(sorted(days))); print('days to fill', sorted(days))


if __name__ == '__main__': main()
