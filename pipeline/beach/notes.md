# Грязнулька (kind 'beach') — новая модель

Запрос пользователя (30.11.2026): «улучши модель грязнульки, по аналогии с другими модельками (сначала дизайн в чате гпт) в игре. пояснение - грязнулька это типа девушка которая одевается открыто, ведёт себя открыто».

Порядок работы: лист ChatGPT → одобрение → код Blender без Tripo (см. `../mob-vend/notes.md`).

## Что есть сейчас
- `blender/girls.py` → `models/girl_beach.json`; сборка — `buildGirlM`, позы — `GPOSE`/`girlPose`, лицо — `faceTex('beach', …)` (всё в `dev/parts/beer_chars.js`).
- Гламурная блондинка: розовое бандо, джинсовые шорты, золотые украшения. Масштаб 1.08.
- Сохранить суставы: hips, spine, neck, head, Sh/El/Wr, Hip/Kn (l и r), волосы hairC/back/back2/lockL/lockR, пальцы.
- Сохранить выражения лица: scared, happy, wink, blink.
- Роль: тонет за правым бортом, держится за круг, забирается на палубу, с балкона кидает бутылки в босса.

## Границы
Взрослая, за 25. Одежда открытая, но остаётся одеждой, без откровенного контента. Без реальных людей и брендов.

## Промпт листа
Create a single character design reference sheet, landscape 3:2. Subject: "GRYAZNULKA", an adult woman of about 28, the loud glamorous party queen stranded off a luxury yacht sailing a sea of beer, in a satirical soda-themed retro shooter. Comedic helper character: shameless, flirty, extroverted, brash and fearless, throws beer bottles at the boss. Summer club outfit, bold and revealing but always fully worn and non-explicit: hot-pink bandeau top with a gold ring, very short frayed denim shorts with a chunky gold chain belt, sheer leopard-print beach shirt tied open off one shoulder, clear pink platform sandals, big gold hoop earrings, bracelets, oversized sunglasses pushed up on her head, long voluminous bleached-blonde hair with darker roots, long pink nails, heavy lashes, glossy lips, beauty mark, a bottle-cap tattoo on the hip. Beer-foam splashes on her hair and clothes. Confident athletic hourglass figure with natural proportions.
Style (most important): stylized LOW-POLY 3D render in the spirit of retro boomer-shooters — clean faceted polygons, flat shading, chunky readable shapes, crisp hand-painted textures, limited saturated palette, no blur, no photorealism, no soft plastic look.
Layout like a game studio model sheet on a dark background with thin panel borders and monospace labels: header with name and stats; full-body turnaround in a neutral A-pose — FRONT, 3/4 FRONT, SIDE, 3/4 BACK, BACK; panel "FACES" (scared, happy, wink, blink); panel "ACTIONS" (calling for help in beer foam, holding a lifebuoy, throwing a bottle, cheering with hand on hip); panel "DETAILS"; panel "PALETTE" (6 swatches); panel "SILHOUETTE". No real people, no real brand logos, no nudity.

## Лист (30.11.2026, на одобрении)
- Чат: https://chatgpt.com/c/6b0db6e3-8c30-83eb-a5be-3a6161e1ec94, лист `ref/sheet-01.png`.
- При сборке: волосы по костям hairC/back/lock, татуировка на бедре, короткий подол рубашки (подвижные ноги).

## Модель, вторая версия (01.12.2026, на одобрении)
- Первая версия отклонена: «сделай её более качественной… внутренняя часть рубашки не должна быть прозрачной». Затем пользователь: «начни с нуля… тем скилом, которым ты создавал дефолтных мобов», «просто сгенерируй модель по этой развёртке» (лист 01).
- `blender/mob_beach.py` — построена по координатам листа: 1 единица = 100 пикселей листа, рост 4.10, в игре корень ≈ .445. Жёсткие узлы на шарнирах, как у мобов. 30 456 треугольников вместе с четырьмя лицами.
- Пальцы из двух звеньев (lF0 → lF0b …). Лица — узлы face_scared|happy|wink|blink, в игре виден один; без затенения (`NOAO`).
- Рубашка и рукава — замкнутые тела с толщиной, изнанка сплошная (проверено: открытых краёв нет).
- Руки и ноги в покое разведены, как на листе. При подъёме руки сборщик должен вычитать отвод (.34 плечо, .37 локоть), см. `blender/beach_view.py`.
- Виды: `view.jpg`, сверка с листом `compare.jpg`, лица `faces.jpg`. Одобрена 01.12.2026, подключена: `models/mob_beach.json`, `buildGirlB` в `dev/parts/beer_chars.js`.
