# Пенный вал и бассейн с пивом без игры: настоящие шейдеры из dev/parts/sea.js через модуль gpu.
#   blender -b -P blender/sea_parts.py -- <папка вывода>  → sea_wave.png, sea_pool.png
import bpy, gpu, math, os, re, sys
import numpy as np
from mathutils import Matrix, Vector
from gpu_extras.batch import batch_for_shader
gpu.init(); OUT = sys.argv[sys.argv.index('--') + 1]; W, H = 1120, 630
J = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dev', 'parts', 'sea.js'), encoding='utf8').read(); CORE = re.search(r'const SEA_GLSL=`(.*?)`;', J, re.S).group(1)


def shader(n, cam):
    m = re.search(r"const %s_FS='(.*?)'\+SEA_GLSL\+`(.*?)`;" % n, J, re.S); f = gpu.types.GPUStageInterfaceInfo('v' + n); i = gpu.types.GPUShaderCreateInfo()
    for v in ('vW', 'vL', 'vN'): f.smooth('VEC3', v)
    i.push_constant('MAT4', 'VP'); i.push_constant('FLOAT', 'uT'); i.vertex_in(0, 'VEC3', 'position'); i.vertex_in(1, 'VEC3', 'nrm'); i.vertex_out(f); i.fragment_out(0, 'VEC4', 'fragC'); i.vertex_source('void main(){vW=position;vL=position;vN=nrm;gl_Position=VP*vec4(position,1.);}')
    i.fragment_source('#define gl_FragColor fragC\nconst vec3 cameraPosition=vec3(%f,%f,%f),uSun=vec3(.32,.13,-.94),uFog=vec3(1.,.55,.42);const float uFn=62.,uFf=275.;\n' % cam + re.sub(r'(uniform|varying)[^;]+;', '', m.group(1) + CORE + m.group(2))); return gpu.shader.create_from_info(i)


def bez(p0, p1, p2, p3, n=14): return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3)) for t in (k / n for k in range(1, n + 1))]


def wave():
    L = [(-4.2, 0)] + bez((-4.2, 0), (-2.8, .3), (-1.4, 2.2), (.2, 2.9)) + bez((.2, 2.9), (1.3, 3.15), (2.3, 2.6), (2.1, 1.85)) + bez((2.1, 1.85), (1.9, 1.35), (1.3, 1.5), (1.45, 1.05)) + bez((1.45, 1.05), (1.6, .6), (2.4, .25), (3.2, 0)); P, N, I = [], [], []
    for (a, b), (c, d) in zip(L, L[1:]):
        n = Vector((-(d - b), c - a, 0)); n.normalize(); k = len(P); P += [(a, b, -14), (c, d, -14), (c, d, 14), (a, b, 14)]; N += [tuple(n)] * 4; I += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    return P, N, I


def pool(): return [(-4.6, .44, -5.6), (4.6, .44, -5.6), (4.6, .44, 5.6), (-4.6, .44, 5.6)], [(0, 1, 0)] * 4, [(0, 1, 2), (0, 2, 3)]


def shot(n, geo, cam, at):
    P, N, I = geo; s = shader(n, cam); z = (Vector(cam) - Vector(at)).normalized(); x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x); V = Matrix((x, y, z)).to_4x4() @ Matrix.Translation(-Vector(cam)); f = 1 / math.tan(math.radians(34)); nr, fr = .05, 200
    PM = Matrix(((f * H / W, 0, 0, 0), (0, f, 0, 0), (0, 0, (fr + nr) / (nr - fr), 2 * fr * nr / (nr - fr)), (0, 0, -1, 0))); off = gpu.types.GPUOffScreen(W, H, format='RGBA16F')
    with off.bind():
        fb = gpu.state.active_framebuffer_get(); fb.clear(color=(.32, .16, .34, 1), depth=1.0); gpu.state.depth_test_set('LESS'); gpu.state.depth_mask_set(True); s.bind(); s.uniform_float('VP', PM @ V); s.uniform_float('uT', 12.4); batch_for_shader(s, 'TRIS', {'position': P, 'nrm': N}, indices=I).draw(s); a = np.array(fb.read_color(0, 0, W, H, 4, 0, 'FLOAT').to_list(), np.float32).reshape(H, W, 4)
    off.free(); a[..., 3] = 1; im = bpy.data.images.new(n, W, H); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.clip(a, 0, 1).ravel()); im.filepath_raw = os.path.join(OUT, 'sea_%s.png' % n.lower()); im.file_format = 'PNG'; im.save(); print('RESULT', n)


shot('WAVE', wave(), (9.5, 1.8, 3), (0, 1.4, -4)); shot('POOL', pool(), (2, 2.6, 9), (0, .3, 0))
