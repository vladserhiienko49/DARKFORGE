# DARKFORGE — THE WORLD AWAKENS: звіт

## Фінальне відео
- `output/DARKFORGE_THE_WORLD_AWAKENS_tiktok.mp4` — версія для TikTok (86 МБ, у git).
- `output/DARKFORGE_THE_WORLD_AWAKENS.mp4` — майстер CRF 16 (181 МБ, не в git через ліміт GitHub 100 МБ; перезбирається `assemble.sh`).
- 1080×1920, 30 fps, 1335 кадрів, 44.5 с, H.264 High + AAC 320 kb/s 48 kHz, −13.4 LUFS, true peak −1.0 dBFS.

## Джерела
| Що | Шлях |
|---|---|
| Blender-сцена (світ, лицар, риг, анімація, cloth, титри, камера) | `blender/darkforge_world.blend` |
| Збірка сцени з нуля | `blender/build.py` (+ `common.py`, `world.py`, `knight.py`, `anim.py`) |
| Рендер | `blender/render.py` |
| Експорт камери для пост-обробки | `blender/camera.json` |
| Пост-обробка (туман, god rays, bloom, AgX, апскейл, grain) | `post/post.py` |
| Озвучка (Kokoro-82M, офлайн) | `audio/vo.py` → `audio/vo/l00–l13.wav` |
| Музика (MIDI + FluidSynth, FluidR3_GM) | `audio/music.py` → `audio/music.mid`, `audio/music_raw.wav` |
| SFX + мікс | `audio/mix.py` → `audio/mix.wav`, `audio/music_stem.wav`, `audio/sfx_stem.wav`, `audio/vo_stem.wav` |
| Фінальна збірка | `assemble.sh EXR_DIR FRAMES_DIR` |
| Шрифт | `assets/fonts/Cinzel-*.ttf` (OFL) |

Моделі й текстури — процедурні всередині `.blend` (PBR-шейдери лицаря, трава/квіти/ліс через Geometry Nodes). Сплачених асетів немає.

## Чесні обмеження
- Рендер Cycles CPU у 720×1280 (5 spp + denoise), апскейл Lanczos до 1080×1920 — не нативний 1080p (час рендеру ~4.9 год на 4 ядрах).
- Лицар змодельований процедурно з примітивів — стилізований, не скан і не AAA-модель.
- Між сценами є жорсткі склейки (12.0 с, 22.0 с) і невеликий jump cut на 5.0 с.
- AI-відеогенератори не використовувались.
- GitHub-посилання не показане: `GITHUB_URL = ""` у `blender/anim.py` (якщо заповнити й перебудувати сцену — з'явиться 3D-рядок з адресою).

## QC
- Тривалість, роздільність, fps, кодеки — перевірено ffprobe; декодування без помилок.
- Скан усіх EXR: без NaN, без чорного неба (кадри 538–542 перерендерено після фіксу титрів).
- Озвучка синхронна з титрами (±0.1 с).
- Відео не публікувалось.
