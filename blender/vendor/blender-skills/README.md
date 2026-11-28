# blender-skills (вендорено)

Источник: https://github.com/EL4CTEO/blender-skills (MIT, см. LICENSE), коммит ab601e27a247c18773924188eb580f81c561b249,
скилл `skills/blender-character-rigging/scripts/` + `shared/_bpyx.py`. Файлы не правлены.

- `bind_mesh.py` — привязка меша к скелету: веса «тепловым» методом, при неудаче — через воксельный прокси, чистка до 4 влияний.
- `rig_check.py` — проверка скелета и весов (непривязанные вершины, >4 влияний, нормировка, симметрия).
- `stress_poses.py` — экшен QA_Stress с крайними позами (руки вверх, локти, приседание, поворот корпуса).

Используются из `blender/altushka_rig.py` (импортом модулей внутри Blender).
