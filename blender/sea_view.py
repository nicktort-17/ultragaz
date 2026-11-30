# Вид яхты и моря пива без игры: сцена и свет — vibe_view.py (карта dev/parts/l3_map.json), море — настоящий шейдер из dev/parts/sea.js через модуль gpu.
#   VIBE_ID=l3 VIBE_SCENE=<ug_mob>/l3_scene.json blender -b <ug_mob>/l3kit.blend -P blender/sea_view.py -- <папка вывода> [виды];  SEA_T — время, SEA_N — кадров через 0,2 с
import bpy, gpu, os, re, sys
gpu.init(); HERE0 = os.path.dirname(os.path.abspath(__file__)); VSRC = open(os.path.join(HERE0, 'vibe_view.py'), encoding='utf8').read(); __file__ = os.path.join(HERE0, 'vibe_view.py')
exec(VSRC.split("\nfor n, (a, b) in VW.items():")[0])
from gpu_extras.batch import batch_for_shader
PARTS = os.path.join(HERE0, '..', 'dev', 'parts'); JS = open(os.path.join(PARTS, 'sea.js'), encoding='utf8').read(); BW = open(os.path.join(PARTS, 'beer_world.js'), encoding='utf8').read(); SW = eval(re.search(r'const SEA_W=(\[\[.*?\]\]);', BW).group(1))
summ = ''.join('{float q=(%.3f*p.x+%.3f*(p.y+uT*3.))*%.4f+uT*%.2f+%.2f;r.x+=%.3f*sin(q);float c=%.3f*%.4f*cos(q);r.y+=c*%.3f;r.z+=c*%.3f;}' % (dx, dz, 6.2832 / l, s, ph, a, a, 6.2832 / l, dx, dz) for dx, dz, a, l, s, ph in SW)
core = re.search(r'const SEA_GLSL=`(.*?)`;', JS, re.S).group(1); fs = re.search(r"const SEA_FS=`(.*?)`\+SEA_GLSL\+`(.*?)`;", JS, re.S); FS = fs.group(1).replace('${SEA_SUM()}', summ) + core + fs.group(2); v3 = lambda q: 'vec3(%f,%f,%f)' % tuple(q); W_, H_ = sc.render.resolution_x, sc.render.resolution_y; M2 = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); TM = float(os.environ.get('SEA_T', '12'))
for o in list(bpy.data.objects):
    if o.name.startswith('SEAQ'): bpy.data.objects.remove(o)
U_ = np.linspace(-1, 1, 261); G1 = np.sign(U_) * np.abs(U_) ** 2.1 * 310; GX, GZ = np.meshgrid(G1, G1); IX = np.arange(260 * 261).reshape(260, 261)[:, :-1].ravel(); TRI = np.concatenate([np.stack([IX, IX + 261, IX + 1], 1), np.stack([IX + 1, IX + 261, IX + 262], 1)])
def seah(x, z, t): z = z + t * 3; return sum(a * np.sin((dx * x + dz * z) * 6.2832 / l + t * s + ph) for dx, dz, a, l, s, ph in SW)
def tex(a): h, w = a.shape[:2]; return gpu.types.GPUTexture((w, h), format='RGBA32F', data=gpu.types.Buffer('FLOAT', w * h * 4, np.ascontiguousarray(a, np.float32).ravel()))
DM = bpy.data.materials.new('dist'); DM.use_nodes = True; nt = DM.node_tree; nt.nodes.clear(); cd_ = nt.nodes.new('ShaderNodeCameraData'); e_ = nt.nodes.new('ShaderNodeEmission'); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(cd_.outputs['View Distance'], e_.inputs[0]); nt.links.new(e_.outputs[0], o_.inputs[0])
def px(f): im = bpy.data.images.load(f); a = np.empty(W_ * H_ * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(H_, W_, 4)
def shader(cam_p):
    i = gpu.types.GPUShaderCreateInfo(); f = gpu.types.GPUStageInterfaceInfo('sea'); f.smooth('VEC3', 'vW'); i.sampler(0, 'FLOAT_2D', 'sDist'); i.push_constant('MAT4', 'VP'); i.push_constant('FLOAT', 'uT'); i.vertex_in(0, 'VEC3', 'position'); i.vertex_out(f); i.fragment_out(0, 'VEC4', 'fragC'); i.vertex_source('void main(){vW=position;gl_Position=VP*vec4(position,1.);}')
    body = re.sub(r'(uniform|varying)[^;]+;', '', FS).replace('void main(){', 'void main(){if(distance(vW,cameraPosition)>texelFetch(sDist,ivec2(gl_FragCoord.xy),0).r+.05)discard;', 1); i.fragment_source('#define gl_FragColor fragC\nconst vec3 cameraPosition=%s,uSun=%s,uFog=%s;const float uFn=%f,uFf=%f;\n' % (v3(cam_p), v3((.32, .13, -.94)), v3(rgb(C['fog'][0])), *C['fog'][1:]) + body); return gpu.shader.create_from_info(i)


def shot(n, a, b, N_=1):
    cam.location = G(*a); cam.rotation_euler = (G(*b) - G(*a)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update(); f1, f2 = os.path.join(OUT, 'se_c.exr'), os.path.join(OUT, 'se_d.exr'); sc.render.image_settings.color_depth = '16'; sc.render.filepath = f1; bpy.ops.render.render(write_still=True); sc.view_layers[0].material_override = DM; sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '32'; sc.render.filepath = f2; bpy.ops.render.render(write_still=True); sc.view_layers[0].material_override = None; sc.render.film_transparent = False
    ci, di = px(f1), px(f2)[..., :1]; TC = tex(np.clip(ci, 0, 1))
    al = px(f2)[..., 3:4]; di = np.where(al < .5, 900, di / np.maximum(al, .5)); TD = tex(np.repeat(di, 4, 2)); VP = cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=W_, y=H_) @ cam.matrix_world.inverted() @ M2; s = shader(a)
    for kf in range(N_):
        t = TM + kf * .2; Y = -4 + seah(GX, GZ - 20, t); ps = np.stack([GX, Y, GZ - 20], -1).reshape(-1, 3).astype(np.float32); off = gpu.types.GPUOffScreen(W_, H_, format='RGBA16F')
        with off.bind():
            fb = gpu.state.active_framebuffer_get(); fb.clear(color=(0, 0, 0, 1), depth=1.0); i = gpu.types.GPUShaderCreateInfo(); i.sampler(0, 'FLOAT_2D', 'im'); i.vertex_in(0, 'VEC2', 'pos'); i.fragment_out(0, 'VEC4', 'fragC'); i.vertex_source('void main(){gl_Position=vec4(pos,0.,1.);}'); i.fragment_source('void main(){fragC=vec4(texelFetch(im,ivec2(gl_FragCoord.xy),0).rgb,1.);}'); q = gpu.shader.create_from_info(i); gpu.state.blend_set('NONE'); gpu.state.depth_test_set('NONE'); gpu.state.depth_mask_set(False); q.bind(); q.uniform_sampler('im', TC); batch_for_shader(q, 'TRI_FAN', {'pos': [(-1, -1), (1, -1), (1, 1), (-1, 1)]}).draw(q)
            gpu.state.depth_test_set('LESS'); gpu.state.depth_mask_set(True); s.bind(); s.uniform_float('VP', VP); s.uniform_float('uT', t); s.uniform_sampler('sDist', TD); batch_for_shader(s, 'TRIS', {'position': ps}, indices=TRI.astype(np.int32)).draw(s); out = np.array(fb.read_color(0, 0, W_, H_, 4, 0, 'FLOAT').to_list(), np.float32).reshape(H_, W_, 4)
        off.free(); f = os.path.join(OUT, 'se_o.exr'); im = bpy.data.images.new('so', W_, H_, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; out[..., 3] = 1; im.pixels.foreach_set(out.ravel()); im.filepath_raw = f; im.file_format = 'OPEN_EXR'; im.save(); bpy.data.images.remove(im); post(f, os.path.join(OUT, 'se_%s.png' % (n if not kf else '%s_%02d' % (n, kf))))
    print('RESULT', n, out[..., :3].mean())


for n, (a, b) in VW.items():
    if not WANT or n in WANT: shot(n, a, b, int(os.environ.get('SEA_N', '1')))
