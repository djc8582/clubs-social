"""Cover from a given photo: the whole real photo fills the cover. Nothing is cut out, nothing is put behind it, no effects, no AI.
Read from data/covers/<id>/ : main.jpg, and style.json (optional: x and y from 0 to 1, the part of the photo to keep in the middle).
Whoever puts the photo there chooses it; this only crops it.   python bot/collage.py data/covers/<id> out.jpg"""
import json, os, sys
from PIL import Image, ImageOps
W, H = 1080, 1350


def make(folder, out):
    f = next((os.path.join(folder, k) for k in sorted(os.listdir(folder)) if k.rsplit('.', 1)[0] == 'main' and k.rsplit('.', 1)[-1].lower() in ('jpg', 'jpeg', 'png', 'webp')), None)
    if f is None: raise ValueError('main photo is missing')
    im = ImageOps.exif_transpose(Image.open(f)).convert('RGB'); s = os.path.join(folder, 'style.json'); st = json.load(open(s)) if os.path.exists(s) else {}
    if min(im.width / W, im.height / H) < .7: raise ValueError('the photo is too small: %dx%d' % im.size)
    ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(float(st.get('x', .5)), float(st.get('y', .35)))).save(out, quality=95); return out


if __name__ == '__main__': print(make(*sys.argv[1:3]))
