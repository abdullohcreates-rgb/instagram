# instagram

Videos made in code for Instagram.

## Old Tashkent (`old-tashkent/`)

A short 3D draft of Tashkent in the 1860s, about 18 seconds, 16:9, with Uzbek titles.

![Preview frames](old-tashkent/preview.jpg)

1. **Street**: clay houses, an irrigation ditch, a madrasa portal in the distance
2. **City gate**: a flight towards the wall and the roofs behind it
3. **Chorsu bazaar**: awnings, melons, people, the Kukeldash madrasa

The clay wall, the moat, the twelve gates and the madrasa by the bazaar are described in
sources. The exact look of the gate, houses, tiles and the distant mosque is a
reconstruction, not a copy of historical photographs.

### Build

Needs Python 3.13 and ffmpeg.

```bash
cd old-tashkent
python3.13 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
PYTHON=python ./render.sh         # slow: about 25 minutes on 4 CPU cores
python titles_and_music.py
./edit.sh                         # writes build/old-tashkent.mp4
```

| File | What it does |
|---|---|
| `lib.py` | materials, buildings, people, trees, light |
| `scenes.py` | the three scenes and their camera moves |
| `titles_and_music.py` | titles and synthesised music |
| `render.sh`, `edit.sh` | render the frames, assemble the video |

The font is Old Standard, under the SIL Open Font License (`old-tashkent/fonts/OFL.txt`).
