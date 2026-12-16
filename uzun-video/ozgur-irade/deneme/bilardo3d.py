# Deneme (atılabilir): Blender/Cycles ile 3D bilardo. "Cin geleceği bilir": vuruştan önce altın rota belirir, top o rotadan gider.
#   python3 bilardo3d.py <cikis_klasoru> [genislik] [ornek] [ilk_kare] [son_kare]
import bpy, math, sys, os
from mathutils import Vector

OUT = sys.argv[1]; RW = int(sys.argv[2]) if len(sys.argv) > 2 else 1920
SAMP = int(sys.argv[3]) if len(sys.argv) > 3 else 48
F0 = int(sys.argv[4]) if len(sys.argv) > 4 else 1; F1 = int(sys.argv[5]) if len(sys.argv) > 5 else 132
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; FPS = 24; sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, 132
R = 0.3  # top yarıçapı

def mat(ad, renk, rough=0.3, emis=None, guc=0.0, coat=0.0, metal=0.0):
    m = bpy.data.materials.new(ad); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*renk, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.12
    if emis: b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = guc
    return m

def kutu(ad, loc, boyut, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = ad
    o.scale = (boyut[0] / 2, boyut[1] / 2, boyut[2] / 2); o.data.materials.append(m)
    bpy.ops.object.modifier_add(type='BEVEL'); o.modifiers[-1].width = 0.05; o.modifiers[-1].segments = 3
    return o

# --- masa: yeşil çuha, ahşap bantlar, karanlık oda ---
CUHA = mat('cuha', (0.006, 0.07, 0.03), 0.95)
AHSAP = mat('ahsap', (0.09, 0.035, 0.015), 0.35, coat=0.6)
ZEMIN = mat('zemin', (0.012, 0.012, 0.016), 0.8)
LX, LY = 14.0, 7.0
kutu('cuha', (0, 0, -0.1), (LX, LY, 0.2), CUHA)
for x, y, sx, sy in ((0, LY / 2 + 0.35, LX + 1.4, 0.7), (0, -LY / 2 - 0.35, LX + 1.4, 0.7), (LX / 2 + 0.35, 0, 0.7, LY), (-LX / 2 - 0.35, 0, 0.7, LY)):
    kutu('bant', (x, y, 0.15), (sx, sy, 0.6), AHSAP)
kutu('govde', (0, 0, -1.6), (LX + 1.4, LY + 1.4, 2.8), AHSAP)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -3)); bpy.context.object.data.materials.append(ZEMIN)

# --- toplar ---
def top(ad, loc, renk, rough=0.22):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R, location=(loc[0], loc[1], R), segments=64, ring_count=32)
    o = bpy.context.object; o.name = ad; bpy.ops.object.shade_smooth()
    o.data.materials.append(mat(ad, renk, rough, coat=1.0)); o.rotation_mode = 'XYZ'
    return o
BEYAZ = top('beyaz', (-4.2, -1.2), (0.85, 0.82, 0.74))
KIRMIZI = top('kirmizi', (0.6, 0.4), (0.45, 0.02, 0.02))
SARI = top('sari', (3.6, -1.9), (0.75, 0.5, 0.05))
LAC = top('lac', (-1.6, 2.2), (0.02, 0.04, 0.2))

# --- hareket: analitik (çarpışma noktası, yansıma) ---
b0 = Vector((-4.2, -1.2)); k0 = Vector((0.6, 0.4))
yon = (k0 - b0).normalized()
temas = k0 - yon * (2 * R) + Vector((0, -0.12))   # hafif kesme vuruş
n = (k0 - temas).normalized()                       # çarpışma doğrusu
kirmizi_yon = n
beyaz_yon = (yon - n * yon.dot(n)).normalized()      # 90 derece kuralı
k_son = k0 + kirmizi_yon * 3.6
# kırmızı banda çarpıp döner
if k_son.y > LY / 2 - R: k_son.y = LY / 2 - R
b_son = temas + beyaz_yon * 2.2

T_ROTA0, T_ROTA1 = 6, 42       # altın rota çizilir
T_VUR, T_TEMAS, T_SON = 46, 78, 128

def yer(o, f, xy, ang=None):
    o.location = (xy.x, xy.y, R); o.keyframe_insert('location', frame=f)
def yuvarla(o, f0, f1, p0, p1, adim=4):
    d = (p1 - p0); L = d.length; ax = Vector((-d.y, d.x, 0)).normalized() if L > 0 else Vector((1, 0, 0))
    for f in range(f0, f1 + 1, 1):
        u = (f - f0) / (f1 - f0)
        # yavaşlayan hareket: v azalır
        s = 1 - (1 - u) ** 2 if o is not BEYAZ or f0 != T_VUR else u
        p = p0 + d * s; o.location = (p.x, p.y, R); o.keyframe_insert('location', frame=f)
        ang = (L * s) / R
        o.rotation_euler = (ax.x * ang, ax.y * ang, 0); o.keyframe_insert('rotation_euler', frame=f)
for o in (BEYAZ, KIRMIZI):
    yer(o, 1, Vector(o.location[:2]))
yuvarla(BEYAZ, T_VUR, T_TEMAS, b0, temas)
yuvarla(BEYAZ, T_TEMAS, T_SON, temas, b_son)
yer(KIRMIZI, T_TEMAS, k0)
yuvarla(KIRMIZI, T_TEMAS, T_SON, k0, k_son)
for o in (BEYAZ, KIRMIZI):
    for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, 'fcurves') else []:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# --- altın rota: parlayan noktalar, vuruştan önce sırayla belirir ---
ALTIN = mat('altin', (0.9, 0.55, 0.15), 0.4, emis=(1.0, 0.42, 0.06), guc=2.6)
def rota(p0, p1, f0, f1, aralik=0.32):
    L = (p1 - p0).length; nn = max(2, int(L / aralik))
    for i in range(nn + 1):
        p = p0 + (p1 - p0) * (i / nn)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=(p.x, p.y, 0.012), segments=12, ring_count=6)
        o = bpy.context.object; o.data.materials.append(ALTIN)
        f = int(f0 + (f1 - f0) * i / nn)
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f)
        o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=f + 4)
        o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=T_SON - 10)
rota(b0, temas, T_ROTA0, T_ROTA0 + 16)
rota(k0, k_son, T_ROTA0 + 16, T_ROTA1)
rota(temas, b_son, T_ROTA0 + 22, T_ROTA1)
# temas noktasında altın halka
bpy.ops.mesh.primitive_torus_add(major_radius=0.42, minor_radius=0.018, location=(temas.x, temas.y, 0.02))
hal = bpy.context.object; hal.data.materials.append(ALTIN)
hal.scale = (0, 0, 0); hal.keyframe_insert('scale', frame=T_ROTA0 + 14); hal.scale = (1, 1, 1); hal.keyframe_insert('scale', frame=T_ROTA0 + 20)

# --- ışık: tek sıcak lamba (masa üstünde), çok zayıf soğuk dolgu ---
bpy.ops.object.light_add(type='AREA', location=(-1.4, -0.3, 6.0)); L1 = bpy.context.object
L1.data.shape = 'RECTANGLE'; L1.data.size = 3.6; L1.data.size_y = 1.4; L1.data.energy = 950; L1.data.color = (1.0, 0.74, 0.45)
L1.data.spread = math.radians(52)
bpy.ops.object.light_add(type='POINT', location=(-9, -10, 3)); L2 = bpy.context.object
L2.data.energy = 40; L2.data.color = (0.5, 0.65, 1.0)
# lamba gövdesi (kamera görürse)
ABAJUR = mat('abajur', (0.02, 0.05, 0.03), 0.5, emis=(1.0, 0.8, 0.5), guc=0.0)
bpy.ops.mesh.primitive_cone_add(radius1=1.8, radius2=0.5, depth=0.9, location=(-1.4, -0.3, 6.6)); bpy.context.object.data.materials.append(ABAJUR)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.004, 0.005, 0.008, 1)

# --- kamera: alçak, masaya yakın, sığ alan derinliği, yavaş kayma ---
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 40; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 0.9
hedef = bpy.data.objects.new('hedef', None); sc.collection.objects.link(hedef)
cam.data.dof.focus_object = hedef
tc = cam.constraints.new('TRACK_TO'); tc.target = hedef; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
for f, cp, hp in ((1, (-8.6, -5.6, 1.5), (-2.6, -0.6, 0.2)), (T_VUR, (-8.0, -4.6, 1.25), (-1.6, -0.4, 0.2)),
                  (T_TEMAS, (-6.0, -3.6, 0.95), (temas.x + 0.3, temas.y, 0.25)), (T_SON, (-4.2, -4.4, 1.2), (k0.x + 1.6, k0.y + 0.6, 0.25))):
    cam.location = cp; cam.keyframe_insert('location', frame=f)
    hedef.location = hp; hedef.keyframe_insert('location', frame=f)

# --- çizim ---
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMP
sc.cycles.use_denoising = True; sc.cycles.max_bounces = int(os.environ.get('BOUNCE', 12)); sc.render.use_persistent_data = True; sc.cycles.use_adaptive_sampling = True; r.resolution_x = RW; r.resolution_y = RW * 9 // 16
r.film_transparent = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - High Contrast'
r.image_settings.file_format = 'PNG'
for f in range(F0, F1 + 1):
    sc.frame_set(f); r.filepath = os.path.join(OUT, f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
print('bitti', F0, F1)
