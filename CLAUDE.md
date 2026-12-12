# ULTRAGAS — заметки для Claude Code

Браузерный шутер в духе ULTRAKILL на тему колы. **Перед работой прочитай `dev/CHAT_CONTEXT.md`** — контекст прошлой переписки с пользователем. Вся игра — один файл `index.html` (three.js r128 из CDN, без сборщика). Отвечать пользователю по-русски.

## Где что лежит
- `index.html` — игра целиком. Её же отдаёт GitHub Pages (https://nicktort-17.github.io/ultragaz/).
- `models/*.json` — glTF-модели (пушки, Пепсштейн, Бамбун, девушки и т.д.), `models/*.glb` — их бинарные версии.
- `models/js/*.js` — копии моделей в виде скриптов для запуска игры двойным кликом по `index.html` (file://: Chrome блокирует XHR к `.json`). Грузит их `ugModel()` в `index.html` — все модели загружать только через неё. После любого изменения `models/*.json` запускать `python dev/tools/models_js.py` (`--check` — проверка свежести; `pep2json.py` вызывает его сам).
- `blender/*.py` — скрипты Blender, которые генерируют модели; экспорт в `models/` (см. `dev/tools/pep2json.py`).
- `blender/mob_*.py` — базовые враги и снаряды без Tripo: `python blender/mob_build.py [vend|drone|golem|can|jelly|keto|banan|bambun|shots|broker|ticker|collector]` (рисованный атлас → Blender → `%TEMP%/ug_mob`), листы дизайна — `pipeline/mob-*`. Позы второй пачки — `dev/parts/mob_anims.json`, GIF-превью — `python blender/mob_anim.py [имя]`.
- `blender/guns_v6.py` — оружие 2–4 в стиле Шипучки (берёт примитивы из `shipuchka_v4.py`); вид в руках без запуска игры — `blender/guns_fp.py`; заметки — `pipeline/guns/notes.md`.
- `art/` — исходные картинки.
- `.claude/skills/ug-model-gen/` — скилл `/ug-model-gen <описание>`, **основной способ делать модели**: лист ChatGPT → одобрение → модель и анимации кодом в Blender (`mob_lib`, `mob_tex`) → blender-asset-qa → одобрение → игра. Tripo не использовать, если пользователь прямо не попросит.
- `.claude/skills/gen-model/` — скилл `/gen-model <описание>`: новая модель через ChatGPT (общий лист → виды по частям) → Tripo Multiview HD → `dev/tools/glb_check.py` (отчёт/чистка/рендер в Blender) → `dev/tools/glb_import.py` (в `models/`).
- `pipeline/<модель>/` — рабочие файлы конвейера моделей (референсы ChatGPT, 4 вида, сырые модели Tripo, заметки). Код на эту папку НЕ ссылается и не должен: итог копируется в `models/`. Сырые модели (*.glb и т.п.) — в .gitignore. См. `pipeline/README.md`.
- `dev/parts/` — исходники крупных подсистем и патч-скрипты, которыми они вклеиваются в `index.html`:
  - `story.js` — двери/шлюзы, ход уровней; `island.js`, `isle_terrain.js`, `isle_veg.js`, `isle_props.js` — остров L4; `pep.js` — босс Пепсштейн (модель и анимации — `pep2.js`, его вклеивает `patch_pep.py`); `beer_*.js` — L3 и т.д.
  - `patch_isle.py`, `patch_story.py`, `patch_pep.py`, … — вырезают регион-маркер в `index.html` и вставляют свежий код из соответствующих `.js`. Они идемпотентны.
  - `debug_room.js` + `patch_debug.py` — дебаг-комната аркады и панель отладки (` / F7 — панель, F8 — стоп-время, F9 — телепорт). Тест — `dev/tools/dbgroom.py`.
  - `director.js` + `patch_director.py` — модель Генерального директора из Tripo (визор-лицо, двигатели, нимб, анимации, бурлящий резервуар по HP); модель готовит `blender/director_prep.py`.
  - `exch_world.js` + `exch_foes.js` + `patch_exch.py` — уровень 5 «Чёрный понедельник» (биржа): столбы-график, гонг, враги, босс «Бык и Медведь», побег на цепи. Запускать перед mobs. Модели — `blender/exch_mobs.py`, `exch_boss.py` (библиотека `exch_lib.py`), карточка `art/l5.jpg` — `exch_art.py`.
  - `mobs.js` + `patch_mobs.py` — модели и анимации базовых врагов (автомат, дрон, голем). Запускать последним, после exch.
  - `guns5.js` + `patch_guns.py` — оружие 2–4 во вьюмодели. Запускать после mobs.
  - `cast.js` + `patch_cast.py` — Банкобот, рука от первого лица и Царица из Blender (`blender/mob_hero|fist|queen.py`). Запускать после guns.
  - `l1_gen.py` → `l1_map.json` (и свет `l1` в `vibe.json`), `l1.js` + `patch_l1.py` — уровень 1, девять локаций; структура — `pipeline/l1/plan.md`. Арену карусели не двигать (Директор, `gz.js`). Запускать после l4, перед retro.
  - `l2_gen.py` → `l2_map.json`, `l2.js` + `syr.js` (сироп) + `patch_l2.py` — уровень 2; генератор сам проверяет карту (дыры, проходимость, появления, мерцание). Детали — `blender/l2_kit.py`, вид без игры — `l2_view.py`, сироп — `syr_view.py`. Запускать после cast.
  - `l3_gen.py` → `l3_map.json`, `l3.js` + `sea.js` (море пива, вал, бассейн) + `patch_l3.py` — уровень 3, яхта; генератор проверяет карту через `lvl_check.py`. Детали — `blender/l3_kit.py`, вид без игры — `l3_scene.py` + `sea_view.py`, вал и бассейн — `sea_parts.py`. Запускать после l2, перед retro.
  - `l4_gen.py` → `l4_map.json`, `l4.js` + `isle_water.js` (море, бассейн, ручей, водопад, небо) + `patch_l4.py` — уровень 4, остров; генератор проверяет карту. Рельеф в `l4_gen.py` — копия `isleHeight`, менять вместе. Детали — `blender/l4_kit.py`, вид без игры — `l4_scene.py` + `isle_view.py`. Запускать после l3, перед retro.
  - `l5_gen.py` → `l5_map.json` — карта биржи, генератор её проверяет; сборка и механики — в `exch_world.js` (patch_exch). Детали — `blender/l5_kit.py`, вид без игры — `l5_scene.py` + `vibe_view.py`.
  - Грязнулька: `blender/mob_beach.py` → `models/mob_beach.json`, сборка в игре — `buildGirlB` в `beer_chars.js`; виды и позы без игры — `blender/beach_view.py`.
  - `retro.js` + `patch_retro.py` — текстуры окружения (честные материалы, чистый рисунок); пакет `models/textures.js` собирает `python dev/tools/tex_juicy.py [папка]`. Запускать перед glow.
  - `glow.js` + `vibe.json` + `patch_glow.py` — свет и цвет карт: палитра каждой карты в `vibe.json`, запечённая сетка света, цветокоррекция. Вид без игры — `blender/vibe_view.py`. Запускать последним.
  - `patch_style.py` (метр стиля «бутылка»), `patch_capdial.py` (циферблат крышечек на Шипучке), `patch_blue.py` (синие враги острова) — правят `index.html` напрямую.
  - `NOTES.md` — журнал изменений и устройство систем. Читать перед крупной правкой.
- `dev/tools/` — тесты и утилиты на Playwright (Chrome + swiftshader):
  - `prep2.py` — делает тестовую копию игры с хуками (`window.__eval`, `__ug`, `__dt`, `__norender`) в `dev/.srv`; `srv.py` — поднимает её на порту 8765 (`--stop` — остановить, `--fg` — в текущем окне).
  - `base.py` — открыть страницу; `tour.py views.json out.jpg` — скриншоты карты (`[имя,x,y,z,yaw°,pitch°]`, y ≥ 100 → высота от рельефа);
  - `dirshot.py` (состояния Директора и резервуар крупно), `dirfight.py` (живой бой с Директором), `dirdeath.py` (взрыв «Ликвидация»), `dirfinale.py [noparry]` (финал: голова-пробка, парирование, крушение в карусель, обломки не в стенах);
  - регрессии: `l4flow.py`, `flowexit.py`, `pepsim.py`, `pep9.py`, `coop3.py`, `bluechk.py`, `smshot.py`, `cdshot.py`, `fountchk.py`, `audit.py` и др.

## Граф кода (graphify)
Для вопросов «кто вызывает функцию», «что затронет правка», «как связаны A и B» по коду игры — сначала граф, потом чтение нужных строк:
1. `python dev/tools/graph.py` — собрать/обновить (~25 с; после любой правки `index.html`, а также если `graphify-out/` ещё нет).
2. `graphify explain "ugModel()"`, `graphify path "a()" "b()"`, `graphify query "<вопрос>"` — из корня репозитория. Номера строк `index_html.js:L…` = строки `index.html`.
- Граф видит только скрипт из `index.html`. Связи через глобальные переменные в нём отсутствуют; повторные вызовы одной функцией записаны один раз — для полного списка мест использовать поиск по тексту.
- Не запускать `/graphify .` и `graphify extract .` по всему репозиторию: затрут этот граф графом без кода игры. `graphify-out/` в .gitignore. Если команды `graphify` нет — работать поиском, ничего не ставить.

## Пути и тестовое окружение
Все пути — в `dev/ugenv.py` (скрипты подключают его первой строкой; переопределяются переменными `UG_INDEX`, `UG_OUT`, `UG_CHROME`, `UG_PORT`, `UG_THREE`…):
`INDEX` = `index.html` в корне, `PARTS`/`TOOLS` = `dev/parts`/`dev/tools`, `MODELS` = `models/`, `SRV` = `dev/.srv` (тестовая копия), `OUT` = `dev/out` (скриншоты, листы `pt/`, `tour/`; в .gitignore), `CHROME` — установленный Chrome, `BLENDER` — blender.exe (сейчас Steam-версия 5.3 на D:), `TMP` — системный temp (вывод Blender-скриптов).
`ugenv` также ставит `open()` по умолчанию в UTF-8 без перевода строк (на Windows иначе cp1251 и `\r\n`). `.gitattributes` держит LF в рабочей копии — патчи ищут якоря с `\n`.
Нужно: Python 3.12 + `pip install playwright` (браузер не качать — берётся установленный Chrome). three.js по умолчанию грузится с CDN (нужен интернет); для офлайна — `npm i three@0.128.0` в `dev/tools` (подхватится сам).
Параллельные сессии — каждая на своём порту (`UG_PORT=8766` и т.д.), иначе тесты попадут в чужую `dev/.srv`.
`UG_GPU=1` — рендер на видеокарте вместо swiftshader, `UG_HEADED=1` — видимое окно браузера.

Запуск тестов (из корня репозитория):
```
python dev/tools/prep2.py      # после каждой правки index.html
python dev/tools/srv.py
cd dev/tools && python l4flow.py && python flowexit.py
python tour.py sweep.json ../out/tour/sweep.jpg 640
```
Рабочий порядок: правишь `dev/parts/*.js` → `python dev/parts/patch_*.py` → `prep2.py` → тесты/скриншоты → коммит.
Проверить патч, не трогая игру: `UG_INDEX=<копия> python dev/parts/patch_x.py`, затем сравнить с `index.html`.

Патчи, которые правят `index.html` напрямую (`patch_blue/style/capdial`), могут менять код внутри регионов STORY/BEER/ISLE/PEP/GZ. После такой правки перенеси её в соответствующий `.js`, иначе следующий `patch_story`/`patch_beer` её сотрёт. Проверка: каждый `patch_*.py`, запущенный на копии `index.html`, должен дать файл байт в байт (сейчас так для всех десяти, вместе с director и debug).

## Параллельные сессии
Работа разделена по сессиям Claude: «3D модели» (персонажи/модели через `/gen-model`, `pipeline/`, `models/`, `blender/`, модули персонажей) и «Уровни» (карты, механики, отладка — в своей git-копии/worktree). Правила:
- Перед каждым push: `git pull --rebase origin main`. Если конфликт в `index.html` — не сливать руками: взять свою версию исходников (`dev/parts/*.js`), затем перезапустить все `patch_*.py` по порядку (story, beer, isle, gz, pep, blue, style, capdial, director, debug, …) — `index.html` целиком собирается из исходников. Конфликты в `dev/parts/*.js` решать по смыслу.
- Не трогать чужие зоны без нужды: модели/риги — сессия моделей; уровни и общая логика — сессия уровней. Общие файлы (`index.html`, `NOTES.md`, `CLAUDE.md`) — короткими коммитами.

## Правила проекта
- Никаких логотипов Coca-Cola/Pepsi и маскота Pepsi; Пепсштейн — строго сатира на корпорацию-монополиста газировки.
- Никаких фото реальных людей. Персонажи — взрослые, без откровенного контента.
- Проект некоммерческий; текстуры не должны быть мыльными.
- Новые модели показывать пользователю на согласование.
- Коллизии: `solid(x,y,z,w,h,d)` (y — низ), `boxes` перебираются каждый шаг движения — держать их число небольшим. Рельеф острова — `TERR.h(x,z)` (с учётом камней).
- **Запрет пользователя (30.11.2026): не запускать невидимые тесты** — headless и фоновые прогоны Playwright/swiftshader грузят процессор ПК. Касается всех сессий и субагентов. Прогон — только когда пользователь сам попросит. Всё выше про запуск тестов — справка, а не указание запускать.
- После правок проверять статически: `node --check`, патчи на копии `index.html` байт в байт, `models_js.py --check`, `node --expose-internals dev/tools/undef.js` (необъявленные имена; `Peer`, `unescape`, `__ugBegin`, `eval` — норма); в отчёте писать, что в игре не проверено.
