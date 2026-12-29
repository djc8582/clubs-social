"""Covers from scenes written by hand. Only to look at. -> `try-look` branch"""
import concurrent.futures as cf, datetime as dt, os, shutil, sys
sys.path.insert(0, 'bot'); import images, state, stock
s = state.load(); day = dt.datetime.now(dt.timezone.utc).date().isoformat(); os.makedirs('/tmp/look', exist_ok=True)
S = {
 'boxer-1': 'A skinny amateur boxer in a robe that is too big for him throws a clumsy jab on an empty New York rooftop at night. One hard lamp throws his shadow onto the tall brick wall behind him, and the shadow is gigantic, three storeys high and looks like a champion. He looks up at it, a little worried.',
 'boxer-2': 'A lone boxer in a satin robe and red gloves sits hunched on a small corner stool in the middle of an empty New York subway platform at night, as if between rounds. Green fluorescent light, wet tiles, a train blurring past behind him.',
 'florida-1': 'A person in a cheap baggy alligator costume, holding a briefcase, waits alone at a bus stop on a palm-lined Florida road at sunset. Pink and orange sky, long shadows, empty road, completely serious.',
 'florida-2': 'A man in a full business suit and tie floats on an inflatable ring in the glowing turquoise pool of an old Florida motel at dusk, calmly reading a stack of script pages. Pink neon on the water, palm trees black against a violet sky.',
 'exist-1': 'A man in a rumpled suit sits alone at a small kitchen table with a cup of coffee, and the table stands in the middle of an empty New York avenue at dawn. Steam rises from a manhole beside him, traffic lights glow red far down the street, he stares ahead.',
 'exist-2': 'Seen from the dark street through the big window of a New York laundromat at night: one man in a suit sits on a plastic chair, staring into a single spinning dryer as if it had the answer. Cold green light inside, wet black pavement outside.',
 'rock-1': 'A tiny packed New York basement club: a singer with an electric guitar as a sharp black silhouette against a wall of blazing red light and thick smoke, one arm up, the hands of the crowd black in the foreground.',
 'rock-2': 'An empty Brooklyn warehouse at night with one drum kit and one synthesizer standing in the middle of the concrete floor, cut by a single beam of cold blue light through haze. A lone figure walks toward them out of the dark.'}


def one(k):
    p = images.make(S[k], 'cover', images.NEW, s, day, stock.FILM); shutil.copy(p, '/tmp/look/%s.jpg' % k); shutil.copy(p, '/tmp/look/' + os.path.basename(p)); print('RESULT', k, os.path.basename(p), stock.bar(p, k)[2], flush=True)


with cf.ThreadPoolExecutor(4) as ex:
    for f in [ex.submit(one, k) for k in S]:
        try: f.result()
        except Exception as e: print('RESULT NO', type(e).__name__, str(e)[:300])
