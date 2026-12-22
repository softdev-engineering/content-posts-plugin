"""Set y herramientas del estilo realista (Blender 5.3, Cycles). Lo importa el escena3d.py de cada video.

  import os,sys; sys.path.insert(0, os.environ['REALISTA'])
  from base import *
  ... crear objetos ...
  def poner(t): ...        # t = segundos del video; deja TODO en su sitio para ese instante
  correr(poner)

Unidades: metros reales (un celular mide 0,16). +X derecha, -Y hacia la cámara, +Z arriba. La mesa está en z=0.
Lo corre realista.sh (previa y cuadros); no hace falta llamar a Blender a mano."""
import bpy, bmesh, json, math, os, subprocess, sys, time
from mathutils import Vector as V

AQUI = os.path.dirname(os.path.abspath(__file__)); A = os.environ['REALISTA_ASSETS'] + '/'
D = os.environ['CARPETA']; X = D + '/tex/'
rad = math.radians; COL = json.load(open(D + '/brand.json')).get('colors') or {}
def hexa(h):
    """'#rrggbb' -> color lineal de Blender"""
    c = [int(h.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4)]; return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)
ROSA = hexa(COL.get('pink', '#ff2369')); TINTA = hexa(COL.get('ink', '#0f1020'))   # lo clave y el fondo de la marca
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection

# ---------- tiempos de la voz
W = json.load(open(D + '/words.json'))                                  # W[frase][palabra] = segundo en que se dice
VOZ = json.load(open(D + '/assets/voz/voice.json'))
S = [l['start'] for l in VOZ['lines']]; DUR = VOZ['duration_s'] + 3; FPS = 24

# ---------- movimiento
def s01(x): x = min(1, max(0, x)); return x*x*x*(x*(6*x-15)+10)
def K(t, ks):
    """valor suave entre claves [(segundo, valor), ...]; valor = número o tupla"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, u), (b, v) in zip(ks, ks[1:]):
        if t <= b:
            p = s01((t-a)/(b-a)); return tuple(x+(y-x)*p for x, y in zip(u, v)) if hasattr(u, '__len__') else u+(v-u)*p
    return ks[-1][1]
def rebote(t, t0, d=.5):
    """0 antes de t0, 1 después de d segundos, con un pasito de más: escala de algo que aparece"""
    x = (t-t0)/d; return 0 if x <= 0 else 1 if x >= 1 else 1+2.2*(x-1)**3+1.2*(x-1)**2
def aparecer(o, t, t0, d=.5, escala=1):
    r = rebote(t, t0, d); o.hide_render = r <= 0; o.scale = (max(.001, escala*r),)*3; return r
def caer(t, t0, alto=.075, d=.32):
    """(visible, altura sobre su sitio, aplastamiento en z) de algo que cae y rebota una vez"""
    x = (t-t0)/d; h = (1-min(1, max(0, x))**2)*alto
    if x > 1: y = (x-1)/.7; h = .007*4*y*(1-y) if y < 1 else 0
    return x > 0, h, 1-.12*math.exp(-((x-1)/.12)**2) if x > .6 else 1

# ---------- materiales y formas
def mat(n, color=(1, 1, 1), rough=.5, metal=0, img=None, emit=0, coat=0):
    """img = PNG de <carpeta>/tex/; emit > 0 la hace brillar como una pantalla"""
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    for k, v in (('Base Color', (*color, 1)), ('Roughness', rough), ('Metallic', metal), ('Coat Weight', coat), ('Coat Roughness', .03)): b.inputs[k].default_value = v
    if img:
        x = nt.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(X+img, check_existing=True); x.extension = 'EXTEND'
        if emit: b.inputs['Base Color'].default_value = (0, 0, 0, 1); nt.links.new(x.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
        else: nt.links.new(x.outputs[0], b.inputs['Base Color'])
    return m
def losa(n, w, h, d, r, mats, cara=None, seg=10):
    """placa de esquinas redondas, de pie, con la cara hacia la cámara (-Y) y el origen en la base; cara = índice del material de la cara"""
    me = bpy.data.meshes.new(n); bm = bmesh.new(); pts = []
    for cx, cz, a0 in ((w/2-r, h-r, 0), (-w/2+r, h-r, 90), (-w/2+r, r, 180), (w/2-r, r, 270)):
        for i in range(seg+1): a = rad(a0+90*i/seg); pts.append((cx+r*math.cos(a), cz+r*math.sin(a)))
    f = bm.faces.new([bm.verts.new((x, -d/2, z)) for x, z in pts]); bm.normal_update()
    if f.normal.y > 0: f.normal_flip()
    ex = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, d, 0), verts=[v for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); uv = bm.loops.layers.uv.new('u')
    for fa in bm.faces:
        for l in fa.loops: l[uv].uv = ((l.vert.co.x+w/2)/w, l.vert.co.z/h)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n, me); col.objects.link(o)
    for m in mats: me.materials.append(m)
    if cara is not None:
        for p in me.polygons:
            if p.normal.y < -.9: p.material_index = cara
    b = o.modifiers.new('b', 'BEVEL'); b.width = min(d*.3, .0012); b.segments = 4; b.limit_method = 'ANGLE'
    return o
def carta(n, img, w=.098, h=.0353):
    """tarjeta de cartulina con una imagen (la proporción de la imagen debe ser w/h)"""
    return losa(n, w, h, .0016, .004, [mat(n+'_p', (.86, .85, .82), .6), mat(n+'_m', img=img, rough=.45)], 1)
def moneda(n, img, radio=.0118, borde=(.8, .8, .82), padre=None):
    """ficha redonda con una imagen cuadrada en la cara; mira a la cámara con rotation_euler=(rad(90),0,0)"""
    bpy.ops.mesh.primitive_cylinder_add(radius=radio, depth=radio*.2, vertices=96); o = bpy.context.object; o.name = n
    o.data.materials.append(mat(n+'_b', borde, .33, coat=.3)); o.data.materials.append(mat(n+'_m', img=img, rough=.35, coat=.3)); uv = o.data.uv_layers[0].data
    for p in o.data.polygons:
        p.use_smooth = abs(p.normal.z) < .5
        if p.normal.z > .9:
            p.material_index = 1
            for l in p.loop_indices: v = o.data.vertices[o.data.loops[l].vertex_index].co; uv[l].uv = (.5+v.x/(2*radio), .5+v.y/(2*radio))
    o.parent = padre; o.rotation_euler = (rad(90), 0, 0); return o
class letras:
    """palabra corta en letras macizas de pie con la fuente de la marca (solo en Mac: usa swift). .poner(i, base, alto_extra, aplastar) ubica la letra i"""
    def __init__(s, texto, x=0, alto=.034, color=ROSA, hueco=.0035):
        import addon_utils; addon_utils.enable('io_curve_svg'); s.o = []; m = mat('letras', color, .28, coat=.6)
        if sys.platform != 'darwin' and not all(os.path.exists(X+f'l-{ord(q)}.svg') for q in texto+'E'): raise SystemExit('letras() solo funciona en Mac: usa carta() con la palabra')
        for q in texto:
            f = X+f'l-{ord(q)}.svg'
            if not os.path.exists(f): subprocess.run(['swift', AQUI+'/letras.swift', D+'/assets/jakarta.ttf', q, f], check=True)
            antes = set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=f); o = [x for x in bpy.data.objects if x not in antes][0]
            o.data.dimensions = '2D'; o.data.fill_mode = 'BOTH'; o.data.materials.clear(); o.data.materials.append(m); s.o.append(o)
        ref = X+f'l-{ord("E")}.svg'
        if not os.path.exists(ref): subprocess.run(['swift', AQUI+'/letras.swift', D+'/assets/jakarta.ttf', 'E', ref], check=True)
        antes = set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=ref); r = [x for x in bpy.data.objects if x not in antes][0]
        bpy.context.view_layer.update(); lim = lambda o, k: (min(v[k] for v in o.bound_box), max(v[k] for v in o.bound_box))
        y0, y1 = lim(r, 1); s.e = e = alto/(y1-y0); bpy.data.objects.remove(r); cx = [lim(o, 0) for o in s.o]; an = [(b-a)*e for a, b in cx]; q = x-(sum(an)+hueco*(len(an)-1))/2; s.x = []
        for o, (a, b), w in zip(s.o, cx, an):
            o.data.extrude = .0045/e; o.data.bevel_depth = .0006/e; o.data.bevel_resolution = 3
            for sp in o.data.splines:
                for bp in sp.bezier_points:
                    for k in ('co', 'handle_left', 'handle_right'): c = getattr(bp, k).copy(); c.x -= (a+b)/2; c.y -= y0; setattr(bp, k, c)
            s.x.append(q+w/2); q += w+hueco
    def poner(s, i, y, z, extra=0, aplastar=1, giro=0): o = s.o[i]; o.location = (s.x[i], y, z+extra); o.rotation_euler = (rad(90), 0, rad(giro)); o.scale = (s.e, s.e*aplastar, s.e)

# ---------- modelos de Poly Haven (assets/<n>/<n>.blend)
def traer(n, filtro=lambda o: True):
    with bpy.data.libraries.load(A+f'{n}/{n}.blend') as (s, d): d.objects = s.objects
    os_ = [o for o in d.objects if o and filtro(o)]
    for o in os_: col.objects.link(o)
    return os_
def modelo(n, loc, giro=0, escala=1, filtro=lambda o: True):
    """trae un modelo completo colgado de un vacío que se mueve, gira y escala"""
    r = bpy.data.objects.new(n+'_raiz', None); col.objects.link(r)
    for o in traer(n, filtro):
        if not o.parent: o.parent = r
    r.location = loc; r.rotation_euler = (0, 0, rad(giro)); r.scale = (escala,)*3; return r

# ---------- luz, mesa y ambiente
def luz(n, tipo, loc, mira, e, color=(1, 1, 1), size=.2, **k):
    l = bpy.data.lights.new(n, tipo); l.energy = e; l.color = color
    if tipo == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    for a, v in k.items(): setattr(l, a, v)
    o = bpy.data.objects.new(n, l); col.objects.link(o); o.location = loc; o.rotation_euler = (V(mira)-V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def mesa(material='wood_table_001'):
    with bpy.data.libraries.load(A+f'{material}/{material}.blend') as (s, d): d.materials = s.materials
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.scale = (1.6, .9, 1); o.location = (0, .12, 0); o.data.materials.append([m for m in d.materials if m][0])
    for l, c in zip(o.data.uv_layers[0].data, [(0, 0), (1.6, 0), (1.6, .9), (0, .9)]): l.uv = c
    return o
def ambiente(hdr='warm_restaurant_night', giro=200, saturacion=.55):
    """fondo desenfocado y luz de relleno; devuelve la entrada de intensidad (.default_value)"""
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    e, mp, tc, hs = (nt.nodes.new('ShaderNode'+k) for k in ('TexEnvironment', 'Mapping', 'TexCoord', 'HueSaturation')); e.image = bpy.data.images.load(A+f'hdri/{hdr}.hdr')
    for a, b in ((tc.outputs['Generated'], mp.inputs[0]), (mp.outputs[0], e.inputs[0]), (e.outputs[0], hs.inputs['Color']), (hs.outputs[0], bg.inputs[0])): nt.links.new(a, b)
    hs.inputs['Saturation'].default_value = saturacion; mp.inputs['Rotation'].default_value[2] = rad(giro); bg.inputs[1].default_value = .3; return bg.inputs[1]
class lampara:
    """lámpara de escritorio naranja; .encender(0 a 1)"""
    def __init__(s, loc=(-.115, .115, 0), giro=112, apunta=(.012, -.035, .03), fuerza=11):
        s.o = modelo('desk_lamp_arm_01', loc, giro, .35, lambda o: o.name.startswith(('geo', 'hlp')) or o.name == 'rig_lamp')
        if bpy.data.objects.get('rig_lamp'): bpy.data.objects['rig_lamp'].hide_render = True
        bpy.context.view_layer.update(); h = bpy.data.objects['geo_lamp-head'].evaluated_get(bpy.context.evaluated_depsgraph_get()); c = sum((h.matrix_world@V(q) for q in h.bound_box), V())/8
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.011, location=c+V((0, 0, -.01))); b = bpy.context.object; b.visible_shadow = False; m = mat('bombillo', (0, 0, 0)); b.data.materials.append(m)
        s.em = m.node_tree.nodes['Principled BSDF'].inputs; s.em['Emission Color'].default_value = (1, .75, .45, 1); s.f = fuerza
        s.l = luz('lampara', 'SPOT', c+V((.05, -.045, -.035)), apunta, fuerza, (1, .76, .5), .03, spot_size=rad(95), spot_blend=.5); s.encender(0)
    def encender(s, k): s.l.data.energy = s.f*k; s.em['Emission Strength'].default_value = 40*k
class celular:
    """celular de pie en su soporte. .mostrar(a, b, mezcla, brillo): imágenes de tex/ (390x844 pt) y paso de una a otra"""
    def __init__(s, x=.022, y=.05, inclinado=-14, soporte=True):
        s.o = losa('celular', .0745, .1585, .0082, .0115, [mat('marco', (.012, .013, .02), .28, .9), mat('vidrio', (.002, .002, .004), .05, coat=1)], 1); s.o.location = (x, y, .0085); s.o.rotation_euler = (rad(inclinado), 0, 0)
        m = mat('pantalla', (0, 0, 0), .12, coat=.25); p = losa('pantalla', .0697, .1509, .0003, .0088, [m, m], 0); p.parent = s.o; p.location = (0, -.0043, .0038)
        if soporte: q = losa('soporte', .085, .03, .05, .006, [mat('nogal', (.09, .045, .022), .45)]); q.location = (x, y+.028, 0)
        nt = m.node_tree; s.b = nt.nodes['Principled BSDF'].inputs; s.a, s.c = (nt.nodes.new('ShaderNodeTexImage') for _ in 'ab'); s.mx = nt.nodes.new('ShaderNodeMix'); s.mx.data_type = 'RGBA'; s.a.extension = s.c.extension = 'EXTEND'
        i = [q for q in s.mx.inputs if q.type == 'RGBA']; nt.links.new(s.a.outputs[0], i[0]); nt.links.new(s.c.outputs[0], i[1]); nt.links.new([q for q in s.mx.outputs if q.type == 'RGBA'][0], s.b['Emission Color'])
    def mostrar(s, a, b=None, mezcla=0, brillo=1.0):
        s.a.image = bpy.data.images.load(X+a, check_existing=True); s.c.image = bpy.data.images.load(X+(b or a), check_existing=True); s.mx.inputs[0].default_value = mezcla; s.b['Emission Strength'].default_value = brillo

# ---------- cámara
cam = bpy.data.cameras.new('c'); ojo = bpy.data.objects.new('c', cam); col.objects.link(ojo); sc.camera = ojo; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.clip_start = .01; cam.dof.use_dof = True
def camara(t, claves):
    """claves = [(segundo, (posición, a dónde mira, lente mm, f, punto en foco)), ...]"""
    p = [K(t, [(a, u[i]) for a, u in claves]) for i in range(5)]
    ojo.location = p[0]; ojo.rotation_euler = (V(p[1])-V(p[0])).to_track_quat('-Z', 'Y').to_euler(); cam.lens = p[2]; cam.dof.aperture_fstop = p[3]; cam.dof.focus_distance = (V(p[4])-V(p[0])).length
def exposicion(v): sc.view_settings.exposure = v

# ---------- render (args: salida, escala %, muestras, desde, hasta, paso, minutos)
def correr(poner):
    sal, *n = sys.argv[sys.argv.index('--')+1:]; esc, mue, d0, d1, paso, tope = map(int, n)
    pr = bpy.context.preferences.addons['cycles'].preferences; gpu = None
    for tipo in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try: pr.compute_device_type = tipo; pr.get_devices()
        except TypeError: continue
        if any(d.type == tipo for d in pr.devices): gpu = tipo; break
    for d in pr.devices: d.use = d.type == gpu
    if not gpu: print('AVISO sin tarjeta gráfica: el render va por procesador y tarda mucho más', flush=True)
    r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'GPU' if gpu else 'CPU'; c.samples = mue; c.use_adaptive_sampling = True; c.adaptive_threshold = .08; c.max_bounces = 8; c.sample_clamp_indirect = 4
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = bool(gpu); c.denoising_prefilter = 'FAST'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; r.use_persistent_data = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, esc; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
    os.makedirs(sal, exist_ok=True); total = round(DUR*FPS); lista = [i for i in range(d0, min(d1, total), paso) if not os.path.exists(f'{sal}/f{i:04d}.png')]; q = time.time(); k = 0
    print('CUADROS', total, 'pendientes', len(lista), flush=True)
    for i in lista:
        if tope and time.time()-q > tope*60: break
        poner(i/FPS); c.seed = i; tmp = f'{sal}/_tmp.png'; r.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, f'{sal}/f{i:04d}.png'); k += 1
    print('HECHOS', k, 'FALTAN', len(lista)-k, 'SEGUNDOS', round(time.time()-q), flush=True)
