"""Exit 1 when tomorrow (New York) still needs its casting reels."""
import datetime as dt, sys, zoneinfo
import state
NY = zoneinfo.ZoneInfo('America/New_York'); day = (dt.datetime.now(NY) + dt.timedelta(days=1)).date()
n = sum(q['account'] == 'nickbenakcasting' and q['status'] != 'dropped' and dt.datetime.fromisoformat(q['slot']).astimezone(NY).date() == day for q in state.load()['queue'])
sys.exit(0 if n >= 2 else 1)
