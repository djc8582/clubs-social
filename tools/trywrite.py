"""Covers for the culture drafts from scenes written by hand. Only to look at. -> `try-look` branch"""
import concurrent.futures as cf, datetime as dt, os, shutil, sys
sys.path.insert(0, 'bot'); import cover, images, state
s = state.load(); day = dt.datetime.now(dt.timezone.utc).date().isoformat(); os.makedirs('/tmp/look', exist_ok=True)
LOOK = ('Photograph for the cover of a film magazine, anamorphic 35mm, dramatic but real light, rich saturated colour, sharp subject, fine grain, real scale and texture. One bold idea you understand in a second. Everybody is an unknown person. '
        'No text, letters, logos, flags of clubs, watermarks, famous people, existing film characters, masks or costumes from existing films.')
S = {
 'russo-1': 'Two film directors in plain jackets, seen from behind and large in the frame, stand on a camera crane platform on a colossal blockbuster film set. In front of them a ruined city street the size of a stadium, a sky-high column of green lightning and fire, a thousand extras running, cameras and cranes everywhere.',
 'russo-2': 'The end of the world being filmed: a gigantic skyscraper set tears apart under a boiling green storm sky while cars hang in the air on wires. In the foreground two brothers with headphones around their necks, seen from behind, lean over one tiny monitor, completely calm. Epic superhero film scale, original scene.',
 'russo-3': 'A wall of green fire and debris rolls down a New York avenue on a blockbuster film set at night. Two directors in winter coats stand with their backs to us in the middle of the street, arms folded, tiny camera crew on both sides, enormous scale, embers in the air.',
 'zoolander-1': 'Fashion runway walk-off between two ridiculous male models: one in a shiny snake-print suit, the other in a long white fur coat, frozen nose to nose in the middle of a glossy runway, both pouting with absolute seriousness. A blinding wall of camera flashes behind them, a stunned front row. Comedy, early 2000s glamour.',
 'zoolander-2': 'A male model in an absurd metallic silver suit strikes an overly intense pose at the end of a runway, cheeks sucked in, one eyebrow up, while a second model in a purple velvet suit slides past him on his knees. Hundreds of camera flashes explode, front row jaws dropped. Early 2000s fashion show, funny and glossy.',
 'soccer-1': 'A packed English soccer stadium at night under floodlights and light rain. In the middle of the wet green pitch, seen from behind and large in the frame, a lone coach in a plain navy tracksuit holds a brown American football under one arm, facing a full squad of confused soccer players. A soccer ball at his feet.',
 'soccer-2': 'Low camera on wet grass: a soccer ball rests on the centre spot of a packed English stadium at dusk, and an old grey video game controller lies tangled in its own cable against the ball. Floodlights flare, tens of thousands of fans in soft focus, steam off the pitch.',
 'soccer-3': 'Inside the tunnel of an English soccer stadium, a soccer team in plain red and blue kit jumps in a roaring group hug around their laughing coach in a plain tracksuit and visor, seen from behind, the bright green pitch and floodlit crowd glowing at the end of the tunnel.'}
def one(k):
    p = images.make(S[k], 'cover', images.NEW, s, day, LOOK); shutil.copy(p, '/tmp/look/%s.jpg' % k); shutil.copy(p, '/tmp/look/' + os.path.basename(p)); print('RESULT', k, os.path.basename(p), flush=True)
with cf.ThreadPoolExecutor(4) as ex:
    for f in [ex.submit(one, k) for k in S]:
        try: f.result()
        except Exception as e: print('RESULT NO', type(e).__name__, str(e)[:300])
