# Cover photos
`wanted.json` lists the culture posts: the headline and the exact path to save a photo to.
Commit one photo to that path on `main` and the cover is made by itself. The whole photo fills the cover, no AI. Nothing is added except the fade, the headline and the word Clubs.

- jpg, png or webp, always named `main`. Sharp, best at 1080 x 1350 or more (half of that is the least). Tall photos fit best. No text or watermark on it.
- The headline covers the bottom 40%, so the face or main thing belongs in the upper half.
- `style.json` next to it (optional): `{"x": 0.5, "y": 0.35}` is the part of the photo to keep in the middle, from 0 (left, top) to 1 (right, bottom).

A folder whose photo can't be used is skipped and the post is not drawn. Culture posts stay on hold until `"hold": true` is taken out of the draft.

Every Sunday the Telegram group is asked for the missing photos (`bot/ask.py`): a photo sent as an answer lands here by itself.
