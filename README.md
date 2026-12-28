# instagram

Videos made in code for Instagram.

## Old Tashkent (`old-tashkent/`)

A 3D reconstruction of old Tashkent, about 21 seconds, 16:9, with Uzbek titles. It is the
first part of a film that shows the same places in three times. The plan, map and sources
are in [`old-tashkent/PLAN.md`](old-tashkent/PLAN.md).

![Preview frames](old-tashkent/preview.jpg)

1. **Kukeldash madrasa**: starts from the photograph of 1871-72 and turns into 3D
2. **Street**: a winding lane under overhanging trees, a mosque portico, a plank bridge
3. **Bazaar**: small open shops, raised paths, round reed awnings
4. **Kalkauz canal, summer 1916**: houses over the water, plank bridges, a mill wheel

The photographs in `old-tashkent/sources/` come from the Turkestan Album (1871-72),
Library of Congress. Textures, sky, trees and props come from [Poly Haven](https://polyhaven.com)
and the body mesh from [MakeHuman](https://github.com/makehumancommunity/mpfb2), all CC0.

### Build

Needs Python 3.13, curl and ffmpeg.

```bash
cd old-tashkent
python3.13 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python get_assets.py              # about 380 MB into build/assets
PYTHON=python ./render.sh         # slow: up to 2 hours on 4 CPU cores
python titles_and_music.py
./edit.sh                         # writes build/old-tashkent.mp4
```

| File | What it does |
|---|---|
| `scenes.py` | the scenes and their camera moves |
| `lib.py` | buildings, props and shared helpers |
| `real.py` | photo-scanned materials, sky, trees, water |
| `folk.py` | clothed people and their walk |
| `tween.py` | fills the frames between the clean key frames |
| `get_assets.py` | downloads the free textures and models |
| `titles_and_music.py` | titles and synthesised sound |
| `render.sh`, `edit.sh` | render the frames, assemble the video |
