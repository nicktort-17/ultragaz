# Оружие 2–4 в стиле Шипучки: те же примитивы и материалы (shipuchka_v4.py), гладкие тела, фаски, лак, хром, стекло. Метры, дуло в −Y, +X — левая сторона.
#   blender -b --factory-startup -P blender/guns_v6.py -- <папка> shaker|mentos|gazyava
# Подвижные узлы — пустышки с шарниром (grp); остальное сливается по материалам. Рукоять и скоба — отдельные меши с русскими именами (их ищет setupGun).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(HERE, 'shipuchka_v4.py'), encoding='utf8').read().split('def shipuchka():')[0])
from mathutils import Matrix
OUT, GUN = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(OUT, exist_ok=True)
M.update(dict(alu=mat('Алюминий', '#b9bec4', .9, .28), mintE=mat('Мятная эмаль', '#4fc9ae', .05, .3, coat=.6), syrup=mat('Сироп', '#ff9a1e', 0, .2, emit=.8), ledr=mat('Свечение красное', '#ff3a2a', 0, .4, emit=2), ledm=mat('Свечение мятное', '#5affe0', 0, .4, emit=2), scr=mat('Экран', '#06140f', 0, .2),
              sugar=mat('Свечение сахар', '#ffe2a8', 0, .5, emit=1.6), sglass=mat('Стекло сифона', '#dfe8e6', 0, .03, trans=.95), colaG=mat('Кола живая', '#4a1a0a', 0, .08)))
D2R = math.pi / 180; p = root(GUN); C, S = math.cos, math.sin


def grp(name, loc, fn, rot=(0, 0, 0), extra=None):
    """узел с шарниром: всё, что построит fn, переезжает в него"""
    old = set(bpy.data.objects); fn(); e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); loc = Vector(loc); e.parent = p; e.location = loc
    for o in [o for o in bpy.data.objects if o not in old and o is not e and o.parent is p]: o.parent = e; o.location = o.location - loc
    e.rotation_euler = rot
    if extra: e['path'] = extra
    return e


def point(name, loc): e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.parent = p; e.location = loc


def ring(n, r, w, y, m, x=0, z=0, v=48): cyl(n, r, w, (x, y, z), M[m], p, (X, 0, 0), v=v, bevel=min(.002, w * .25))


def can_(n, x, z, y0, y1, r, m):
    """алюминиевая банка вдоль Y: закатанные края, лакированный бок"""
    lathe(n + ' край', [(0, y0 + .003), (r * .74, y0 + .003), (r * .80, y0), (r * .86, y0), (r * .88, y0 + .003), (r * .86, y0 + .006), (r * .985, y0 + .014)], M['alu'], p, (x, 0, z)); lathe(n + ' край2', [(0, y1 - .003), (r * .74, y1 - .003), (r * .80, y1), (r * .86, y1), (r * .88, y1 - .003), (r * .86, y1 - .006), (r * .985, y1 - .014)], M['alu'], p, (x, 0, z)); lathe(n, [(r * .97, y0 + .0135), (r, y0 + .016), (r, y1 - .016), (r * .97, y1 - .0135)], M[m], p, (x, 0, z))


def clampY(n, y, r, x=0, z=0, w=.009, a=90):
    """хомут с винтом"""
    ring(n, r + .0016, w, y, 'gray2', x, z); d = (C(a * D2R), S(a * D2R)); box(n + ' замок', (.014, w * .9, .009), (x + d[0] * (r + .005), y, z + d[1] * (r + .005)), M['gray'], p, (0, (90 - a) * D2R, 0), .002); cyl(n + ' винт', .0026, .02, (x + d[0] * (r + .006), y, z + d[1] * (r + .006)), M['chrome'], p, (0, (90 - a) * D2R + X, 0), v=12, bevel=0)


def bottle_(n, c, L, r, yaw=0, up=False, tail=True):
    """прямая бутылочка: стекло, кола, красный поясок, крышка. up — стоит вертикально, иначе горлышком вперёд (−Y)"""
    T = lambda o: None; prof = [(0, 0), (r * .9, 0), (r, .05 * L), (r, .55 * L), (r * .9, .64 * L), (r * .45, .78 * L), (r * .36, .88 * L), (r * .36, .95 * L), (0, .95 * L)]; q = [(0, .03 * L), (r * .86, .03 * L), (r * .86, .52 * L), (r * .7, .62 * L), (0, .62 * L)]
    res = [lathe(n, [(a, -b) for a, b in prof], M['dglass'], p, segs=32), lathe(n + ' кола', [(a, -b) for a, b in q], M['cola'], p, segs=28), lathe(n + ' поясок', [(r * 1.015, -.22 * L), (r * 1.03, -.23 * L), (r * 1.03, -.42 * L), (r * 1.015, -.43 * L)], M['red'], p, segs=32), tor(n + ' венчик', r * .37, r * .07, (0, -.93 * L, 0), M['dglass'], p, (X, 0, 0))]
    k = cap(n + ' крышка', (0, -.955 * L, 0), (X, 0, 0), p, r * .46 / .032); res.append(k); R = Matrix.Rotation(-X if up else 0, 4, 'X')
    for o in res: o.matrix_local = Matrix.Translation(c) @ R @ o.matrix_local


def rail(y0, y1, z, w=.022):
    ln = y1 - y0; box('Верхняя планка', (w, ln, .011), (0, (y0 + y1) / 2, z), M['gray2'], p, bevel=.003); box('Красная вставка планки', (.007, ln * .6, .003), (0, (y0 + y1) / 2, z + .0062), M['red'], p, bevel=.001); box('Целик', (.02, .008, .011), (0, y1 - .01, z + .009), M['gray2'], p, bevel=.002)


def gauge_small(x, y, z):
    s = 1 if x > 0 else -1; cyl('Манометр', .0115, .008, (x, y, z), M['gray2'], p, (0, X, 0), v=32, bevel=.0015); cyl('Циферблат', .0095, .0015, (x + s * .0045, y, z), M['face'], p, (0, X, 0), v=32, bevel=0)
    grp('ndl', (x + s * .0056, y, z), lambda: box('Стрелка малая', (.0012, .0014, .008), (x + s * .0056, y, z + .0025), M['needle'], p, bevel=0))


def frame(y0, y1, w=.040, z=-.067, h=.018): box('Рама', (w, y1 - y0, h), (0, (y0 + y1) / 2, z), M['gray2'], p, bevel=.004)


def handle():
    """рукоять, скоба и крючок — как у Шипучки"""
    top, bot = Vector((0, .098, -.062)), Vector((0, .132, -.192)); N = 16; secs = []
    for k in range(N): t = k / (N - 1); c = top.lerp(bot, t); g = .0045 * (.5 - .5 * C(t * 6 * math.pi)) if .08 < t < .9 else 0; secs.append(rrect(c.x, c.y, c.z, .019, .033 + .004 * S(t * math.pi), 3.0, 32, front=-g))
    loft('Рукоять', secs, M['leather'], p)
    for t in (.25, .58): c = top.lerp(bot, t); box('Насечка рукояти', (.04, .036, .007), (0, c.y + .008, c.z), M['leather'], p, bevel=.002)
    ps = []
    for t, k in ((.965, 1.0), (1.0, 1.06), (1.07, 1.06), (1.09, .98)): c = top + (bot - top) * t; ps.append(rrect(c.x, c.y, c.z, .019 * k, .033 * k, 3.0, 32))
    loft('Затыльник', ps, M['gray2'], p); cap('Крышка затыльника', top + (bot - top) * 1.095, (math.pi - .25, 0, 0), p, .5)
    hose('Спусковая скоба', [(0, .012, -.074), (0, .012, -.092), (0, .018, -.104), (0, .032, -.112), (0, .052, -.113), (0, .07, -.108), (0, .084, -.096), (0, .092, -.08)], .0045, M['gray2'], p)
    grp('trigger', (0, .04, -.072), lambda: box('Спусковой крючок', (.008, .008, .028), (0, .045, -.083), M['gray'], p, (-18 * D2R, 0, 0), .003))


if GUN == 'shaker':
    Z = .016
    for s in (1, -1):      # два ствола из банок
        x = s * .0235; can_('Банка ствола А', x, Z, -.262, -.150, .0225, 'red'); can_('Банка ствола Б', x, Z, -.152, -.030, .0225, 'white'); lathe('Дульце', [(.0125, -.258), (.0125, -.268), (.0165, -.272), (.018, -.268), (.018, -.258)], M['chrome'], p, (x, 0, Z), 36); cyl('Канал ствола', .0122, .004, (x, -.266, Z), M['bore'], p, (X, 0, 0), v=28, bevel=0)
    for y in (-.205, -.152, -.052): box('Стяжка', (.104, .010, .050), (0, y, Z), M['gray2'], p, bevel=.018); cyl('Винт стяжки', .003, .02, (0, y, Z + .026), M['chrome'], p, (0, X, 0), v=12, bevel=0)
    hose('Пружина стрейнера', [((.0235 + .0255 * max(0, 1)) * (1 if C(t) > 0 else -1) * min(1, abs(C(t)) * 1.35) + 0, -.258 + t / 6.283 * .0075, Z + S(t) * .0255) for t in [i / 26 * 6.283 for i in range(26 * 6)]], .0015, M['chrome'], p)
    # ресивер — барный шейкер
    lathe('Шейкер', [(0, -.036), (.044, -.036), (.050, -.030), (.0515, -.012), (.0505, .075), (.052, .077), (.052, .084), (.050, .086), (.046, .108), (.036, .134), (.026, .148), (.0, .148)], M['alu'], p, (0, 0, .010), 64)
    lathe('Красный пояс', [(.0508, .050), (.0522, .052), (.0520, .070), (.0506, .072)], M['red'], p, (0, 0, .010), 64); tor('Шов шейкера', .0517, .0016, (0, .081, .010), M['gray2'], p, (X, 0, 0)); lathe('Колпак', [(0, .142), (.025, .142), (.0285, .147), (.0285, .166), (.024, .174), (.0, .176)], M['white'], p, (0, 0, .010), 48); tor('Кольцо колпака', .0285, .0018, (0, .150, .010), M['gray2'], p, (X, 0, 0)); cap('Крышка колпака', (0, .1775, .010), (-X, 0, 0), p, .42)
    rail(-.05, .06, .068); box('Мушка', (.005, .009, .012), (0, -.235, Z + .030), M['gray2'], p, bevel=.002); cap('Мушка-крышка', (0, -.240, Z + .040), (X, 0, 0), p, .18)
    # окно с сиропом слева-сверху, видно из-за плеча
    def win():
        box('Рамка окна', (.010, .070, .036), (.0495, .012, .010), M['gray2'], p, bevel=.004); box('Дно окна', (.004, .060, .027), (.0530, .012, .010), M['bore'], p, bevel=.002)
        for k in range(5): cyl('Лампа уровня', .0016, .002, (.0552, -.012 + k * .012, .0260), M['ledr'], p, (0, X, 0), v=12, bevel=0)
    W = grp('window', (0, 0, .010), win)
    old = p; p = W; inner = []
    def sub(name, loc, fn):
        o_ = set(bpy.data.objects); fn(); e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.parent = W; e.location = Vector(loc) - W.location
        for o in [o for o in bpy.data.objects if o not in o_ and o is not e and o.parent is W]: o.parent = e; o.location = o.location - Vector(loc)
    sub('syrup', (.0552, .012, -.003), lambda: box('Сироп в окне', (.0022, .057, .015), (.0552, .012, .0045), M['syrup'], p, bevel=.0008)); sub('foam', (.0552, .012, .012), lambda: box('Пена в окне', (.0024, .057, .004), (.0553, .012, .014), M['foam'], p, bevel=.001))
    sub('pane', (.0575, .012, .010), lambda: box('Стёклышко', (.0016, .061, .028), (.0575, .012, .010), M['pet'], p, bevel=.0006)); p = old; W.rotation_euler = (0, -24 * D2R, 0)
    gauge_small(.0525, .095, -.004); hose('Шланг манометра', [(.050, .098, -.014), (.052, .085, -.030), (.048, .060, -.044), (.036, .040, -.052)], .0028, M['hose'], p)
    for s in (1, -1): hose('Трубка', [(s * .012, -.03, .064), (s * .032, -.045, .058), (s * .045, -.062, .046), (s * .046, -.08, .032)], .0024, M['hose'], p)
    # трубчатый магазин, помпа
    cyl('Труба магазина', .0105, .200, (0, -.135, -.030), M['gray2'], p, (X, 0, 0), v=32, bevel=.001); cap('Заглушка магазина', (0, -.237, -.030), (X, 0, 0), p, .40)
    def pump():
        box('Цевьё', (.058, .096, .036), (0, -.135, -.034), M['white'], p, bevel=.011); box('Вставка цевья', (.060, .070, .009), (0, -.135, -.036), M['red'], p, bevel=.003)
        for k in range(4): box('Ребро цевья', (.0615, .006, .031), (0, -.165 + k * .020, -.036), M['gray2'], p, bevel=.0025)
    grp('pump', (0, -.135, -.034), pump); box('Короб', (.046, .120, .032), (0, .030, -.042), M['white'], p, bevel=.006); frame(-.045, .125); box('Стойка', (.036, .04, .04), (0, .080, -.050), M['gray2'], p, bevel=.004)
    box('Планка стойки', (.006, .104, .013), (.0285, .020, -.046), M['gray2'], p, bevel=.002)
    for k in range(3):
        y = -.016 + k * .034; grp('bot%d' % k, (.044, y, -.046), lambda y=y: bottle_('Мини-бутылка', Vector((.044, y, -.074)), .064, .0125, up=True)); hose('Зажим', [(.029, y - .011, -.046), (.040, y - .0145, -.046), (.052, y - .0115, -.046), (.0545, y - .005, -.046)], .0013, M['chrome'], p); hose('Зажим2', [(.029, y + .011, -.046), (.040, y + .0145, -.046), (.052, y + .0115, -.046), (.0545, y + .005, -.046)], .0013, M['chrome'], p)
    handle(); point('muz', (0, -.275, Z)); point('ej', (-.05, -.01, .03))
elif GUN == 'mentos':
    Z = .012
    lathe('Труба', [(0, -.070), (.0340, -.070), (.0340, -.202), (.0360, -.205), (.046, -.205), (.0485, -.202), (.0485, -.020), (.046, -.016), (.0, -.016)], M['white'], p, (0, 0, Z), 64); lathe('Канал', [(0, -.0708), (.0336, -.0708), (.0336, -.2030), (.0328, -.2030), (.0328, -.0716), (0, -.0716)], M['bore'], p, (0, 0, Z), 48)
    lathe('Красный пояс', [(.0487, -.150), (.0500, -.148), (.0500, -.112), (.0487, -.110)], M['red'], p, (0, 0, Z), 64)
    for y in (-.200, -.102, -.024): tor('Обод трубы', .0488, .0022, (0, y, Z), M['gray2'], p, (X, 0, 0))
    lathe('Мятный пояс', [(.0487, -.092), (.0496, -.091), (.0496, -.080), (.0487, -.079)], M['mintE'], p, (0, 0, Z), 64)
    for k in range(6): a = k / 6 * math.tau + .52; c = (C(a) * .0405, 0, Z + S(a) * .0405); lathe('Сопло-горлышко', [(0, -.198), (.0085, -.198), (.0085, -.208), (.0060, -.219), (.0054, -.228), (.0068, -.229), (.0068, -.235), (.0050, -.236), (.0, -.236)], M['mintE'], p, c, 24); cyl('Канал сопла', .0036, .002, (c[0], -.2362, c[2]), M['ledm'], p, (X, 0, 0), v=16, bevel=0)
    # рама барабана
    for y in (-.010, .092): ring('Кольцо рамы', .0490, .010, y, 'gray2', 0, Z)
    for a in (90, 215, 325): cyl('Стяжка рамы', .0034, .104, (C(a * D2R) * .0435, .041, Z + S(a * D2R) * .0435), M['chrome'], p, (X, 0, 0), v=16, bevel=0)
    def drum():
        cyl('Ось барабана', .006, .094, (0, .041, Z), M['gray2'], p, (X, 0, 0), v=20, bevel=0)
        for k in range(3): a = k / 3 * math.tau + .52; bottle_('Бутылка', Vector((C(a) * .0225, .083, Z + S(a) * .0225)), .090, .0185)
    grp('drum', (0, .041, Z), drum)
    # задний блок
    cyl('Задний блок', .0475, .062, (0, .130, Z), M['white'], p, (X, 0, 0), v=64, bevel=.007); arc_shell('Красная обечайка', .0484, .106, .150, 15, 165, M['red'], p, cz=Z, segs=36); tor('Обод блока', .0475, .0024, (0, .100, Z), M['gray2'], p, (X, 0, 0)); lathe('Задняя крышка', [(0, .158), (.038, .158), (.040, .162), (.034, .172), (.0, .176)], M['gray'], p, (0, 0, Z), 48); cap('Крышка блока', (0, .1765, Z), (-X, 0, 0), p, .55)
    # боёк с пружиной на левом боку
    SX, SZ = .0605, -.004; cyl('Направляющая', .0030, .150, (SX, .060, SZ), M['chrome'], p, (X, 0, 0), v=20, bevel=0)
    for y in (-.012, .134): box('Упор пружины', (.020, .010, .018), (SX - .004, y, SZ), M['gray2'], p, bevel=.003)
    grp('spring', (SX, .129, SZ), lambda: hose('Пружина', [(SX + C(t) * .0078, .129 - t / math.tau * .0098, SZ + S(t) * .0078) for t in [i / 20 * math.tau for i in range(20 * 9 + 1)]], .0015, M['chrome'], p))
    def piston(): cyl('Боёк', .0105, .016, (SX, .033, SZ), M['red'], p, (X, 0, 0), v=32, bevel=.0025); tor('Кольцо бойка', .0105, .0014, (SX, .0405, SZ), M['chrome'], p, (X, 0, 0)); cyl('Ручка бойка', .0034, .022, (SX + .016, .033, SZ), M['gray2'], p, (0, X, 0), v=16, bevel=.001); sph('Набалдашник', .0062, (SX + .028, .033, SZ), M['red'], p)
    grp('piston', (SX, .033, SZ), piston)
    # рычаг подрыва и экран-счётчик
    box('Пульт', (.014, .050, .030), (.046, .132, .042), M['gray2'], p, (0, -38 * D2R, 0), .004)
    def scr():
        cyl('Экран корпус', .0135, .008, (.0555, .118, .050), M['gray'], p, (0, X, 0), v=36, bevel=.0015); cyl('Экран', .0112, .0016, (.0600, .118, .050), M['scr'], p, (0, X, 0), v=36, bevel=0); tor('Кольцо экрана', .0112, .0010, (.0608, .118, .050), M['ledm'], p, (0, X, 0))
    grp('screen', (.0555, .118, .050), scr, (0, -30 * D2R, 0))
    for k in range(3): pass
    grp('lever', (.052, .146, .048), lambda: (cyl('Ось рычага', .004, .014, (.054, .146, .048), M['chrome'], p, (0, X, 0), v=16, bevel=0), cyl('Рычаг', .0026, .030, (.056, .146, .062), M['chrome'], p, v=16, bevel=0), cyl('Ручка рычага', .0052, .022, (.056, .146, .083), M['red'], p, v=24, bevel=.002, r2=None)), (0, 12 * D2R, 0))
    # прозрачная трубка с драже
    n = 25; PTH = [(S(i / (n - 1) * math.pi * 2.2) * .014 + .006, .118 - i / (n - 1) * .178, .0845 + S(i / (n - 1) * math.pi) * .010) for i in range(n)] + [(.004, -.070, .080), (.002, -.076, .070), (0, -.078, .058)]
    hose('Трубка драже ПЭТ', PTH, .0128, M['pet'], p); lathe('Колба', [(0, .0), (.014, .0), (.0215, -.006), (.0225, -.016), (.0225, -.040), (.018, -.047), (0, -.047)], M['pet'], p, (.004, .166, .0875), 40); cap('Крышка колбы', (.004, .1665, .0875), (-X, 0, 0), p, .56); tor('Обод колбы', .0226, .0016, (.004, .150, .0875), M['gray2'], p, (X, 0, 0))
    for y in (-.02, .06): hose('Опора трубки', [(.0, y, Z + .048), (.003, y, .070)], .0022, M['gray2'], p)
    box('Опора колбы', (.016, .024, .020), (.004, .142, .066), M['gray2'], p, bevel=.003); lathe('Приёмник', [(0, -.066), (.0165, -.066), (.0165, -.090), (.0, -.090)], M['mintE'], p, (0, 0, .062), 32)
    for k in range(7): sph('Драже в колбе', .0082, (.004 + C(k * 2.1) * .011, .128 + (k % 3) * .011, .0875 + S(k * 2.1) * .011 - .003), M['mint'], p, (1, 1, .72))
    for k in range(10):
        q = Vector(PTH[max(0, min(len(PTH) - 1, -1 + k * 3))]); grp('mint%d' % k, q, lambda q=q: sph('Драже', .0098, q, M['mint'], p, (1, .78, 1)))
    point('mpath', (0, 0, 0)); bpy.data.objects['mpath']['path'] = [c for q in PTH for c in (q[0], q[2], -q[1])]
    tor('Прицел-кольцо', .012, .0016, (0, -.175, .078), M['gray2'], p, (X, 0, 0)); cyl('Ножка прицела', .002, .012, (0, -.175, .064), M['gray2'], p, v=12, bevel=0)
    box('Нижний короб', (.046, .130, .030), (0, -.040, -.046), M['white'], p, bevel=.006); frame(-.085, .145); box('Стойка', (.036, .05, .03), (0, .105, -.046), M['gray2'], p, bevel=.004); box('Цевьё', (.044, .070, .026), (0, -.140, -.048), M['leather'], p, bevel=.009); hose('Шланг', [(.046, .150, -.010), (.054, .120, -.036), (.044, .070, -.052), (.030, .040, -.056)], .0028, M['hose'], p); handle(); point('muz', (0, -.24, Z))
else:
    Z = .014
    lathe('Бутыль сифона', [(0, .098), (.040, .098), (.0445, .092), (.0455, .082), (.0455, -.060), (.043, -.085), (.034, -.112), (.020, -.134), (.0145, -.148), (.0, -.148)], M['sglass'], p, (0, 0, Z), 64)
    grp('cola', (0, 0, Z), lambda: lathe('Жидкость', [(0, .094), (.038, .094), (.0425, .088), (.0430, .080), (.0430, -.060), (.0405, -.084), (.0320, -.110), (.018, -.132), (.0, -.134)], M['colaG'], p, (0, 0, Z), 64))
    grp('heart', (0, .015, Z), lambda: box('Сахар', (.027, .027, .027), (0, .015, Z), M['sugar'], p, (24 * D2R, 14 * D2R, 30 * D2R), .003))
    import random; rn = random.Random(4)
    def bub():
        for i in range(22): a = rn.uniform(0, 6.28); q = .034 * math.sqrt(rn.random()); sph('Пузырь', rn.uniform(.0012, .0026), (C(a) * q, rn.uniform(-.07, .085), Z + S(a) * q), M['foam'], p)
    grp('bub', (0, 0, Z), bub)
    for y in (-.066, .012, .084): clampY('Хомут', y, .0458, 0, Z, a=90)
    for a in (40, 140, 220, 320): hose('Ребро клетки', [(C(a * D2R) * r, y, Z + S(a * D2R) * r) for y, r in ((.100, .0465), (.084, .0488), (.0, .0490), (-.066, .0486), (-.092, .0445), (-.116, .0340), (-.140, .0200), (-.152, .0185))], .0030, M['red'], p)
    for s in (1, -1): hose('Оплётка', [(s * S(t) * .0482, -.066 + t / math.pi * .150, Z + C(t) * .0482) for t in [i / 14 * math.pi for i in range(15)]], .0016, M['hose'], p)
    # головка и лепестки
    lathe('Головка', [(0, -.144), (.0185, -.144), (.0215, -.150), (.0215, -.166), (.0185, -.172), (.0, -.172)], M['white'], p, (0, 0, Z), 40); lathe('Кольцо головки', [(.0188, -.152), (.0226, -.153), (.0226, -.161), (.0188, -.162)], M['red'], p, (0, 0, Z), 40); lathe('Шейка', [(0, -.170), (.0135, -.170), (.0135, -.186), (.0165, -.190), (.0165, -.200), (.0, -.200)], M['gray'], p, (0, 0, Z), 36); cyl('Канал сопла', .0082, .004, (0, -.2005, Z), M['bore'], p, (X, 0, 0), v=24, bevel=0); tor('Свет сопла', .0098, .0011, (0, -.2012, Z), M['ledr'], p, (X, 0, 0))
    for k in range(3):
        a = k / 3 * math.tau + X; d = Vector((C(a), 0, S(a))); t = Vector((-S(a), 0, C(a))); b = Vector((0, -.196, Z))
        def lip(d=d, t=t, b=b):
            secs = []
            for y, r, w in ((0, .0165, .0120), (-.012, .0205, .0155), (-.026, .0225, .0150), (-.040, .0205, .0110), (-.052, .0155, .0050), (-.056, .0125, .0012)):
                c = b + Vector((0, y, 0)); ring_ = []
                for i in range(9): u = -1 + i / 4; ring_.append(tuple(c + d * (r - .0035 * u * u * (w / .0155)) + t * u * w))
                for i in range(9): u = 1 - i / 4; ring_.append(tuple(c + d * (r - .0022 - .0035 * u * u * (w / .0155)) + t * u * w * .96))
                secs.append(ring_)
            loft('Лепесток', secs, M['red'], p); cyl('Ось лепестка', .0026, .018, b + d * .0165, M['chrome'], p, (0, math.atan2(t.x, t.z), 0), v=14, bevel=0)
        grp('lip%d' % k, b + d * .0165, lip)
    # баллоны CO2
    for s in (1, -1):
        x, z = s * .0590, -.012; lathe('Баллон CO2', [(0, -.052), (.005, -.052), (.0075, -.048), (.0155, -.038), (.0165, -.034), (.0165, .036), (.0150, .044), (.0080, .052), (.0060, .058), (.0, .058)], M['red'], p, (x, 0, z), 40); ring('Поясок баллона', .0170, .010, .022, 'white', x, z, 36); lathe('Головка баллона', [(0, .056), (.0070, .056), (.0070, .068), (.0045, .071), (.0, .071)], M['chrome'], p, (x, 0, z), 24); clampY('Хомут баллона', -.022, .0168, x, z, .007, 90)
        hose('Шланг баллона', [(x, -.050, z), (x * .98, -.078, z - .002), (x * .74, -.112, z + .006), (x * .42, -.140, z + .014), (x * .30, -.152, z + .020)], .0028, M['hose'], p); box('Кронштейн', (.020, .020, .008), (s * .046, .0, -.012), M['gray2'], p, bevel=.002)
        def vent(x=x, z=z, s=s):
            box('Клапан', (.0040, .026, .0150), (x + s * .0168, .004, z), M['gray2'], p, bevel=.0015)
            for k in range(3): box('Жалюзи', (.0030, .0030, .0125), (x + s * .0190, -.003 + k * .007, z), M['chrome'], p, (0, 0, s * .5), .0006)
        grp('vent' + ('L' if s > 0 else 'R'), (x + s * .0150, .004, z + .007), vent)
    # большой манометр: повёрнут к игроку (вверх и влево)
    G = Vector((0, .124, Z + .006)); box('Опора манометра', (.050, .040, .050), (0, .106, Z - .004), M['gray2'], p, bevel=.008); gl = []
    def gauge():
        cyl('Корпус манометра', .0385, .026, G, M['white'], p, (X, 0, 0), v=64, bevel=.004); tor('Обод манометра', .0368, .0034, G + Vector((0, .012, 0)), M['gray'], p, (X, 0, 0)); tor('Красный обод', .0385, .0022, G + Vector((0, -.004, 0)), M['red'], p, (X, 0, 0)); cyl('Шкала', .0345, .0016, G + Vector((0, .0135, 0)), M['face'], p, (X, 0, 0), v=64, bevel=0)
        for k in range(11):      # от нуля (слева внизу) по часовой до максимума (справа внизу), если смотреть со стороны игрока
            a = (-135 + 27 * k) * D2R; big = k % 5 == 0; box('Деление', (.0022 if big else .0014, .0008, .0075 if big else .0050), G + Vector((-S(a) * .0285, .0147, C(a) * .0285)), M['red' if k >= 8 else 'bore'], p, (0, -a, 0), 0)
        secs = []
        for k in range(13): a = (81 + 54 * k / 12) * D2R; q = lambda r, y: tuple(G + Vector((-S(a) * r, y, C(a) * r))); secs.append([q(.0335, .0143), q(.0335, .0150), q(.0318, .0150), q(.0318, .0143)])
        loft('Красная зона', secs, M['red'], p)
    E = grp('gauge', G, gauge); old = set(bpy.data.objects); o1 = box('Стрелка', (.0026, .0010, .0270), (0, .0160, .0105), M['needle'], p, bevel=.0004); o2 = cyl('Втулка стрелки', .0046, .0030, (0, .0162, 0), M['gray2'], p, (X, 0, 0), v=24, bevel=.0006); e = bpy.data.objects.new('needle', None); bpy.context.collection.objects.link(e); e.parent = E
    for o in (o1, o2): o.parent = e
    E.rotation_euler = (-14 * D2R, 0, -22 * D2R)
    def lever(): hose('Рычаг сифона', [(.0, .092, Z + .050), (.0, .080, Z + .064), (.0, .050, Z + .070), (.0, .020, Z + .068), (.0, .006, Z + .063)], .0046, M['gray'], p); sph('Шарик рычага', .0075, (0, .004, Z + .062), M['red'], p); cyl('Ось рычага', .0046, .026, (0, .092, Z + .048), M['chrome'], p, (0, X, 0), v=20, bevel=.001)
    grp('lever', (0, .092, Z + .048), lever); box('Седло рычага', (.020, .022, .014), (0, .092, Z + .046), M['gray2'], p, bevel=.003)
    box('Короб', (.044, .110, .034), (0, .010, -.042), M['white'], p, bevel=.006); frame(-.050, .125); box('Стойка', (.036, .04, .03), (0, .095, -.050), M['gray2'], p, bevel=.004); handle(); point('muz', (0, -.245, Z))

# ---------- слияние: по узлу и материалу; рукоять и скоба остаются отдельно
bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in ('MESH', 'CURVE'): o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.object.convert(target='MESH'); G_ = {}
KEEP = ('Рукоять', 'Спусковая скоба')
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    if o.name.split('.')[0] in KEEP: continue
    k = o
    while k.parent and k.parent.type != 'EMPTY': k = k.parent
    G_.setdefault((k.parent.name, o.data.materials[0].name), []).append(o)
for (g, mt), L in G_.items():
    if len(L) > 1:
        bpy.ops.object.select_all(action='DESELECT')
        for o in L:
            w = o.matrix_world.copy(); k = o
            while k.parent and k.parent.type != 'EMPTY': k = k.parent
            o.parent = k.parent if k is not o else o.parent; bpy.context.view_layer.update(); o.matrix_world = w; o.select_set(True)
        bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join()
    L[0].name = g + '_' + mt
tri = sum(len(q.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for q in o.data.polygons); ms = [o for o in bpy.data.objects if o.type == 'MESH']; bb = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
print('RESULT', GUN, 'tris', tri, 'мешей', len(ms), 'x', round(min(b.x for b in bb), 3), round(max(b.x for b in bb), 3), 'y', round(min(b.y for b in bb), 3), round(max(b.y for b in bb), 3), 'z', round(min(b.z for b in bb), 3), round(max(b.z for b in bb), 3))
f = os.path.join(OUT, 'gun_%s.glb' % GUN); bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True, export_apply=True, export_extras=True); bpy.ops.wm.save_as_mainfile(filepath=f[:-4] + '.blend')
for m in bpy.data.materials:      # для картинки: стекло — прозрачностью, как в игре
    if any(k in m.name.lower() for k in ('стекло', 'пэт')) or m.name == 'Кола живая': b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Transmission Weight'].default_value = 0; b.inputs['Alpha'].default_value = .5 if 'Тёмное' in m.name else .8 if 'Кола' in m.name else .25
world = bpy.data.worlds.new('Мир'); scene.world = world; world.use_nodes = True; bg = next(x for x in world.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs['Color'].default_value = (.55, .55, .58, 1); bg.inputs['Strength'].default_value = .9
for loc, e, sz in (((.8, -1.0, 1.2), 50, 1.2), ((-1.0, .6, .5), 25, 1.5), ((.9, .9, .3), 18, 1)): d = bpy.data.lights.new('l', 'AREA'); d.energy = e; d.size = sz; o = bpy.data.objects.new('l', d); scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = .56; cam = bpy.data.objects.new('c', cd); scene.collection.objects.link(cam); scene.camera = cam; scene.view_settings.view_transform = 'Standard'; scene.render.engine = 'BLENDER_EEVEE'; scene.render.resolution_x, scene.render.resolution_y = 900, 640; c = Vector((0, -.04, -.04))
for v, d in (('left', (1, 0, 0)), ('right', (-1, 0, 0)), ('34', (.75, -.75, .35)), ('back', (.55, .9, .4))): d = Vector(d).normalized(); cam.location = c + d; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); scene.render.filepath = f[:-4] + '_%s.png' % v; bpy.ops.render.render(write_still=True)
