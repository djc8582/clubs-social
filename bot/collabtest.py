"""Asks Instagram whether a carousel may carry a collaborator and the AI label. Uploads only: nothing is ever published."""
import ig, json
U = 'https://raw.githubusercontent.com/djc8582/clubs-social/drafts/car-by-the-light/slide_0%d.jpg'
a = 'clubs.create'; uid = ig.me(a)['user_id']; kids = [ig.wait(a, ig.call(a, uid + '/media', dict(image_url=U % i, is_carousel_item='true'))['id']) for i in (1, 2)]
for name, extra in (('collab', dict(collaborators=json.dumps(['nickbenakcasting']))), ('collab wrong name', dict(collaborators=json.dumps(['zzqx_no_such_user_8831']))), ('ai', dict(is_ai_generated='true')), ('nonsense', dict(collaboratorz='x'))):
    try: print('TEST', name, 'OK', bool(ig.wait(a, ig.call(a, uid + '/media', dict(media_type='CAROUSEL', children=','.join(kids), caption='test, never published', **extra))['id'])), flush=True)
    except Exception as e: print('TEST', name, 'NO', e, flush=True)
