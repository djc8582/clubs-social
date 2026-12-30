"""Is clubsapp.org working for a visitor? Opens it in a real browser and tells
the Telegram group when it isn't, once, and again when it's back. Uses only the
public site."""
import json, os, sys, time, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bot'))
from playwright.sync_api import sync_playwright

SITE = 'https://clubsapp.org'
READY = 'https://nqcwbvjwqrgfnjdtyixe.supabase.co/functions/v1/send-feature-heads-up'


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
    """How the run before this one ended."""
    q = urllib.request.Request('https://api.github.com/repos/%s/actions/workflows/watch.yml/runs?status=completed&per_page=1' % os.environ['GITHUB_REPOSITORY'],
                               headers={'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN']})
    with urllib.request.urlopen(q, timeout=30) as r: runs = json.load(r)['workflow_runs']
    return runs[0]['conclusion'] if runs else 'success'


def say(text):
    import state, tg
    tg.call('sendMessage', chat_id=state.load()['chat'], text=text)


if __name__ == '__main__':
    bad = run()
    if bad: time.sleep(90); bad = run()   # a blip is not an outage
    before = last()
    if bad:
        if before != 'failure': say('🚨 clubsapp.org has a problem:\n\n' + '\n'.join('• ' + x for x in bad) + '\n\nI\'ll message again when it\'s fixed.')
        sys.exit(1)
    if before == 'failure': say('✅ clubsapp.org is working again.')
    print('all good')
