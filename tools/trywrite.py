import json, os, sys, urllib.request
sys.path.insert(0, 'bot')
r = json.loads(urllib.request.urlopen(urllib.request.Request('https://api.openai.com/v1/models', headers={'Authorization': 'Bearer ' + os.environ['OPENAI_API_KEY'].strip()}), timeout=60).read())
print('RESULT', ' '.join(sorted(m['id'] for m in r['data'] if m['id'].startswith(('gpt', 'o')) and not any(k in m['id'] for k in ('audio', 'realtime', 'tts', 'transcribe', 'search', 'instruct', '3.5')))))
try: urllib.request.urlopen(urllib.request.Request('https://api.openai.com/v1/chat/completions', json.dumps(dict(model='gpt-5-mini', messages=[dict(role='user', content='say {"a":1} as json')], response_format={'type': 'json_object'})).encode(), {'Authorization': 'Bearer ' + os.environ['OPENAI_API_KEY'].strip(), 'Content-Type': 'application/json'}), timeout=100); print('RESULT 5-mini ok')
except Exception as e: print('RESULT', getattr(e, 'read', lambda: b'')()[:300])
os.makedirs('/tmp/look', exist_ok=True); open('/tmp/look/x', 'w').write('x')
