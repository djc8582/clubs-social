"""Cover from a given photo: the whole real photo fills the cover. Nothing is cut out, nothing is put behind it, no effects, no AI.
Read from data/covers/<id>/ : main.jpg, and style.json (optional: x and y from 0 to 1, the part of the photo to keep in the middle).
Whoever puts the photo there chooses it; this only crops it.   python bot/collage.py data/covers/<id> out.jpg"""
import json, os, sys
from PIL import Image, ImageOps
W, H = 1080, 1350


def face(im):
    """Where to crop when nobody said: faces side to side in the middle, and above the headline."""
    try: import cv2, numpy as np
    except ImportError: return {}
    k = 900 / max(im.size); g = cv2.equalizeHist(cv2.cvtColor(np.asarray(im.resize((round(im.width * k), round(im.height * k)))), cv2.COLOR_RGB2GRAY)); fs = [f for f in cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_alt2.xml').detectMultiScale(g, 1.08, 6, minSize=(45, 45))]
    if not fs: return {}
    top = max(f[2] for f in fs); fs = [f for f in fs if f[2] > .5 * top]; cx = (min(f[0] for f in fs) + max(f[0] + f[2] for f in fs)) / 2 / k; cy = sum(f[1] + f[3] / 2 for f in fs) / len(fs) / k
    s = max(W / im.width, H / im.height); w, h = W / s, H / s; c = lambda v: min(1, max(0, v))
    return dict(x=c((cx - w / 2) / (im.width - w)) if im.width - w > 1 else .5, y=c((cy - h * .32) / (im.height - h)) if im.height - h > 1 else .35)


def make(folder, out):
    f = next((os.path.join(folder, k) for k in sorted(os.listdir(folder)) if k.rsplit('.', 1)[0] == 'main' and k.rsplit('.', 1)[-1].lower() in ('jpg', 'jpeg', 'png', 'webp')), None)
    if f is None: raise ValueError('main photo is missing')
    im = ImageOps.exif_transpose(Image.open(f)).convert('RGB'); s = os.path.join(folder, 'style.json'); st = json.load(open(s)) if os.path.exists(s) else {}
    if min(im.width / W, im.height / H) < .5: raise ValueError('the photo is too small: %dx%d' % im.size)
    if not st:
        try: st = face(im)
        except Exception as e: print('no face search:', str(e)[:120])
    ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(float(st.get('x', .5)), float(st.get('y', .35)))).save(out, quality=95); return out


if __name__ == '__main__': print(make(*sys.argv[1:3]))
