"""Cover from given photos: the subject is cut out, a big object or shot sits behind it, with a glow, one colour and a loud background.
Photos are read from data/covers/<id>/ : main.jpg (the person or thing in front), back.jpg (optional, behind it), style.json (optional: color, back "circle"|"full"|"cut", bg "spiral"|"rays"|"photo", big "$600M").
Whoever puts the photos there chooses them; this only edits.   python bot/collage.py data/covers/<id> out.jpg"""
import json, os, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
W, H = 1080, 1350; HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(os.path.dirname(HERE), 'carousel', 'fonts', 'archivo-latin-standard-normal.woff2'); _s = {}


def whole(a):
    """Only the big pieces: no loose bits floating around the subject."""
    from scipy import ndimage
    m = np.asarray(a).copy(); lab, n = ndimage.label(m > 60)
    if n < 2: return a
    size = ndimage.sum(m > 60, lab, range(1, n + 1)); keep = np.isin(lab, [i + 1 for i in range(n) if size[i] > .12 * size.max()]); m[~ndimage.binary_dilation(keep, iterations=4)] = 0; return Image.fromarray(m)


def cut(im):
    """The subject without its background, trimmed."""
    from rembg import new_session, remove
    _s.setdefault('s', new_session('isnet-general-use')); o = remove(im.convert('RGB'), session=_s['s'], post_process_mask=True); a = whole(o.getchannel('A').point(lambda v: 0 if v < 12 else v)).filter(ImageFilter.GaussianBlur(.8)); o.putalpha(a); b = a.point(lambda v: 255 * (v > 40)).getbbox()
    if not b or (b[2] - b[0]) * (b[3] - b[1]) < .04 * im.width * im.height: raise ValueError('no clear subject in the photo')
    return o.crop(b)


def back(kind, c, photo=None):
    y, x = np.mgrid[0:H, 0:W].astype('f4'); dx, dy = x - W / 2, y - H * .40; r = np.hypot(dx, dy); th = np.arctan2(dy, dx); c = np.array(c, 'f4')
    if kind == 'photo' and photo: im = ImageOps.fit(photo.convert('RGB'), (W, H), Image.LANCZOS, centering=(.5, .35)); return ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(7))).enhance(.62)
    if kind == 'rays': v = (np.sin(th * 14) > 0) * .55 + .25
    else: q = r * (.105 - r * .000022) + th + 1.5 * np.sin(th * 3 + r * .010) + .9 * np.sin(th * 5 - r * .017); v = (.5 + .5 * np.sin(q)) ** 1.5
    k = np.exp(-(r / 760) ** 2)[..., None]; v = v[..., None]; a = np.stack([np.roll(v[..., 0], s, 1) for s in (-5, 0, 5)], -1); o = c * a * (.10 + .95 * k) + 255 * k ** 7 * .10; o += np.random.default_rng(3).normal(0, 7, (H, W, 1)); return Image.fromarray(np.clip(o, 0, 255).astype('u1'))


def paste(base, im, x, y, c, glow=34):
    """Soft shadow, coloured glow and a thin light edge, then the picture."""
    p = glow * 4; a = Image.new('L', (im.width + 2 * p, im.height + 2 * p)); a.paste(im.getchannel('A'), (p, p))
    for col, rad, amt in (((0, 0, 0), glow * 1.3, 1.1), (tuple(int(v * .6 + 100) for v in c), glow, .85), ((255, 255, 255), 2.2, .55)): m = a.filter(ImageFilter.GaussianBlur(rad)).point(lambda v: min(255, int(v * amt))); base.paste(Image.new('RGB', a.size, col), (x - p, y - p), m)
    base.paste(im.convert('RGB'), (x, y), im.getchannel('A'))


def tone(im, c):
    a = im.getchannel('A'); q = ImageEnhance.Contrast(im.convert('RGB')).enhance(1.10); q = ImageEnhance.Color(q).enhance(1.06); q = q.filter(ImageFilter.UnsharpMask(2.2, 70, 3)); g = np.asarray(q).astype('f4'); edge = np.asarray(ImageChops.subtract(a, a.filter(ImageFilter.GaussianBlur(26)))).astype('f4')[..., None] / 255; g = g + np.array(c, 'f4') * edge * .45; o = Image.fromarray(np.clip(g, 0, 255).astype('u1')).convert('RGBA'); o.putalpha(a); return o


def make(folder, out):
    op = lambda n: next((ImageOps.exif_transpose(Image.open(os.path.join(folder, f))) for f in sorted(os.listdir(folder)) if f.rsplit('.', 1)[0] == n and f.rsplit('.', 1)[1].lower() in ('jpg', 'jpeg', 'png', 'webp')), None)
    st = json.load(open(os.path.join(folder, 'style.json'))) if os.path.exists(os.path.join(folder, 'style.json')) else {}; c = tuple(int(st.get('color', '#d9532c').lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)); main, b = op('main'), op('back')
    if main is None or min(main.size) < 500: raise ValueError('main photo is missing or too small')
    base = back(st.get('bg', 'spiral'), c, b or main)
    if st.get('big'):
        f = ImageFont.truetype(FONT, 100); f.set_variation_by_axes([800, 100]) if hasattr(f, 'set_variation_by_axes') else None; z = int(100 * 980 / f.getlength(st['big'])); z = min(z, 430); f = ImageFont.truetype(FONT, z)
        try: f.set_variation_by_axes([800, 100])
        except OSError: pass
        t = Image.new('RGBA', (W, 520)); ImageDraw.Draw(t).text((W // 2, 260), st['big'], font=f, fill=(255, 255, 255, 255), anchor='mm'); paste(base, t, 0, 20, c, 26)
    if b is not None and st.get('bg') != 'photo':
        if st.get('back') == 'cut': k = tone(cut(b), c); s = min(980 / k.width, 820 / k.height); k = k.resize((int(k.width * s), int(k.height * s)), Image.LANCZOS); paste(base, k, (W - k.width) // 2, 20, c, 40)
        elif st.get('back') == 'full': base = ImageEnhance.Brightness(ImageOps.fit(b.convert('RGB'), (W, H), Image.LANCZOS, centering=(.5, .3))).enhance(.8)
        else: d = 520; k = ImageOps.fit(b.convert('RGB'), (d, d), Image.LANCZOS).convert('RGBA'); m = Image.new('L', (d * 2, d * 2)); ImageDraw.Draw(m).ellipse((4, 4, d * 2 - 4, d * 2 - 4), fill=255); k.putalpha(m.resize((d, d), Image.LANCZOS)); paste(base, k, W - d - 24 if st.get('side') != 'left' else 24, 150, c, 24)
    k = tone(cut(main), c); s = max(min(1060 / k.width, 1120 / k.height), .05); k = k.resize((int(k.width * s), int(k.height * s)), Image.LANCZOS); x = int((W - k.width) * {'left': .0, 'right': 1.0}.get(st.get('pos'), .5)); paste(base, k, x, max(60, 1150 - k.height), c); g = np.random.default_rng(5).normal(0, 4.5, (H, W, 1)); base = Image.fromarray(np.clip(np.asarray(base).astype('f4') + g, 0, 255).astype('u1')); base.save(out, quality=95); return out


if __name__ == '__main__': print(make(*sys.argv[1:3]))
