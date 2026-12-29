"""Every photo is used once, ever, on any account. state['photos'] = {pexels number: day it was given out}.
photos.json holds only photos somebody has looked at (tools/look.txt draws contact sheets)."""
import datetime as dt, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); LOW = 24
SHOOT = {'689': 'theatre cast', '3379': 'warehouse', '80883': 'red set', '80896': 'red set', '80892': 'red set', '7088': 'wood studio', '5650': 'dark studio', '7586': 'neon singer', '1950': 'film street', '30693': 'blue man', '6621': 'cap', '1922': 'luna park'}    # same people or room


def shoot(i): return next((v for k, v in SHOOT.items() if str(i).startswith(k)), str(i))


def pool(): return json.load(open(os.path.join(HERE, 'photos.json')))


def left(s): used = s.get('photos', {}); return len({i for v in pool().values() for i in v if str(i) not in used})


def free(s, kinds, day):
    """Unused photos, the kinds asked for first. The same shoot rests a week."""
    used = s.setdefault('photos', {}); p = pool(); near = {shoot(i) for i, d in used.items() if abs((dt.date.fromisoformat(d) - day).days) < 7}; out = []; seen = set()
    for k in kinds:
        for i in p.get(k, []):
            if str(i) not in used and i not in seen: seen.add(i); out.append(i)
    return [i for i in out if shoot(i) not in near] + [i for i in out if shoot(i) in near]


def take(s, i, day): s.setdefault('photos', {})[str(i)] = day.isoformat()
