"""Uploads only, never published: does Instagram take the AI label and a collaborator together on a carousel?"""
import os, sys
sys.path.insert(0, 'bot'); import ig
U = ['https://raw.githubusercontent.com/djc8582/clubs-social/drafts/car-by-the-light/slide_0%d.jpg' % i for i in (1, 2)]; os.makedirs('/tmp/look', exist_ok=True); open('/tmp/look/x', 'w').write('x')
for k in (dict(ai=True), dict(ai=True, collab='nickbenakcasting')):
    try: print('RESULT', k, 'OK', bool(ig.carousel('clubs.create', U, 'test, never published', **k)))
    except Exception as e: print('RESULT', k, 'NO', e)
