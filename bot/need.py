"""Exit 1 when tomorrow (New York) still needs its casting reels."""
import datetime as dt, sys
import make, state
day = (dt.datetime.now(make.NY) + dt.timedelta(days=1)).date(); slots = {q['slot'] for q in state.load()['queue'] if q['account'] == 'nickbenakcasting' and q['status'] != 'dropped'}
sys.exit(0 if all(make.slot('nickbenakcasting', i, day) in slots for i in (0, 1)) else 1)
