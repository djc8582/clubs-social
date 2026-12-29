"""One file holds everything the machine remembers: data/state.json. save(push=True) commits it, so nothing is ever posted twice."""
import copy, json, os, subprocess, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(ROOT, 'data', 'state.json')
NEW = dict(live=True, paused=False, chat=-5189635571, offset=0, used={}, topics={}, queue=[], keys_made='2026-12-28')


_base = {}


def load():
    global _base
    s = dict(NEW, **(json.load(open(F)) if os.path.exists(F) else {}))
    if s['chat'] is None: s['chat'] = NEW['chat']
    _base = copy.deepcopy(s); return s


def git(*a): return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True)


def merge(base, mine, theirs):
    """Only what this run changed is laid over the newest saved copy, so the maker and the poster can work at the same time."""
    out = copy.deepcopy(theirs)
    for k, v in mine.items():
        if k == 'queue':
            b = {q['id']: q for q in base.get('queue', [])}; t = {q['id']: q for q in out.setdefault('queue', [])}
            for q in v:
                if q['id'] not in t:
                    if q['id'] not in b: out['queue'].append(copy.deepcopy(q))
                    continue
                for f, x in q.items():
                    if x != b.get(q['id'], {}).get(f): t[q['id']][f] = x
        elif isinstance(v, dict): out.setdefault(k, {}).update({a: x for a, x in v.items() if x != base.get(k, {}).get(a)})
        elif v != base.get(k): out[k] = v
    out['queue'] = out['queue'][-160:]; return out


def write(s): json.dump(s, open(F, 'w'), indent=1, ensure_ascii=False)


def save(s, push=False, why='state'):
    global _base
    if not push or not os.environ.get('GITHUB_ACTIONS'): write(s); return True
    d = os.path.dirname(F); keep = {}                                    # files this run made or changed, laid over the newest copy
    for l in git('status', '--porcelain', '-uall', '-z', 'data', 'carousel/drafts').stdout.split('\0'):
        f = l[3:]; p = os.path.join(ROOT, f)
        if f and f != 'data/state.json' and os.path.isfile(p) and (f.startswith('data/') or f.endswith('.json') and l[:2] != '??'): keep[p] = open(p, 'rb').read()
    for i in range(8):
        if git('fetch', '-q', 'origin', 'main').returncode == 0:
            git('reset', '-q', '--hard', 'FETCH_HEAD'); theirs = dict(NEW, **(json.load(open(F)) if os.path.exists(F) else {})); theirs['chat'] = theirs['chat'] or s['chat']; m = merge(_base, s, theirs); write(m)
            for f, b in keep.items(): os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(b)
            git('add', 'data', 'carousel/drafts')                       # drafts made by the machine are kept too, so they can be drawn again
            if git('diff', '--cached', '--quiet').returncode == 0: ok = True
            else: git('commit', '-qm', why + ' [skip ci]'); ok = git('push', '-q', 'origin', 'HEAD:main').returncode == 0
            if ok: _keep(s, m); _base = copy.deepcopy(s); return True
        time.sleep(2 * (i + 1))
    raise SystemExit('the state could not be saved')


def _keep(s, m):
    """Bring the merged copy back into the caller's objects without replacing them (loops hold on to queue items)."""
    mine = {q['id']: q for q in s['queue']}; q2 = []
    for q in m['queue']:
        x = mine.get(q['id'], q); x.update(q); q2.append(x)
    s.update({k: v for k, v in m.items() if k != 'queue'}); s['queue'][:] = q2
