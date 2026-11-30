# Текстуры окружения «пиксельный HD»: фактура считается как фото (карта высот → свет, затенение, ржавчина, потёки) в 512 px,
# затем ужимается до 256 px на 4 м, резкость, урезанная палитра с решётчатым дизерингом. В игре — точечная фильтрация, без мыла.
#   python dev/tools/tex_retro.py [папка для листа]   → models/textures.js (data-URI, работает и с file://)
# Все текстуры бесшовные (шум — обратное БПФ, размытия — с переносом). Нужны numpy и scipy.
import sys, os, io, base64, json, zlib
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from ugenv import *
N = 512; Y, X = np.mgrid[0:N, 0:N].astype(float); OUT = {}
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
G = lambda a, s: ndi.gaussian_filter(a, s, mode='wrap')
def n01(a): return (a - a.min()) / (np.ptp(a) + 1e-9)
def fbm(beta, seed, sx=1., sy=1., lo=1):
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((N, N))); fx = np.fft.fftfreq(N) * N; k = np.sqrt((fx[None, :] * sx) ** 2 + (fx[:, None] * sy) ** 2); k[k < lo] = np.inf if lo > 1 else 1; a = np.real(np.fft.ifft2(f / np.maximum(k, 1) ** (beta / 2) * (k < 1e9))); return np.clip(.5 + a / (a.std() * 5), 0, 1)
def warp(a, amt, seed, beta=3.0): u, v = (fbm(beta, seed) - .5) * amt, (fbm(beta, seed + 1) - .5) * amt; return ndi.map_coordinates(a, [(Y + v) % N, (X + u) % N], order=1, mode='grid-wrap')
def worley(n, seed, warpk=0):
    r = np.random.default_rng(seed); p = r.random((n, 2)) * N; q = np.concatenate([p + np.array([a, b]) * N for a in (-1, 0, 1) for b in (-1, 0, 1)]); x, y = X, Y
    if warpk: x, y = X + (fbm(2.6, seed + 5) - .5) * warpk, Y + (fbm(2.6, seed + 6) - .5) * warpk
    d, i = cKDTree(q).query(np.stack([y.ravel(), x.ravel()], 1), k=2); return d[:, 0].reshape(N, N), d[:, 1].reshape(N, N), (i[:, 0] % n).reshape(N, N)
def rid(ids, seed): return np.random.default_rng(seed).random(int(ids.max()) + 1)[ids]
def light(h, k): gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; return np.clip(1 + (gx * .55 + gy * .85) / np.sqrt(1 + gx * gx + gy * gy), .35, 1.75)
def cav(h, s, k): return np.clip(1 + (h - G(h, s)) * k, .3, 1.35)
def ramp(v, *st):
    t = [a for a, _ in st]; c = np.array([hx(b) for _, b in st]); return np.stack([np.interp(v, t, c[:, i]) for i in range(3)], -1)
def mix(a, b, m): m = np.clip(m, 0, 1)[..., None]; return a * (1 - m) + b * m
def drips(mask, L, seed):      # потёки вниз: маска тянется с затуханием
    o = mask.copy(); a = mask.copy(); k = .90 + .095 * n01(fbm(1.2, seed, 1, 40))
    for _ in range(L): a = np.roll(a, 1, 0) * k; o = np.maximum(o, a)
    return o
TARGET = dict(cop=.27, tnk=.29, tile=.56, stl=.45, stp=.50, conc=.42, ribs=.46, plat=.40, grt=.27, brk=.20, cei=.14, ceil=.23, crt=.40, pitc=.17, exceil=.08, exmar=.12, exflo=.16, extop=.16, grass=.33, jungle=.28, path=.38, sand=.66, rock=.42, plank=.38, teak=.42, parq=.38, slat=.32, stone=.54, pave=.60, pooltile=.66, mtl=.27)      # средняя яркость — как у прежних текстур, чтобы свет карт не менять
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47
def save(n, c, colors=64, out=256, sharp=.75, con=1.06, sat=.86, dith=.030, grain=.026):
    f = N // out; c = np.clip(c, 0, 1.4).reshape(out, f, out, f, 3).mean((1, 3)); c = c + (c - ndi.gaussian_filter(c, (.9, .9, 0), mode='wrap')) * sharp; g = c.mean(-1, keepdims=True); c = g + (c - g) * sat; c = (c - .42) * con + .42
    c = np.clip(c, 0, 1.2); c = c * (TARGET[n] / c.mean()) if n in TARGET else c; r = np.random.default_rng(zlib.crc32(n.encode())); c = c + r.standard_normal((out, out, 1)) * grain + np.tile(BAYER, (out // 4, out // 4))[..., None] * dith
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8')).quantize(colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE); b = io.BytesIO(); im.save(b, 'PNG', optimize=True); OUT[n] = (b.getvalue(), im.convert('RGB'))
def rect(rs):      # панели → (расстояние до края, номер, локальные координаты)
    d = np.zeros((N, N)); ids = np.zeros((N, N), int); lx = np.zeros((N, N)); ly = np.zeros((N, N))
    for k, (x0, y0, x1, y1) in enumerate(rs):
        xx = (X - x0) % N; yy = (Y - y0) % N; m = (xx < x1 - x0) & (yy < y1 - y0); e = np.minimum(np.minimum(xx, x1 - x0 - xx - 1), np.minimum(yy, y1 - y0 - yy - 1)); d[m] = e[m]; ids[m] = k; lx[m] = xx[m]; ly[m] = yy[m]
    return d, ids, lx, ly
def rivets(h, pts, r=7, a=.5):
    m = np.zeros((N, N))
    for x, y in pts: dx, dy = (X - x + N / 2) % N - N / 2, (Y - y + N / 2) % N - N / 2; m = np.maximum(m, np.clip(1 - (dx * dx + dy * dy) / (r * r), 0, 1) ** .6)
    return h + m * a, m
def border(rs, step, inset):
    p = []
    for x0, y0, x1, y1 in rs:
        for k in range(max(2, round((x1 - x0 - 2 * inset) / step)) + 1): x = x0 + inset + (x1 - x0 - 2 * inset) * k / max(2, round((x1 - x0 - 2 * inset) / step)); p += [(x, y0 + inset), (x, y1 - inset)]
        for k in range(1, max(2, round((y1 - y0 - 2 * inset) / step))): y = y0 + inset + (y1 - y0 - 2 * inset) * k / max(2, round((y1 - y0 - 2 * inset) / step)); p += [(x0 + inset, y), (x1 - inset, y)]
    return p
# ---------- листовой металл с заклёпками: ржавчина из щелей и из-под заклёпок, потёки, сколы краски
def plates(n, rs, base, rust, seed, riv=44, paint=.55, rk=1.0, inset=20, rr=7, streak=.5, **kw):
    d, ids, lx, ly = rect(rs); f1, f2, f3, hf = fbm(2.0, seed, lo=4), fbm(1.5, seed + 1, lo=4), fbm(2.4, seed + 2, lo=4), fbm(.6, seed + 3); seam = sm(0, 5, d); h = seam * .5 + (fbm(2.4, seed + 4) - .5) * .25 + rid(ids, seed) * .06; rm = np.zeros((N, N))
    if riv: h, rm = rivets(h, border(rs, riv, inset), rr, .55)
    src = np.clip((1 - sm(1, 9, d)) * .8 + G(rm, 3) * 1.1 * (f2 > .42), 0, 1); dr = G(drips(src * (f1 > .48), 90, seed + 7), 1.0) * (.5 + .8 * fbm(1.4, seed + 8, 1, 14)); rust_m = sm(.45, .85, dr * 1.2 * rk + (f1 - .5) * 1.5 * rk + (f2 - .5) * .5)
    chip = sm(paint, paint + .05, f2 * .45 + f1 * .35 + (1 - sm(0, 14, d)) * .22 + fbm(1.0, seed + 11) * .12); v = np.clip(f3 * .55 + f2 * .3 + (rid(ids, seed + 1) - .5) * .13 + fbm(1.1, seed + 9, 1, 24) * streak * .5 - streak * .25 + .08, 0, 1); c = ramp(v, *base); h = h - chip * .10
    c = mix(c, ramp(np.clip(f2 * 1.2 + hf * .3 - .25, 0, 1), *rust), np.clip(chip * .85 + rust_m, 0, 1)); c *= (light(h * 5, .8) * cav(h, 6, .9) * (.90 + hf * .2))[..., None]; c = c + (rm * sm(.1, .8, light(G(h, 1) * 5, .8) - 1))[..., None] * .16; c *= (.45 + .55 * sm(0, 3, d))[..., None]; save(n, c, **kw)
COP = ((0, '#2c0c0c'), (.35, '#571a16'), (.65, '#7a2a20'), (1, '#9c4632')); RUST = ((0, '#1c0e0a'), (.4, '#4a2412'), (.7, '#7e421a'), (1, '#a8662c')); ORN = ((0, '#2e1208'), (.35, '#5e2810'), (.65, '#86421a'), (1, '#b0683a')); STL = ((0, '#33312f'), (.4, '#57534e'), (.7, '#787269'), (1, '#989084')); GRM = ((0, '#171412'), (.5, '#39302a'), (1, '#5a4a3a'))
P1 = [(0, 0, 256, 256), (256, 0, 512, 128), (256, 128, 512, 256), (0, 256, 128, 512), (128, 256, 512, 512)]; P2 = [(0, 0, 256, 170), (256, 0, 512, 170), (-128, 170, 128, 341), (128, 170, 384, 341), (0, 341, 256, 512), (256, 341, 512, 512)]; P3 = [(0, 0, 256, 256), (256, 0, 512, 256), (0, 256, 512, 384), (0, 384, 256, 512), (256, 384, 512, 512)]
plates('cop', P1, COP, RUST, 10, paint=.60); plates('tnk', P2, ORN, RUST, 30, paint=.56, rk=1.25); plates('stl', P3, STL, GRM, 50, riv=200, paint=.63, rk=.55, streak=.2, rr=6); plates('stp', [(0, k * 64, 512, k * 64 + 64) for k in range(8)], ((0, '#3c3a37'), (.4, '#625e58'), (.7, '#827c72'), (1, '#a39b8e')), GRM, 70, riv=0, paint=.64, rk=.4, streak=.1)
plates('ribs', [(k * 64, 0, k * 64 + 64, 512) for k in range(8)], ((0, '#3a3733'), (.4, '#5e5952'), (.7, '#7d766c'), (1, '#9c9486')), RUST, 90, riv=170, paint=.60, rk=.9, inset=10, rr=5); plates('plat', [(0, 0, 256, 256), (256, 0, 512, 256), (0, 256, 256, 512), (256, 256, 512, 512)], ((0, '#2b2926'), (.4, '#494540'), (.7, '#645e56'), (1, '#80786c')), RUST, 110, riv=210, paint=.62, rk=.6, streak=.1)
plates('mtl', P1, ((0, '#1a1b1e'), (.4, '#2f3136'), (.7, '#484b52'), (1, '#666a72')), RUST, 130, paint=.63, rk=.6)
# ---------- бетон
def concrete(n, base, seed, joint=256, stain='#2a1c10', sk=.35, cr=26, **kw):
    f1, f2, hf = fbm(2.1, seed, lo=4), fbm(1.2, seed + 1, lo=4), fbm(.5, seed + 2); d, ids, *_ = rect([(a, b, a + joint, b + joint) for a in range(0, N, joint) for b in range(0, N, joint)]); a, b, _i = worley(cr, seed + 3, 70); crack = (1 - sm(.6, 2.6, b - a)) * sm(.50, .60, fbm(2.8, seed + 12)); pit = sm(.70, .76, fbm(1.3, seed + 4)); ag = fbm(2.6, seed + 5) * .5
    h = sm(0, 4, d) * .45 + G(f2, 1.2) * .16 + ag - pit * .32 - crack * .45; v = np.clip(f1 * .75 + f2 * .30 + hf * .30 + (rid(ids, seed) - .5) * .12 - .1, 0, 1); c = ramp(v, *base); st = sm(.5, .8, fbm(2.2, seed + 6, lo=4) * .8 + fbm(1.4, seed + 7, 1, 10) * .35); c = mix(c, hx(stain) * np.ones((N, N, 1)), st * sk); c *= (light(h * 4, .7) * cav(h, 5, .9))[..., None]; c *= (1 - crack * .6)[..., None]; save(n, c, **kw)
concrete('conc', ((0, '#35322e'), (.4, '#57524b'), (.7, '#736c62'), (1, '#8f8678')), 150); concrete('pitc', ((0, '#140c08'), (.4, '#2a1a10'), (.7, '#3f2818'), (1, '#593a22')), 170, stain='#7a3c08', sk=.5); concrete('stucco', ((0, '#8a8274'), (.4, '#b0a794'), (.7, '#c8bfab'), (1, '#dcd4c2')), 190, joint=512, stain='#7a6a4c', sk=.28, cr=14); concrete('plaza', ((0, '#8a7c62'), (.4, '#b0a182'), (.7, '#c8ba9a'), (1, '#dcd0b4')), 210, joint=64, stain='#6a5a3a', sk=.25, cr=30)
# ---------- плитка
def tiles(n, cw, ch, off, base, grout, seed, glaze=.5, drip=None, chipk=.08, var=.5, dk=.6, **kw):
    wx, wy = X + (fbm(2.6, seed + 20) - .5) * 7, Y + (fbm(2.6, seed + 21) - .5) * 7; row = np.floor(wy / ch).astype(int); xo = wx + (row % 2) * off; col = np.floor(xo / cw).astype(int); px, py = xo % cw, wy % ch; d = np.minimum(np.minimum(px, cw - px), np.minimum(py, ch - py)); ids = (row % (N // ch)) * 97 + (col % (N // cw)); r1 = rid(ids, seed); r2 = rid(ids, seed + 1); f1, f2, hf = fbm(2.2, seed + 2), fbm(1.2, seed + 3), fbm(.5, seed + 4)
    g = sm(1.5, 4.5, d + (f2 - .5) * 2.4); chip = sm(.62, .68, f2 * .6 + (1 - sm(0, 13, d)) * .3 + r2 * chipk * 2); g2 = g * (1 - chip * (r2 > .55)); h = g2 * .6 + (px / cw - .5) * (r1 - .5) * .22 + (py / ch - .5) * (r2 - .5) * .22 + G(f2, 1.5) * .10; v = np.clip((r1 - .5) * var + f1 * .45 + f2 * .22 + hf * .15 + .12, 0, 1); c = ramp(v, *base); c = mix(ramp(np.clip(f2 * .8 + hf * .3, 0, 1), *grout), c, g2); L = light(h * 5, .8); c *= (L * cav(h, 5, .9))[..., None]; c += (np.clip(L - 1.18, 0, 1) * g2 * glaze)[..., None]
    dirt = sm(.5, .85, f1 * .7 + (1 - sm(0, 12, d)) * .3); c = mix(c, hx('#1c130c') * np.ones((N, N, 1)), dirt * dk * .6)
    if drip: rr_ = np.random.default_rng(seed + 40); D = np.zeros((N, N))
    if drip:
        for _ in range(15):
            x0, y0, w, L = rr_.integers(N), rr_.integers(8) * 64 + 2, rr_.uniform(4, 11), rr_.uniform(40, 230); yy = (Y - y0) % N; t = yy / L; xx = np.abs((X - x0 + (fbm(3, 900 + _) - .5) * 10 + N / 2) % N - N / 2); ww = w * (np.exp(-t * 9) * 1.9 + .42 + .30 * np.exp(-((t - .93) / .06) ** 2)); D = np.maximum(D, sm(1.6, -1.6, xx - ww) * (t < 1))
        D = G(D, 1.0); c = mix(c, ramp(np.clip(f2 + (D - .5) * .5, 0, 1), *drip) * (light(G(D, 2) * 9, .8))[..., None], D * .92)
    save(n, c, **kw)
CRM = ((0, '#6a5c44'), (.35, '#94835f'), (.65, '#b4a27a'), (1, '#d0c096')); GRT = ((0, '#1a1410'), (.6, '#3a2e22'), (1, '#5a4a36'))
tiles('tile', 64, 64, 0, CRM, GRT, 230, drip=((0, '#4a2004'), (.5, '#9a5210'), (1, '#e09a34'))); tiles('brk', 64, 32, 32, ((0, '#1c0c0a'), (.35, '#3a1812'), (.65, '#56261a'), (1, '#7a4028')), ((0, '#0c0908'), (.6, '#221814'), (1, '#3a2a22')), 250, glaze=.12, var=.75); tiles('stone', 128, 64, 64, ((0, '#54493a'), (.35, '#776a56'), (.65, '#96886e'), (1, '#b4a68a')), ((0, '#241e16'), (.6, '#463c2e'), (1, '#64563e')), 270, glaze=.15, chipk=.15); tiles('pave', 128, 128, 0, ((0, '#6e6452'), (.35, '#94886e'), (.65, '#b0a488'), (1, '#c8bda0')), GRT, 290, glaze=.15); tiles('pooltile', 32, 32, 0, ((0, '#5a8c94'), (.35, '#86b4b8'), (.65, '#a8ced0'), (1, '#c8e6e6')), ((0, '#2a4a50'), (1, '#5a7a7e')), 310, glaze=.6, dk=.2); tiles('cream', 128, 128, 0, ((0, '#9a8a68'), (.35, '#c0b08c'), (.65, '#d4c6a4'), (1, '#e6dabc')), ((0, '#4a3c24'), (1, '#8a744c')), 330, glaze=.2, dk=.25)
# ---------- дерево
def planks(n, cnt, base, seed, vert=False, nails=True, gap=3.0, **kw):
    w = N // cnt; f2, hf = fbm(1.2, seed), fbm(.5, seed + 1); gr = fbm(1.5, seed + 2, .12 * 8, 6); gr2 = fbm(1.0, seed + 3, .25, 16); row = (Y // w).astype(int); ro = rid(row, seed + 4); sh = (X + ro * N) % N; seg = np.floor(sh / (N / 2)).astype(int); ids = row * 5 + seg; py = Y % w; dx = np.minimum(sh % (N / 2), N / 2 - sh % (N / 2)); d = np.minimum(np.minimum(py, w - py), dx); a, b, _ = worley(cnt * 3, seed + 5); kn = np.clip(1 - a / 16, 0, 1) * (rid(_, seed + 6) > .55); wav = np.sin((py + (fbm(2.4, seed + 7, .5, 2) - .5) * 60) * .55 + kn * 9) * .5 + .5
    h = sm(0, gap, d + (f2 - .5) * 2) * .7 + gr2 * .28 + wav * .10 - kn * .2; v = np.clip(rid(ids, seed + 8) * .42 + gr * .35 + gr2 * .4 + wav * .12 - kn * .45 - .12, 0, 1); c = ramp(v, *base)
    if nails: h, rm = rivets(h, [(x, k * w + w * q) for k in range(cnt) for x in (14, 270) for q in (.25, .75)], 4, .3); c = mix(c, hx('#2a2622') * np.ones((N, N, 1)), (rm > .2) * .8)
    c *= (light(h * 4, .8) * cav(h, 4, .9) * (.3 + .7 * sm(0, gap, d)))[..., None]; save(n, np.rot90(c).copy() if vert else c, **kw)
planks('plank', 8, ((0, '#2a180c'), (.35, '#553620'), (.65, '#7a5234'), (1, '#a0744c')), 350); planks('teak', 16, ((0, '#3a1e0c'), (.35, '#6a3e1c'), (.65, '#92602e'), (1, '#b88648')), 370, True, False); planks('parq', 16, ((0, '#2a160a'), (.35, '#54321a'), (.65, '#7a5028'), (1, '#9c7040')), 390, False, False); planks('slat', 16, ((0, '#24140a'), (.35, '#4a2c18'), (.65, '#6c4626'), (1, '#8c643a')), 410, True, False, 8); planks('panel3', 4, ((0, '#1a0c06'), (.35, '#38200f'), (.65, '#54321a'), (1, '#724a28')), 430, False, False)
# ---------- решётка
def grate(n, c0, c1, seed):
    f1, hf = fbm(1.8, seed), fbm(.6, seed + 1); a = np.abs(((X + Y) % 32) - 16); b = np.abs(((X - Y) % 32) - 16); bar = np.maximum(sm(9, 13, a), sm(9, 13, b)); e = np.minimum(np.minimum(X % 128, 128 - X % 128), np.minimum(Y % 128, 128 - Y % 128)); fr = 1 - sm(5, 8, e); m = np.maximum(bar, fr); h = m * .6 + fr * .35 + bar * (a < b) * .08; c = ramp(np.clip(f1 * .7 + hf * .4, 0, 1), (0, c0), (1, c1)); c = mix(c, hx('#4a2814') * np.ones((N, N, 1)), sm(.56, .72, f1) * .6); c *= (light(h * 5, .9) * cav(h, 4, 1.0))[..., None]; save(n, mix(hx('#07080a') * np.ones((N, N, 1)), c, sm(.3, .6, m)), colors=32, sharp=.5)
grate('grt', '#24282c', '#767e84', 450)
# ---------- потолок: кессоны с болтами
def coffer(n, base, seed, rust, **kw):
    d, ids, lx, ly = rect([(a, b, a + 256, b + 256) for a in (0, 256) for b in (0, 256)]); f1, f2, hf = fbm(2.0, seed, lo=5), fbm(1.2, seed + 1, lo=4), fbm(.5, seed + 2); inn = sm(34, 42, d); h = (1 - inn) * .7 - (1 - sm(0, 4, d)) * .4 + sm(64, 70, d) * .25 + f2 * .14; h, rm = rivets(h, [(a + x, b + y) for a in (0, 256) for b in (0, 256) for x in (20, 80, 140, 200) for y in (20,)] + [(a + 20, b + y) for a in (0, 256) for b in (0, 256) for y in (80, 140, 200)], 8, .5); v = np.clip(f1 * .55 + f2 * .4 + hf * .2 - inn * .22, 0, 1); c = ramp(v, *base); c = mix(c, ramp(f2, *rust), sm(.5, .7, f1 * .8 + G(rm, 4) * .3 + (1 - sm(0, 8, d)) * .15) * .7); c *= (light(h * 6, .9) * cav(h, 10, 1.0))[..., None]; save(n, c, **kw)
coffer('cei', ((0, '#0e0807'), (.4, '#1e1210'), (.7, '#321e1a'), (1, '#4a302a')), 470, RUST); coffer('ceil', ((0, '#171513'), (.4, '#2a2724'), (.7, '#3e3a35'), (1, '#57514a')), 490, RUST); coffer('exceil', ((0, '#060609'), (.4, '#0f0f15'), (.7, '#1a1a22'), (1, '#2a2a34')), 510, ((0, '#2a1a08'), (.6, '#6a4a18'), (1, '#a87a30')))
# ---------- мрамор биржи
def marble(n, base, vein, seed, grid, gold=None, chk=0, **kw):
    w = fbm(2.4, seed); f2, hf = fbm(1.5, seed + 1), fbm(.5, seed + 2); q = np.zeros((N, N)); d, ids, *_ = rect([(a, b, a + grid, b + grid) for a in range(0, N, grid) for b in range(0, N, grid)])
    for k in range(5): t = fbm(3.6, seed + 10 + k, 1 + .3 * k, 1.5) + (fbm(2.2, seed + 50 + k) - .5) * .05; q = np.maximum(q, (1 - sm(.001, .010 + .004 * (k % 3), np.abs(t - .5))) * (.25 + .75 * sm(.4, .65, fbm(2.8, seed + 30 + k))))
    v = np.clip(w * .6 + f2 * .3 + hf * .12 + (((X // grid + Y // grid) % 2) - .5) * chk, 0, 1); c = ramp(v, *base); c = mix(c, hx(vein) * np.ones((N, N, 1)), q * .80); e = sm(0, 4, d); h = e * .5 + f2 * .05
    if gold: m = (1 - sm(3, 5, d)); c = mix(c, ramp(np.clip(f2 * .8 + hf * .4, 0, 1), (0, '#3a240a'), (.5, '#8a6420'), (1, '#e0b050')), m); h = h + m * .5
    else: c *= (.3 + .7 * e)[..., None]
    c *= (light(h * 5, .7))[..., None]; save(n, c, **kw)
marble('exmar', ((0, '#08080c'), (.4, '#14141b'), (.7, '#20202a'), (1, '#34343f')), '#b08a50', 530, 128); marble('exflo', ((0, '#07070b'), (.35, '#111118'), (.65, '#1e1e28'), (1, '#30303c')), '#8c8676', 550, 128, gold=1, chk=.55); marble('extop', ((0, '#0c0c12'), (.4, '#181820'), (.7, '#262630'), (1, '#3a3a46')), '#a07c48', 570, 256, gold=1)
# ---------- карамельная корка, сироп
def crust():
    a, b, i = worley(70, 590, 50); a2, b2, i2 = worley(420, 591, 20); f1, f2, hf = fbm(1.8, 592, lo=5), fbm(1.1, 593), fbm(.5, 594); fc = rid(i, 595) * .4 + rid(i2, 596) * .22; h = fc * 1.6 + (b - a) / 60 * .9 + G(f2, 1.4) * .10; pit = sm(.64, .72, fbm(1.2, 597)); h -= pit * .4; v = np.clip(fc * .8 + f1 * .45 + hf * .15 - .12, 0, 1); c = ramp(v, (0, '#2e1404'), (.3, '#6a3408'), (.6, '#a85e10'), (.85, '#d88a22'), (1, '#f4b850')); L = light(h * 5, .9); c *= (L * cav(h, 6, .9))[..., None]; c += (np.clip(L - 1.22, 0, 1) * .5)[..., None] * hx('#ffe0a0'); save('crt', c, colors=64)
crust()
# ---------- природа острова (512 px: тайл крупный)
def ground(n, base, seed, f, out=512, **kw): h, v, ex = f(seed); c = ramp(np.clip(v, 0, 1), *base); c = ex(c) if ex else c; c *= (light(h * 4, .8) * cav(h, 4, .8))[..., None]; save(n, c, out=out, sharp=.5, **kw)
def f_sand(s): a, b, i = worley(240, s + 5); sh = np.clip(1 - a / 5, 0, 1) * (rid(i, s) > .8); rp = np.sin((Y + (fbm(2.4, s) - .5) * 150) * .165) * .5 + .5; h = rp * .30 + fbm(2.0, s + 1) * .5 + sh * .6; v = rp * .22 + fbm(2, s + 2) * .4 + fbm(.3, s + 3) * .5 - .08; return h, v, lambda c: mix(c, hx('#e8dcc8') * np.ones((N, N, 1)), sh * .7)
def f_grass(s): g = np.maximum(np.maximum(fbm(1.1, s, 4, 1), fbm(1.1, s + 1, 3.4, 1.1)), fbm(1.1, s + 2, 5, .9)); h = g * 1.2 + fbm(2, s + 3) * .4; return h, sm(.45, .85, g) * .7 + fbm(1.8, s + 4) * .5 + fbm(.4, s + 5) * .2 - .18, lambda c: mix(c, hx('#7a5a30') * np.ones((N, N, 1)), sm(.62, .74, fbm(2.2, s + 6)) * .5)
def f_jung(s):
    h = fbm(1.6, s) * .4; v = fbm(1.8, s + 1) * .4
    for k in range(5): a, b, i = worley(260, s + 10 + k, 26); lf = sm(1.5, 7, b - a) * (rid(i, s + 20 + k) > .45); h = h * (1 - lf) + lf * (h + .16 + rid(i, s + 30 + k) * .15); v = v * (1 - lf) + lf * (rid(i, s + 40 + k) * .85 + .1 + fbm(1, s + 50 + k) * .15)
    return h * 1.5, v, None
def f_path(s): a, b, i = worley(330, s, 14); st = sm(2, 6, b - a) * (rid(i, s + 1) > .5); h = fbm(1.1, s + 2) * .5 + st * (1.0 + .5 * rid(i, s + 3)); return G(h, .8), fbm(1.4, s + 4) * .55 + fbm(.4, s + 5) * .3 + st * (.1 + .3 * rid(i, s + 6)) - .12, None
def f_rock(s): a, b, i = worley(46, s, 110); a2, b2, i2 = worley(220, s + 1, 40); cr = 1 - sm(0, 5, b - a); h = fbm(3.0, s + 2) * 3.2 + (b2 - a2) / 40 * .5 + rid(i, s + 3) * .9 - cr * .9 + fbm(2.2, s + 9, 1, 3) * .8; return h, fbm(1.7, s + 4) * .55 + fbm(.5, s + 5) * .3 + rid(i, s + 6) * .2 - cr * .3 - .02, lambda c: mix(c, hx('#5a5a30') * np.ones((N, N, 1)), sm(.6, .74, fbm(1.8, s + 7)) * .4)
ground('sand', ((0, '#8a7450'), (.4, '#b29a70'), (.7, '#ccb68a'), (1, '#e2d0a8')), 610, f_sand); ground('grass', ((0, '#142408'), (.35, '#2c4a14'), (.65, '#4c7224'), (1, '#86a644')), 630, f_grass); ground('jungle', ((0, '#140e08'), (.3, '#3a2a14'), (.55, '#5c4a22'), (.8, '#566a26'), (1, '#9a8a44')), 650, f_jung); ground('path', ((0, '#33241a'), (.4, '#5e4832'), (.7, '#846a4c'), (1, '#b09a7c')), 690, f_path); ground('rock', ((0, '#262320'), (.4, '#504a42'), (.7, '#766e62'), (1, '#a49a88')), 710, f_rock)
# ---------- карты яркости для атласов деталей (mob_tex.py, стили p*)
def lum(n, v, h, k=5): c = np.clip(v, 0, 1) * light(h * k, .8) * cav(h, 4, .7); save(n, np.repeat(c[..., None], 3, 2), colors=128, sat=0, grain=.02); RAW.append(n)
RAW = []; f1, f2, hf = fbm(2.4, 800), fbm(1.3, 801), fbm(.5, 802); pit = sm(.64, .72, fbm(1.2, 803)); lum('r_metal', f1 * .55 + f2 * .30 + hf * .18 + fbm(1.1, 804, 1, 20) * .12 - pit * .22, f2 * .16 - pit * .3)
g1 = fbm(1.3, 806, .3, 9); lum('r_wood', g1 * .75 + fbm(2.4, 807) * .3 + fbm(.8, 808, .3, 14) * .2 - .1, g1 * .6); a, b, i = worley(90, 810, 40); lum('r_rock', rid(i, 811) * .35 + fbm(1.8, 812) * .5 + fbm(.6, 813) * .25 - .05, rid(i, 814) * .6 + (b - a) / 60 + fbm(2, 815) * .4)
# ---------- сборка
PACK = {k: v for k, v in OUT.items() if k not in RAW}; tot = sum(len(b) for b, _ in PACK.values()); js = '/* текстуры окружения: генерирует dev/tools/tex_retro.py, руками не править */\nwindow.__UGT=' + json.dumps({k: 'data:image/png;base64,' + base64.b64encode(b).decode() for k, (b, _) in PACK.items()}, separators=(',', ':')) + ';\n'
open(os.path.join(MODELS, 'textures.js'), 'w', newline='\n').write(js); print(len(OUT), 'текстур', tot // 1024, 'КБ', '→ models/textures.js', len(js) // 1024, 'КБ')
if len(sys.argv) > 1:
    os.makedirs(sys.argv[1], exist_ok=True); ks = list(OUT); cc = 8; im = Image.new('RGB', (cc * 260, (len(ks) + cc - 1) // cc * 260))
    for i, k in enumerate(ks): t = OUT[k][1]; w = Image.new('RGB', (512, 512)); [w.paste(t, (a, b)) for a in range(0, 512, t.width) for b in range(0, 512, t.height)]; im.paste(w.crop((128, 128, 384, 384)), (i % cc * 260, i // cc * 260)); t.save(os.path.join(sys.argv[1], k + '.png'))
    im.save(os.path.join(sys.argv[1], 'sheet.png'))
