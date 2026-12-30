"""Exit 1 when tomorrow (New York) still needs its casting reels or its casting call carousel."""
import datetime as dt, sys, zoneinfo
import state
NY = zoneinfo.ZoneInfo('America/New_York'); day = (dt.datetime.now(NY) + dt.timedelta(days=int(sys.argv[1]) if len(sys.argv) > 1 else 1)).date()
q = [q for q in state.load()['queue'] if q['status'] != 'dropped' and dt.datetime.fromisoformat(q['slot']).astimezone(NY).date() == day]
reels = sum(x['account'] == 'nickbenakcasting' for x in q); call = any(x['style'] == 'carousel' and '-culture-' not in x['id'] for x in q)
print(day, 'reels', reels, 'casting call', call); sys.exit(0 if reels >= 2 and call else 1)
