"""One file holds everything the machine remembers: data/state.json. save(push=True) commits it, so nothing is ever posted twice."""
import json, os, subprocess, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(ROOT, 'data', 'state.json')
NEW = dict(live=False, paused=False, auto=False, chat=None, offset=0, used={}, topics={}, queue=[], keys_made='2026-12-28')


def load(): return dict(NEW, **(json.load(open(F)) if os.path.exists(F) else {}))


def git(*a): return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True)


def save(s, push=False, why='state'):
    s['queue'] = s['queue'][-160:]; json.dump(s, open(F, 'w'), indent=1, ensure_ascii=False)
    if not push or not os.environ.get('GITHUB_ACTIONS'): return True
    git('add', 'data'); git('commit', '-qm', why + ' [skip ci]')
    for i in range(6):
        if git('pull', '-q', '--rebase', 'origin', 'main').returncode == 0 and git('push', '-q', 'origin', 'HEAD:main').returncode == 0: return True
        git('rebase', '--abort'); time.sleep(3 * (i + 1))
    raise SystemExit('the state could not be saved')
