"""Is clubsapp.org working for a visitor? Opens it in a real browser and tells
the Telegram group: five loud messages when it breaks, a reminder about every two
hours while it's down, one when it's back. Uses only the public site.
`python3 tools/watch.py drill` sends the five messages marked as a test."""
import json, os, sys, time, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bot'))
from playwright.sync_api import sync_playwright

SITE = 'https://clubsapp.org'
READY = 'https://nqcwbvjwqrgfnjdtyixe.supabase.co/functions/v1/send-feature-heads-up'

DOWN = 'site is down'   # the step in watch.yml that goes red


def deck(b):
    p = b.new_page(); p.goto(SITE + '/app/', timeout=45000)
    p.wait_for_selector('#app-deck [role=group]', timeout=30000)


def signin(b):
    p = b.new_page(); p.goto(SITE + '/app/#sign-in', timeout=45000)
    p.click('#phone-input', timeout=30000)
    p.wait_for_function("document.getElementById('phone-captcha-slot').childElementCount > 0", timeout=30000)
    if not p.is_visible('#send-otp-btn'): raise RuntimeError('no Send Code button')


def project(b):
    with urllib.request.urlopen(READY, timeout=30) as r: codes = json.load(r)['ready']
    if not codes: return
    p = b.new_page(); p.goto('%s/p/%s' % (SITE, codes[0]), timeout=45000)
    if 'Check out this project' in p.title(): raise RuntimeError('the page has no project on it')


CHECKS = {
    'Projects don\'t load on the web app': deck,
    'The web sign-in screen is broken': signin,
    'Shared project links don\'t show the project': project,
}


def run():
    bad = []
    with sync_playwright() as w:
        b = w.chromium.launch(channel='chrome')
        for name, check in CHECKS.items():
            try: check(b)
            except Exception as e: bad.append(name); print(name, '|', str(e).splitlines()[0][:200])
        b.close()
    return bad


def last():
    """Was the site down in the check before this one? Only its "site is down" step says so: a check that
    broke by itself is not an outage, and must not keep the next real one quiet."""
    def get(path):
        q = urllib.request.Request('https://api.github.com/repos/%s/actions/%s' % (os.environ['GITHUB_REPOSITORY'], path),
                                   headers={'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN']})
        with urllib.request.urlopen(q, timeout=30) as r: return json.load(r)
    try:
        runs = get('workflows/watch.yml/runs?status=completed&per_page=1')['workflow_runs']
        if not runs or runs[0]['conclusion'] != 'failure': return False
        return any(s['name'] == DOWN and s['conclusion'] == 'failure' for j in get('runs/%s/jobs' % runs[0]['id'])['jobs'] for s in j['steps'])
    except (OSError, KeyError, ValueError) as e: print('last check unknown', e); return False   # better loud twice than silent


def say(*texts):
    import state, tg
    chat = state.load()['chat']; sent = 0
    for i, t in enumerate(texts):
        if i: time.sleep(1.5)
        for n in range(3):
            try: tg.call('sendMessage', chat_id=chat, text=t); sent += 1; break
            except RuntimeError as e: print(e); time.sleep(5)
    if not sent: raise RuntimeError('no message went out')


def alarm(bad, test=False):
    m = ['🚨🚨🚨 EMERGENCY 🚨🚨🚨', '⏰⏰⏰ ALARM ⏰⏰⏰',
         '❌ WEB APP DOWN ❌\n\n' + '\n'.join('• ' + x for x in bad) + '\n\n' + SITE + '/app\n\nTell Claude: "the web app is down"',
         '🚨🚨🚨 EMERGENCY 🚨🚨🚨', '⏰⏰⏰ ALARM ⏰⏰⏰']
    say(*['(TEST, nothing is wrong)\n' + x for x in m] if test else m)


if __name__ == '__main__':
    if 'drill' in sys.argv: alarm(list(CHECKS), test=True); sys.exit()
    bad = run()
    if bad: time.sleep(90); bad = run()   # a blip is not an outage
    before = last(); now = time.gmtime()
    if bad:
        with open(os.environ.get('GITHUB_OUTPUT', os.devnull), 'a') as f: f.write('down=1\n')
        if not before: alarm(bad)
        elif now.tm_hour % 2 == 0 and now.tm_min < 20: say('🚨 STILL DOWN 🚨\n\n' + '\n'.join('• ' + x for x in bad))
    elif before: say('✅ clubsapp.org is working again.')
    print('down' if bad else 'all good')
