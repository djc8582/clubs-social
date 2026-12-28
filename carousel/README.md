# Clubs carousel kit

Draws @clubs.create carousel slides (1080x1350) from a JSON file.

    pip install playwright pillow
    python render.py example.json out/

- `render.py`: the slide templates. Inner slides were measured against live posts (`samples/carousel-match-test.png`).
- `example.json`: an 8-slide casting post. A culture story is cover, intro, four photo + body pairs, then the two fixed slides (12).
- `samples/`: the finished look to match. `casting-shadow-boxer-*` is the approved direction, with cover options A (01), B and C.

Known gaps:
- The cover headline uses Noto Serif Display as a stand-in. Swap in the real Canva font.
- `assets/fixed-*.jpg` and the clover were captured from a live post, so they are preview quality. Export the originals from Canva.
- `assets/example-photo-cc0.jpg` is by Mitch Nielsen, CC0. It is only there so the example runs. The sample covers use Pexels photos.
- Fonts are under the SIL Open Font License.
