# Cover photos
Put photos in `data/covers/<post id>/` and the cover is made by itself (for example `data/covers/culture-russo/`).
- `main.jpg`: the person or thing in front. It is cut out. Sharp, at least 1000 px.
- `back.jpg` (optional): goes behind it.
- `style.json` (optional): `{"color": "#2fbf4a", "bg": "spiral" | "rays" | "photo", "back": "circle" | "cut" | "full", "side": "left" | "right", "pos": "left" | "right", "big": "$600M"}`

png and webp work too. A folder whose photos can't be used is skipped and the post is not drawn. Culture posts stay on hold until `"hold": true` is taken out of the draft.
