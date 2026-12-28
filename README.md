# instagram

Videos made in code for Instagram.

## Old Tashkent (`old-tashkent/`)

A 3D reconstruction of Tashkent in the early 1870s, about 22 seconds, 16:9, with Uzbek
titles. It is the first part of a film that shows the same places in three times. The plan,
map and sources are in [`old-tashkent/PLAN.md`](old-tashkent/PLAN.md).

![Preview frames](old-tashkent/preview.jpg)

1. **Street**: a winding lane under overhanging trees, a mosque portico, a plank bridge
2. **City wall**: a low crenelated clay wall, one of the twelve gates, gardens, mountains
3. **Kukeldash madrasa**: starts from the photograph of 1871-72 and turns into 3D
4. **Bazaar**: small open shops, raised paths, round reed awnings

The photographs in `old-tashkent/sources/` come from the Turkestan Album (1871-72),
Library of Congress.

### Build

Needs Python 3.13 and ffmpeg.

```bash
cd old-tashkent
python3.13 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
PYTHON=python ./render.sh         # slow: about 35 minutes on 4 CPU cores
python titles_and_music.py
./edit.sh                         # writes build/old-tashkent.mp4
```

| File | What it does |
|---|---|
| `lib.py` | materials, buildings, people, trees, light |
| `scenes.py` | the four scenes and their camera moves |
| `titles_and_music.py` | titles and synthesised music |
| `render.sh`, `edit.sh` | render the frames, assemble the video |

The font is Old Standard, under the SIL Open Font License (`old-tashkent/fonts/OFL.txt`).
