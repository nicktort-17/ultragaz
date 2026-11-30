# Проверки карты по коробкам (общие для генераторов уровней): достижимость, застревание, появления врагов, проход танка, мерцание граней.
# Метрики игрока (index.html, updPlayer): бег 13 м/с, прыжок +2,24 м, отскок от стены +2 м, ступень до 0,55 м, рост 1,75, гравитация 27.
import math
import numpy as np
G = .5


class Check:
    def __init__(s, S, lo, hi, pits=-3):
        s.S, s.lo, s.hi, s.pit = S, lo, hi, pits; s.N = tuple(int((b - a) / G) for a, b in zip(lo, hi)); s.sol = np.zeros(s.N, bool); s.err = []
        for b in S['boxes']:
            x, y, z, w, h, d = b[:6]; r = lambda c, e, a, n: (max(0, int(math.ceil((c - e / 2 - a) / G - .5 - 1e-6))), max(0, int(math.ceil((c + e / 2 - a) / G - .5 - 1e-6))))
            i0, i1 = r(x, w, lo[0], 0); k0, k1 = r(z, d, lo[2], 0); j0, j1 = [int(math.ceil((v - lo[1]) / G - .5 - 1e-6)) for v in (y, y + h)]; i1 = max(i1, i0 + 1); k1 = max(k1, k0 + 1); j1 = max(j1, j0 + 1); s.sol[i0:i1, max(0, j0):max(0, j1), k0:k1] = True
        s.cell = lambda p: tuple(int((p[q] + (.01 if q == 1 else 0) - lo[q]) / G) for q in range(3)); s.pos = lambda c: tuple(round(lo[q] + (c[q] + (.5 if q != 1 else 0)) * G, 1) for q in range(3)); s.stands()

    def free(s, i, j, k): return 0 <= i < s.N[0] and 0 <= j < s.N[1] and 0 <= k < s.N[2] and not s.sol[i, j, k]

    def stands(s):
        f = np.zeros_like(s.sol); f[:, 1:, :] = s.sol[:, :-1, :] & ~s.sol[:, 1:, :]
        for q in range(1, 4): f[:, :-q, :] &= ~s.sol[:, q:, :]
        s.stand = {}
        for i, j, k in np.argwhere(f): s.stand.setdefault((int(i), int(k)), []).append(int(j))

    def drop(s, i, j, k):
        while j > 0 and not s.sol[i, j - 1, k]: j -= 1
        return j

    def clear(s, i0, j, k0, i1, k1, hh=3):
        n = max(abs(i1 - i0), abs(k1 - k0), 1); return all(s.free(round(i0 + (i1 - i0) * t / n), j + q, round(k0 + (k1 - k0) * t / n)) for t in range(n + 1) for q in range(hh))

    def arc(s, x, y, z, vx, vy, vz):
        for _ in range(500):
            dt = .02; x += vx * dt; z += vz * dt; y += vy * dt; vy -= 27 * dt; c = s.cell((x, y, z))
            if not all(0 <= v < m for v, m in zip(c, s.N)): return None
            if s.sol[c]:
                if vy < 0: return (c[0], c[1] + 1, c[2])
                if s.free(c[0], c[1] - 1, c[2]) and vy > 0 and not s.free(c[0], c[1], c[2]): pass
                x -= vx * dt; z -= vz * dt; vx = vz = 0
                if vy > 0 and s.sol[s.cell((x, y, z))]: return 'bump'
        return None

    def reach(s, starts, wallj=False):
        """клетки, куда можно дойти: шаг, прыжок, падение, гейзер; wallj — ещё и отскок от стены"""
        q = []; vis = set(); ex = {}; s.par = {}
        for p in starts: c = s.cell(p); c = (c[0], s.drop(*c), c[2]); q.append(c); vis.add(c)
        for p in s.S['pads']:
            c = s.cell(p[:3]); a = s.arc(p[0], p[1] + .3, p[2], *p[3:6])
            if a is None or a == 'bump': s.err.append('гейзер %s: %s' % (p[:3], 'упирается в потолок' if a else 'за карту')); continue
            for di in range(-2, 3):
                for dk in range(-2, 3): ex.setdefault((c[0] + di, c[2] + dk), []).append((a, c[1]))
        R = [(a, c) for a in range(-12, 13, 2) for c in range(-12, 13, 2) if 0 < a * a + c * c <= 144]
        while q:
            i, j, k = q.pop(); nx = []
            for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if s.free(i + a, j + 1, k + c) and s.free(i + a, j + 2, k + c): nx.append((i + a, s.drop(i + a, j + 1, k + c), k + c))
            for a, c in R:
                for jt in s.stand.get((i + a, k + c), ()):
                    up = jt - j
                    if -2 <= up <= 4 and (i + a, jt, k + c) not in vis and all(s.free(i, j + h, k) for h in range(max(up, 0) + 4)) and s.clear(i, max(j, jt) + 1, k, i + a, k + c, 2): nx.append((i + a, jt, k + c))
            if wallj and any(not s.free(i + a, j + 5, k + c) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2))):
                for a in range(-6, 7):
                    for c in range(-6, 7):
                        for jt in s.stand.get((i + a, k + c), ()):
                            if 4 < jt - j <= 8 and (i + a, jt, k + c) not in vis and all(s.free(i, j + h, k) for h in range(jt - j + 3)) and s.clear(i, jt, k, i + a, k + c, 3): nx.append((i + a, jt, k + c))
            for tgt, jy in ex.get((i, k), ()):
                if abs(jy - j) <= 1: nx.append((tgt[0], s.drop(*tgt) if s.free(*tgt) else tgt[1], tgt[2]))
            for c in nx:
                if c[1] * G + s.lo[1] < s.pit or not (0 <= c[0] < s.N[0] and 0 <= c[2] < s.N[2]): continue      # за борт — не считаем
                if c not in vis: vis.add(c); q.append(c); s.par[c] = (i, j, k)
        return vis

    def near(s, V, p, r=2, dy=2): c = s.cell(p); return any((c[0] + a, c[1] + b, c[2] + d) in V for a in range(-r, r + 1) for d in range(-r, r + 1) for b in range(-dy, dy + 1))

    def trace(s, p, n=14):
        c0 = s.cell(p); L = [c for c in s.par if max(abs(c[0] - c0[0]), abs(c[1] - c0[1]), abs(c[2] - c0[2])) <= 1]; c = L[0] if L else None; out = []
        while c: out.append(s.pos(c)); c = s.par.get(c)
        k = max(1, len(out) // n); return out[::k][::-1]

    def rooms(s, start, V, VW):
        for R in s.S['level']['rooms']:
            if not s.near(V, R['cp']): s.err.append('чекпоинт недостижим: ' + R['name'])
            for p in R['sp']:
                c = s.cell(p)
                if not any(s.free(c[0], c[1] + h, c[2]) for h in range(3)): s.err.append('появление в стене: %s %s' % (R['name'], p))
                if not (s.near(V, p) or s.near(VW, p)): s.err.append('появление недостижимо: %s %s' % (R['name'], p))
        for p in s.S.get('secrets', []):
            if not s.near(VW, p): s.err.append('тайник недостижим: %s' % p)

    def traps(s, V, goal, box=None):
        """из каждого места, куда можно попасть, есть путь к цели (грубо: волной от цели по обратным шагам и прыжкам)"""
        gv = s.cell(goal); gv = (gv[0], s.drop(*gv), gv[2]); good = {gv}; fr = [gv]; byc = {}
        for c in V: byc.setdefault((c[0], c[2]), []).append(c[1])
        R = [(a, c) for a in range(-6, 7) for c in range(-6, 7) if 0 < a * a + c * c <= 36]; pad = {}
        for p in s.S['pads']:
            a = s.arc(p[0], p[1] + .3, p[2], *p[3:6])
            if a and a != 'bump': t = (a[0], s.drop(*a) if s.free(*a) else a[1], a[2]); pad.setdefault(t, []).append(s.cell(p[:3]))
        while fr:
            i, j, k = fr.pop()
            for a, c in R:
                for jf in byc.get((i + a, k + c), ()):
                    n = (i + a, jf, k + c)
                    if n in good: continue
                    up = j - jf; d = max(abs(a), abs(c))
                    if up <= 4 and (up >= -2 or d <= 3) and s.clear(i + a, max(j, jf) + 1, k + c, i, k, 2): good.add(n); fr.append(n)
            for t, cs in pad.items():
                if abs(t[0] - i) <= 1 and abs(t[2] - k) <= 1 and abs(t[1] - j) <= 1:
                    for c in cs:
                        for di in (-1, 0, 1):
                            for dk in (-1, 0, 1):
                                for jf in byc.get((c[0] + di, c[2] + dk), ()):
                                    n = (c[0] + di, jf, c[2] + dk)
                                    if abs(jf - c[1]) <= 1 and n not in good: good.add(n); fr.append(n)
        bad = [s.pos(c) for c in V if c not in good]; return bad

    def zfight(s, eps=.004, area=.05):
        vb = [b for b in s.S['boxes'] + s.S['deco'] if b[6]]; E = [(b[0] - b[3] / 2, b[0] + b[3] / 2, b[1], b[1] + b[4], b[2] - b[5] / 2, b[2] + b[5] / 2, b[6]) for b in vb]; out = []
        for a in range(len(E)):
            for c in range(a + 1, len(E)):
                A, C = E[a], E[c]
                for ax in range(3):
                    o = [q for q in range(3) if q != ax]; ov = 1
                    for q in o: ov *= max(0, min(A[q * 2 + 1], C[q * 2 + 1]) - max(A[q * 2], C[q * 2]))
                    if ov < area: continue
                    for sd in (0, 1):
                        if abs(A[ax * 2 + sd] - C[ax * 2 + sd]) < eps and A[6] != C[6]:
                            pt = [0, 0, 0]; pt[ax] = A[ax * 2 + sd] + (.3 if sd else -.3)
                            for q in o: pt[q] = (max(A[q * 2], C[q * 2]) + min(A[q * 2 + 1], C[q * 2 + 1])) / 2
                            cc = s.cell(pt)
                            if all(0 <= v < m for v, m in zip(cc, s.N)) and not s.sol[cc]: out.append('совпадающие грани %s%s %.2f м²: %s %s | %s %s' % ('xyz'[ax], '-+'[sd], ov, A[6], [round(v, 2) for v in A[:6]], C[6], [round(v, 2) for v in C[:6]]))
        return out
