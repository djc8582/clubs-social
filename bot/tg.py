"""Telegram: only the one group is ever listened to."""
import json, os, urllib.error, urllib.request, uuid


def file(i):
    """What somebody sent to the group."""
    t = (os.environ.get('TELEGRAM_BOT_TOKEN') or '').strip(); p = call('getFile', file_id=i)['file_path']
    try:
        with urllib.request.urlopen('https://api.telegram.org/file/bot%s/%s' % (t, p), timeout=120) as r: return r.read()
    except (urllib.error.URLError, OSError): raise RuntimeError('telegram: the file did not come')


def call(m, _file=None, **k):
    t = (os.environ.get('TELEGRAM_BOT_TOKEN') or '').strip(); url = 'https://api.telegram.org/bot%s/%s' % (t, m)
    if _file:
        b = uuid.uuid4().hex; body = b''
        for a, v in k.items(): body += ('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (b, a, v if isinstance(v, str) else json.dumps(v))).encode()
        field, path = _file; body += ('--%s\r\nContent-Disposition: form-data; name="%s"; filename="%s"\r\nContent-Type: application/octet-stream\r\n\r\n' % (b, field, os.path.basename(path))).encode() + open(path, 'rb').read() + ('\r\n--%s--\r\n' % b).encode()
        q = urllib.request.Request(url, body, {'Content-Type': 'multipart/form-data; boundary=' + b})
    else: q = urllib.request.Request(url, json.dumps(k).encode(), {'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(q, timeout=180) as r: return json.loads(r.read())['result']
    except urllib.error.HTTPError as e: raise RuntimeError(('telegram %s: %s' % (m, e.read()[:200].decode('utf8', 'replace'))).replace(t, '***'))
    except urllib.error.URLError as e: raise RuntimeError('telegram %s: no connection' % m)
