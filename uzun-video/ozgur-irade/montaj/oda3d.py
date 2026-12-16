# Özgür irade: 3D sahneler (Blender/Cycles, bilardo denemesinin tarzı: karanlık oda, tek sıcak lamba, sığ alan derinliği).
#   python3 oda3d.py <sahne> <sure> <cikis_klasoru> ['{"ev": sn}'] [genislik=1280] [ornek=8] [ilk_kare] [son_kare]
# Kareler 0001.png... (24 fps). ev: sahnenin olay saniyeleri (plan.py konuşmaya göre verir).
import bpy, math, os, sys, json, random
from mathutils import Vector, Euler

FPS = 24
LAMBA = (1.0, 0.74, 0.45)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus', 'fonts', 'FiraSans-SemiBold.ttf')

def F(t): return 1 + int(round(t * FPS))

def sifirla(sure):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(sure)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.004, 0.005, 0.008, 1)
    return sc

def mat(ad, renk, rough=0.4, metal=0.0, coat=0.0, emis=None, guc=0.0):
    m = bpy.data.materials.new(ad); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*renk, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.12
    if emis: b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = guc
    return m

def isik_mat(ad, renk, guc):
    """Saf ışık saçan malzeme; gücü sonradan anahtarlanabilir (m.node_tree.nodes['Emission'].inputs[1])."""
    m = bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.name = 'Emission'; o = nt.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value = (*renk, 1); e.inputs[1].default_value = guc; nt.links.new(e.outputs[0], o.inputs[0])
    return m

def gucu_anahtarla(m, pairs):
    s = m.node_tree.nodes['Emission'].inputs[1]
    for t, v in pairs: s.default_value = v; s.keyframe_insert('default_value', frame=F(t))

def ahsap(ad='ahsap', renk=(0.09, 0.035, 0.015)):
    m = mat(ad, renk, 0.35, coat=0.5); nt = m.node_tree
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 3.0; wv.inputs['Distortion'].default_value = 6.0
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (*renk, 1); mx.inputs[7].default_value = (renk[0] * 0.55, renk[1] * 0.55, renk[2] * 0.55, 1)
    nt.links.new(wv.outputs['Fac'], mx.inputs[0]); nt.links.new(mx.outputs[2], nt.nodes['Principled BSDF'].inputs['Base Color'])
    return m

def kutu(loc, boyut, m, bevel=0.04, ad=None):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object
    o.scale = (boyut[0] / 2, boyut[1] / 2, boyut[2] / 2); o.data.materials.append(m)
    if ad: o.name = ad
    if bevel:
        bpy.ops.object.transform_apply(scale=True)
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3
    return o

def kure(loc, r, m, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o

def silindir(loc, r, h, m, rot=(0, 0, 0), v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=v)
    o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    md = o.modifiers.new('b', 'BEVEL'); md.width = min(r, h) * 0.15; md.segments = 2; md.limit_method = 'ANGLE'
    return o

def zemin(z=-3, m=None):
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, z))
    bpy.context.object.data.materials.append(m or mat('zemin', (0.012, 0.012, 0.016), 0.8))

def lamba(loc, boyut=(3.0, 1.2), guc=900, renk=LAMBA, yayilma=50):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.object
    L.data.shape = 'RECTANGLE'; L.data.size, L.data.size_y = boyut; L.data.energy = guc; L.data.color = renk
    L.data.spread = math.radians(yayilma); return L

def nokta_isik(loc, guc, renk, r=0.1):
    bpy.ops.object.light_add(type='POINT', location=loc); L = bpy.context.object
    L.data.energy = guc; L.data.color = renk; L.data.shadow_soft_size = r; return L

def kamera(anahtar, lens=40, fstop=1.2):
    """anahtar: [(t, kamera_yeri, odak_noktası), ...]"""
    sc = bpy.context.scene
    bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
    cam.data.lens = lens; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop
    h = bpy.data.objects.new('hedef', None); sc.collection.objects.link(h); cam.data.dof.focus_object = h
    c = cam.constraints.new('TRACK_TO'); c.target = h; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    for t, cp, hp in anahtar:
        cam.location = cp; cam.keyframe_insert('location', frame=F(t)); h.location = hp; h.keyframe_insert('location', frame=F(t))
    return cam, h

def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)

def cizdir(out, w=1280, ornek=8, f0=None, f1=None, sekme=4):
    sc = bpy.context.scene; r = sc.render
    r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = ornek; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = sekme; sc.cycles.use_adaptive_sampling = True; r.use_persistent_data = True
    r.resolution_x = w; r.resolution_y = w * 9 // 16
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - High Contrast'
    r.image_settings.file_format = 'PNG'; os.makedirs(out, exist_ok=True)
    for f in range(f0 or sc.frame_start, (f1 or sc.frame_end) + 1):
        p = os.path.join(out, f'{f:04d}.png')
        if os.path.exists(p): continue
        sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True)

def altin_mat(guc=2.6): return mat('altin', (0.9, 0.55, 0.15), 0.4, emis=(1.0, 0.42, 0.06), guc=guc)

def nokta_rota(noktalar, t0, t1, t_son, r=0.045, z=0.012, m=None):
    """Altın noktalı rota: noktalar sırayla t0..t1 arasında belirir, t_son'da söner."""
    m = m or altin_mat(); L = len(noktalar)
    for i, p in enumerate(noktalar):
        o = kure((p[0], p[1], p[2] if len(p) > 2 else z), r, m, 12)
        t = t0 + (t1 - t0) * i / max(1, L - 1)
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=max(1, F(t)))
        o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=F(t) + 4)
        if t_son is not None:
            o.keyframe_insert('scale', frame=F(t_son)); o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=F(t_son) + 8)

SAHNE = {}
def sahne(f): SAHNE[f.__name__] = f; return f

# ---------------------------------------------------------------- bilardo
@sahne
def bilardo(sure, ev):
    """rota: altın rota belirir · vur: beyaz top yola çıkar · temas: çarpışma. mod='dur' ise tek top yuvarlanıp durur."""
    sc = sifirla(sure); R = 0.3
    t_rota = ev.get('rota', 0.25); t_vur = ev.get('vur', 1.9); t_temas = ev.get('temas', t_vur + 1.3); t_son = sure
    CUHA = mat('cuha', (0.006, 0.07, 0.03), 0.95); AH = ahsap()
    LX, LY = 14.0, 7.0
    kutu((0, 0, -0.1), (LX, LY, 0.2), CUHA, 0.05)
    for x, y, sx, sy in ((0, LY / 2 + 0.35, LX + 1.4, 0.7), (0, -LY / 2 - 0.35, LX + 1.4, 0.7), (LX / 2 + 0.35, 0, 0.7, LY), (-LX / 2 - 0.35, 0, 0.7, LY)):
        kutu((x, y, 0.15), (sx, sy, 0.6), AH)
    kutu((0, 0, -1.6), (LX + 1.4, LY + 1.4, 2.8), AH); zemin()
    def top(loc, renk):
        o = kure((loc[0], loc[1], R), R, mat('top', renk, 0.22, coat=1.0), 64); o.rotation_mode = 'XYZ'; return o
    BEYAZ = top((-4.2, -1.2), (0.85, 0.82, 0.74)); KIR = top((0.6, 0.4), (0.45, 0.02, 0.02))
    top((3.6, -1.9), (0.75, 0.5, 0.05)); top((-1.6, 2.2), (0.02, 0.04, 0.2))
    def yuvarla(o, ta, tb, p0, p1, yavas=True):
        d = p1 - p0; L = d.length; ax = Vector((-d.y, d.x, 0)).normalized()
        for f in range(F(ta), F(tb) + 1):
            u = (f - F(ta)) / max(1, F(tb) - F(ta)); s = 1 - (1 - u) ** 2 if yavas else u
            p = p0 + d * s; o.location = (p.x, p.y, R); o.keyframe_insert('location', frame=f)
            a = L * s / R; o.rotation_euler = (ax.x * a, ax.y * a, 0); o.keyframe_insert('rotation_euler', frame=f)
    b0 = Vector((-4.2, -1.2)); k0 = Vector((0.6, 0.4))
    if ev.get('mod') == 'dur':
        p1 = b0 + (k0 - b0).normalized() * 3.4 + Vector((0, -0.5))
        BEYAZ.keyframe_insert('location', frame=1); yuvarla(BEYAZ, t_vur, min(sure - 0.4, t_vur + 3.2), b0, p1)
        LMP = (-2.6, -1.0, 6.0); cam = [(0, (-7.5, -4.8, 1.2), (-3.4, -1.0, 0.25)), (sure, (-6.6, -4.2, 0.9), (p1.x, p1.y, 0.25))]
    else:
        yon = (k0 - b0).normalized(); temas = k0 - yon * (2 * R) + Vector((0, -0.12)); n = (k0 - temas).normalized()
        by = (yon - n * yon.dot(n)).normalized(); k_son = k0 + n * 3.6; k_son.y = min(k_son.y, LY / 2 - R); b_son = temas + by * 2.2
        BEYAZ.keyframe_insert('location', frame=1); KIR.keyframe_insert('location', frame=1)
        yuvarla(BEYAZ, t_vur, t_temas, b0, temas, False); yuvarla(BEYAZ, t_temas, t_son, temas, b_son)
        KIR.keyframe_insert('location', frame=F(t_temas)); yuvarla(KIR, t_temas, t_son, k0, k_son)
        def cizgi(p0, p1, ar=0.32):
            n_ = max(2, int((p1 - p0).length / ar)); return [p0 + (p1 - p0) * (i / n_) for i in range(n_ + 1)]
        tr = (t_vur - t_rota)
        nokta_rota(cizgi(b0, temas), t_rota, t_rota + tr * .45, sure - 0.4)
        nokta_rota(cizgi(k0, k_son), t_rota + tr * .45, t_rota + tr * .9, sure - 0.4)
        nokta_rota(cizgi(temas, b_son), t_rota + tr * .6, t_rota + tr * .9, sure - 0.4)
        LMP = (-1.4, -0.3, 6.0)
        cam = [(0, (-8.6, -5.6, 1.5), (-2.6, -0.6, 0.2)), (t_vur, (-8.0, -4.6, 1.25), (-1.6, -0.4, 0.2)),
               (t_temas, (-6.0, -3.6, 0.95), (temas.x + 0.3, temas.y, 0.25)), (sure, (-4.2, -4.4, 1.2), (k0.x + 1.6, k0.y + 0.6, 0.25))]
    lamba(LMP, (3.6, 1.4), 950, yayilma=52); nokta_isik((-9, -10, 3), 40, (0.5, 0.65, 1.0))
    kamera(cam, 40, 0.9)

# ---------------------------------------------------------------- gezegen modeli (orrery)
@sahne
def gezegen(sure, ev):
    """Pirinç gezegen modeli, ortada güneş yerine mum gibi parlayan küre. sondur: güneş söner (kapanış)."""
    sc = sifirla(sure)
    PIR = mat('pirinc', (0.8, 0.52, 0.22), 0.28, metal=1.0); AH = ahsap()
    silindir((0, 0, -0.35), 2.6, 0.3, AH); silindir((0, 0, -0.15), 0.25, 0.4, PIR); silindir((0, 0, 0.55), 0.06, 1.0, PIR)
    gm = isik_mat('gunes', (1.0, 0.72, 0.38), 5.0); gun = kure((0, 0, 1.15), 0.32, gm); gun.visible_shadow = False
    gl = nokta_isik((0, 0, 1.15), 220, (1.0, 0.7, 0.4), 0.3)
    t_son = ev.get('sondur')
    if t_son is not None:
        gucu_anahtarla(gm, [(t_son, 5.0), (min(sure, t_son + 2.5), 0.0)])
        gl.data.energy = 220; gl.data.keyframe_insert('energy', frame=F(t_son)); gl.data.energy = 0; gl.data.keyframe_insert('energy', frame=F(min(sure, t_son + 2.5)))
    # halkalar (armiller)
    for i, (rx, eg) in enumerate(((3.3, 14),)):
        bpy.ops.mesh.primitive_torus_add(major_radius=rx, minor_radius=0.025, location=(0, 0, 1.15), rotation=(math.radians(eg), math.radians(8 * i), 0))
        o = bpy.context.object; o.data.materials.append(PIR); bpy.ops.object.shade_smooth()
    renkler = [(0.5, 0.45, 0.4), (0.75, 0.55, 0.3), (0.15, 0.3, 0.6), (0.6, 0.2, 0.1), (0.7, 0.6, 0.45), (0.55, 0.5, 0.35)]
    for i, (rad, r, hiz, c) in enumerate(zip((0.7, 1.05, 1.45, 1.85, 2.35, 2.85), (0.07, 0.1, 0.11, 0.09, 0.2, 0.17), (1.6, 1.15, 0.85, 0.65, 0.35, 0.25), renkler)):
        piv = bpy.data.objects.new(f'piv{i}', None); sc.collection.objects.link(piv); piv.location = (0, 0, 1.15)
        h = 0.0 + 0.07 * (i % 3)
        arm = silindir((rad / 2, 0, 0), 0.018, rad, PIR, rot=(0, math.radians(90), 0), v=12); arm.parent = piv; arm.location = (rad / 2, 0, -0.25 + h)
        dik = silindir((rad, 0, 0), 0.018, 0.25 + h, PIR, v=12); dik.parent = piv; dik.location = (rad, 0, -0.125 + h / 2)
        p = kure((rad, 0, 0), r, mat(f'p{i}', c, 0.45), 32); p.parent = piv; p.location = (rad, 0, h + 0.02)
        if i == 4:
            bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.7, minor_radius=0.012, location=(rad, 0, h + 0.02), rotation=(math.radians(70), 0, 0))
            hal = bpy.context.object; hal.data.materials.append(PIR); hal.parent = piv; hal.location = (rad, 0, h + 0.02)
        a0 = i * 1.3
        piv.rotation_euler = (0, 0, a0); piv.keyframe_insert('rotation_euler', frame=1)
        piv.rotation_euler = (0, 0, a0 + hiz * sure * 0.6); piv.keyframe_insert('rotation_euler', frame=F(sure))
    zemin(-0.5, mat('masa', (0.02, 0.012, 0.008), 0.6))
    lamba((3.0, -3.5, 5.0), (2.0, 1.2), 700, yayilma=45)
    yak = ev.get('yakin', 0)
    if yak:
        kamera([(0, (5.2, -4.4, 2.3), (1.0, 0, 1.1)), (sure, (3.9, -4.6, 1.8), (0.3, 0, 1.1))], 45, 1.4)
    else:
        kamera([(0, (6.8, -6.2, 2.9), (0, 0, 1.0)), (sure, (4.4, -7.6, 2.3), (0, 0, 1.0))], 40, 3.2)

# ---------------------------------------------------------------- cinin gözü: parçacıklar ve gelecekleri
@sahne
def evren(sure, ev):
    """Karanlıkta yüzlerce altın parçacık; iz: her birinin önünde geleceği çizgi olarak belirir. bulanik: yollar titrer (kuantum)."""
    sc = sifirla(sure); random.seed(7)
    t_iz = ev.get('iz', 0.8); bul = ev.get('bulanik', 0)
    pm = isik_mat('parcacik', (1.0, 0.62, 0.25), 7.0)
    im = isik_mat('iz', (1.0, 0.5, 0.12), 0.0); gucu_anahtarla(im, [(t_iz, 0.0), (t_iz + 1.2, 1.6)])
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.05, subdivisions=2); proto = bpy.context.object; proto.data.materials.append(pm)
    bpy.ops.object.shade_smooth(); proto.hide_render = True; proto.hide_viewport = True
    N = 130; T2 = sure + 4.0
    for i in range(N):
        p0 = Vector((random.uniform(-14, 14), random.uniform(-6, 30), random.uniform(-7, 7)))
        v = Vector((1.0, random.uniform(-0.15, 0.15), random.uniform(-0.25, 0.25))).normalized() * random.uniform(0.7, 1.4)
        acc = Vector((0, random.uniform(-.12, .12), random.uniform(-.25, .25)))
        p0.x -= 8
        def P(t): return p0 + v * t + acc * (t * t * 0.5)
        o = proto.copy(); o.hide_render = False; o.hide_viewport = False; sc.collection.objects.link(o)
        o.scale = [random.uniform(0.6, 1.6)] * 3
        for f in range(1, F(sure) + 1, 6):
            t = (f - 1) / FPS; q = P(t)
            if bul: q = q + Vector((random.gauss(0, .06), random.gauss(0, .06), random.gauss(0, .06))) * bul
            o.location = q; o.keyframe_insert('location', frame=f)
        # gelecek izi
        cu = bpy.data.curves.new(f'c{i}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.008; cu.bevel_resolution = 1
        sp = cu.splines.new('POLY'); K = 40; sp.points.add(K - 1)
        for k in range(K):
            t = T2 * k / (K - 1); q = P(t)
            if bul: q = q + Vector((math.sin(k * 1.7 + i) * .25, math.cos(k * 1.3 + i) * .25, math.sin(k * 0.9 + i * 2) * .25)) * bul * (k / K)
            sp.points[k].co = (*q, 1)
        co = bpy.data.objects.new(f'iz{i}', cu); sc.collection.objects.link(co); cu.materials.append(im)
        for f in range(1, F(sure) + 1, 6):
            t = (f - 1) / FPS
            cu.bevel_factor_start = t / T2; cu.bevel_factor_end = min(1.0, (t + 3.5) / T2)
            cu.keyframe_insert('bevel_factor_start', frame=f); cu.keyframe_insert('bevel_factor_end', frame=f)
    kamera([(0, (0, -14, 1.0), (0, 6, 0)), (sure, (1.5, -8.5, 0.4), (0.5, 8, 0))], 32, 1.6)

# ---------------------------------------------------------------- zar
@sahne
def zar(sure, ev):
    """at: iki zar soldan masaya atılır, sekip dönerek durur. Yeşil çuha, tek lamba."""
    sc = sifirla(sure); t_at = ev.get('at', 0.6); t_dur = t_at + ev.get('kalis', 1.9)
    CUHA = mat('cuha', (0.006, 0.07, 0.03), 0.95)
    kutu((0, 0, -0.1), (20, 12, 0.2), CUHA, 0.05); zemin()
    FIL = mat('fildisi', (0.82, 0.78, 0.68), 0.25, coat=0.8); SIY = mat('siyah', (0.01, 0.01, 0.01), 0.4)
    S = 0.5
    PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (-1, 1), (1, -1), (1, 1)],
            5: [(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
    # yüz yönleri: +z:1, -z:6, +x:2, -x:5, +y:3, -y:4
    YUZ = {1: ((0, 0, 1), 'xy'), 6: ((0, 0, -1), 'xy'), 2: ((1, 0, 0), 'yz'), 5: ((-1, 0, 0), 'yz'), 3: ((0, 1, 0), 'xz'), 4: ((0, -1, 0), 'xz')}
    def zar_yap(ad):
        o = kutu((0, 0, 0), (S, S, S), FIL, 0.07, ad=ad)
        for n, ((nx, ny, nz), pl) in YUZ.items():
            for a, b in PIPS[n]:
                d = S * 0.26
                if pl == 'xy': loc = (a * d, b * d, nz * S / 2)
                elif pl == 'yz': loc = (nx * S / 2, a * d, b * d)
                else: loc = (a * d, ny * S / 2, b * d)
                loc = tuple(c * 0.985 if abs(c) > S * 0.4 else c for c in loc)
                p = kure(loc, 0.05, SIY, 16)
                p.scale = (0.3 if pl == 'yz' else 1, 0.3 if pl == 'xz' else 1, 0.3 if pl == 'xy' else 1)
                p.parent = o
        o.rotation_mode = 'XYZ'; return o
    hedefler = [(Vector((0.3, -0.2)), (0, 0, 0.4)), (Vector((1.2, 0.5)), (math.pi / 2, 0, 1.1))]   # üstte 1 ve 4
    for j, (son, rot_son) in enumerate(hedefler):
        o = zar_yap(f'zar{j}')
        bas = Vector((-6.5 - j * 0.6, -2.5 + j * 1.2)); h0 = 2.4 + j * 0.4
        w = Vector((random.uniform(9, 13), random.uniform(7, 11), random.uniform(5, 9)))
        for f in range(1, F(sure) + 1):
            t = (f - 1) / FPS
            if t < t_at: q = bas.to_3d(); q.z = h0; rot = Vector((0, 0, 0))
            else:
                u = min(1.0, (t - t_at) / (t_dur - t_at)); s = 1 - (1 - u) ** 2.2
                xy = bas.lerp(son, s)
                # zıplama: azalan sekmeler
                faz = u * 3.2; z = S / 2 + (h0 - S / 2) * abs(math.cos(faz * math.pi / 2 + 0.0)) * (1 - u) ** 1.6 if u < 1 else S / 2
                z = max(S / 2, z); q = Vector((xy.x, xy.y, z))
                kalan = (1 - u) ** 2
                rot = Vector(rot_son) + w * kalan * 0.9
            if t >= t_dur: rot = Vector(rot_son)
            o.location = q; o.keyframe_insert('location', frame=f)
            o.rotation_euler = (rot.x if t >= t_at else 0.3, rot.y if t >= t_at else 0.2, rot.z if t >= t_at else 0.5); o.keyframe_insert('rotation_euler', frame=f)
    lamba((0.4, 0.0, 6.0), (2.8, 1.4), 650, yayilma=46); nokta_isik((-9, -10, 3), 40, (0.5, 0.65, 1.0))
    kamera([(0, (-2.6, -6.2, 1.6), (-1.4, -0.4, 0.4)), (t_dur, (-1.0, -4.4, 1.1), (0.7, 0.1, 0.3)), (sure, (-0.2, -3.2, 0.95), (0.75, 0.15, 0.25))], 50, 1.4)

# ---------------------------------------------------------------- taş
@sahne
def tas(sure, ev):
    """Alacakaranlık gökyüzünde fırlatılan taş; önce altın rota (yolu belli), sonra taş o yoldan gider."""
    sc = sifirla(sure); t_rota = ev.get('rota', 0.3); t_at = ev.get('at', 1.6); t_in = min(sure - 0.3, t_at + ev.get('ucus', 3.2))
    w = sc.world; nt = w.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Window'], sp.inputs[0]); nt.links.new(sp.outputs['Y'], cr.inputs[0])
    e = cr.color_ramp; e.elements[0].position = 0.25; e.elements[0].color = (0.32, 0.12, 0.04, 1)
    e.elements[1].position = 0.85; e.elements[1].color = (0.006, 0.008, 0.02, 1)
    el = e.elements.new(0.45); el.color = (0.05, 0.035, 0.05, 1)
    nt.links.new(cr.outputs[0], nt.nodes['Background'].inputs['Color']); nt.nodes['Background'].inputs['Strength'].default_value = 1.0
    # tepe silüetleri
    SIL = mat('tepe', (0.004, 0.004, 0.006), 0.9)
    for k, (x, s) in enumerate(((-30, 26), (5, 34), (40, 28))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(x, 60, -s * 0.78)); o = bpy.context.object; o.scale = (s * 1.6, 6, s); o.data.materials.append(SIL)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -2)); bpy.context.object.data.materials.append(SIL)
    # taş: ezilmiş ikosfer + gürültü
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.85, subdivisions=4); T = bpy.context.object
    tx = bpy.data.textures.new('n', 'VORONOI'); tx.noise_scale = 0.35
    md = T.modifiers.new('d', 'DISPLACE'); md.texture = tx; md.strength = 0.3; T.scale = (1.15, 0.85, 0.8)
    bpy.ops.object.shade_smooth(); T.data.materials.append(mat('tas', (0.35, 0.3, 0.25), 0.8))
    P0 = Vector((-9, 4, 0.5)); P1 = Vector((9, 4, 0.2)); TEP = 6.5
    def yol(u): q = P0.lerp(P1, u); q.z += TEP * 4 * u * (1 - u); return q
    noktalar = [yol(i / 38) for i in range(39)]
    nokta_rota(noktalar, t_rota, t_at - 0.2, None, r=0.07)
    for f in range(1, F(sure) + 1):
        t = (f - 1) / FPS; u = min(1.0, max(0.0, (t - t_at) / (t_in - t_at)))
        T.location = yol(u) if t >= t_at else P0 + Vector((-0.4 * (1 - ease((t) / max(t_at, .1))), 0, 0))
        T.keyframe_insert('location', frame=f)
        T.rotation_euler = (u * 9.0, u * 5.0, u * 3.0); T.keyframe_insert('rotation_euler', frame=f)
    lamba((-6, -8, 7), (5, 5), 2600, renk=(1.0, 0.7, 0.45), yayilma=80)
    nokta_isik((10, 20, 2), 1800, (1.0, 0.45, 0.18), 3.0)
    kamera([(0, (-3.5, -15, 1.6), (-3.5, 4, 2.6)), (t_at, (-2.5, -15, 1.8), (-2.0, 4, 3.4)), (sure, (2.5, -16, 2.0), (3.0, 4, 3.0))], 32, 4.0)

# ================================================================ kartların yerine geçen fiziksel sahneler
EKRAN = {}   # ad -> 3D nokta; main bunları ekran oranına çevirip <out>/ekran.json'a yazar (plan.py etiketleri oraya koyar)

def masa(LX=22, LY=14, renk=(0.07, 0.03, 0.014)):
    kutu((0, 0, -0.15), (LX, LY, 0.3), ahsap('masa', renk), 0.05); zemin(-3)

def pirinc(ad='pirinc', renk=(0.78, 0.52, 0.22), rough=0.28): return mat(ad, renk, rough, metal=1.0)

def para(loc, r, h, govde, ust, alt):
    """Para: pirinç gövde, üst yüz parlak pirinç kabartma, alt yüz yeşil-mavi pas. Döndürmek için kök boşluğu döner."""
    k = bpy.data.objects.new('para', None); bpy.context.scene.collection.objects.link(k); k.location = loc
    g = silindir((0, 0, 0), r, h, govde, v=40); g.parent = k
    a = silindir((0, 0, h / 2 + 0.004), r * 0.82, 0.012, ust, v=40); a.parent = k
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 0.5, minor_radius=r * 0.05, location=(0, 0, h / 2 + 0.012)); tor = bpy.context.object
    bpy.ops.object.shade_smooth(); tor.data.materials.append(ust); tor.parent = k
    b = silindir((0, 0, -h / 2 - 0.004), r * 0.82, 0.012, alt, v=40); b.parent = k
    k.rotation_mode = 'XYZ'; return k

@sahne
def paralar(sure, ev):
    """Masada 10x6 para, hepsi aynı yüz. dus: paralar sırayla masaya düşer. cevir: rastgele dörtte biri havada dönüp öbür yüze düşer."""
    sc = sifirla(sure); masa()
    GOV = pirinc(); UST = pirinc('ust', (0.95, 0.68, 0.3), 0.22); ALT = mat('pas', (0.05, 0.2, 0.2), 0.45, metal=0.6)
    r, h = 0.42, 0.09; nx, ny = 10, 6; sp = 1.06; rng = random.Random(4)
    t_dus = ev.get('dus'); t_cev = ev.get('cevir')
    sec = set(rng.sample(range(nx * ny), 16))
    for i in range(nx * ny):
        ix, iy = i % nx, i // nx
        p = Vector(((ix - (nx - 1) / 2) * sp, (iy - (ny - 1) / 2) * sp, h / 2)); k = para(p, r, h, GOV, UST, ALT)
        k.rotation_euler = (0, 0, rng.uniform(0, 6.28))
        if t_dus is not None:
            t0 = t_dus + (iy * nx + ix) * 0.035
            k.location = p + Vector((0, 0, 3.0)); k.keyframe_insert('location', frame=1); k.keyframe_insert('location', frame=max(1, F(t0)))
            k.location = p; k.keyframe_insert('location', frame=F(t0 + 0.28))
            k.location = p + Vector((0, 0, 0.12)); k.keyframe_insert('location', frame=F(t0 + 0.36)); k.location = p; k.keyframe_insert('location', frame=F(t0 + 0.44))
        if t_cev is not None and i in sec:
            t0 = t_cev + rng.uniform(0, 1.6); z0 = k.rotation_euler.z
            k.keyframe_insert('location', frame=F(t0)); k.keyframe_insert('rotation_euler', frame=F(t0))
            k.location = p + Vector((0, 0, 1.3)); k.keyframe_insert('location', frame=F(t0 + 0.35))
            k.rotation_euler = (math.pi * 3, 0.4, z0); k.keyframe_insert('rotation_euler', frame=F(t0 + 0.7))
            k.location = p; k.keyframe_insert('location', frame=F(t0 + 0.7))
    lamba((0.5, -0.5, 7.5), (4.0, 2.0), 1100, yayilma=55); nokta_isik((-10, -12, 3), 60, (0.5, 0.65, 1.0))
    kamera([(0, (-7.5, -7.8, 3.4), (-0.8, 0.2, 0.0)), (sure, (-4.6, -8.4, 2.6), (0.6, 0.2, 0.0))], 38, 1.6)

@sahne
def duvarlar(sure, ev):
    """İki ağır duvar arasında fildişi bir piyon. sikis: duvarlar yaklaşır. Sol duvar sıcak ışıkta, sağ duvar soğuk ışıkta."""
    sc = sifirla(sure); masa(30, 20, (0.05, 0.025, 0.012))
    t_s = ev.get('sikis', sure * 0.4); g0, g1 = 4.2, 1.15
    SOL = ahsap('soldvr', (0.3, 0.12, 0.05)); SAG = mat('sagdvr', (0.26, 0.28, 0.3), 0.65)
    dv = []
    for side, m in ((-1, SOL), (1, SAG)):
        d = kutu((side * (g0 + 0.8), 0.5, 2.2), (1.6, 7.0, 4.4), m, 0.06); dv.append((d, side))
        d.keyframe_insert('location', frame=1); d.keyframe_insert('location', frame=F(t_s))
        d.location.x = side * (g1 + 0.8); d.keyframe_insert('location', frame=F(t_s + 3.2))
    FIL = mat('fildisi', (0.82, 0.74, 0.6), 0.32, coat=0.6)
    silindir((0, 0, 0.09), 0.5, 0.18, FIL); silindir((0, 0, 0.24), 0.38, 0.12, FIL)
    bpy.ops.mesh.primitive_cone_add(radius1=0.34, radius2=0.13, depth=1.0, location=(0, 0, 0.8), vertices=48); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(FIL)
    silindir((0, 0, 1.33), 0.26, 0.07, FIL); kure((0, 0, 1.6), 0.27, FIL)
    lamba((0, -1.0, 7.0), (2.2, 2.2), 700, yayilma=40)
    nokta_isik((1.6, -3.2, 3.2), 700, (1.0, 0.6, 0.28), 0.8); nokta_isik((-1.6, -3.2, 3.2), 700, (0.35, 0.7, 0.85), 0.8)
    EKRAN.update(sol=(-g0 - 0.8, -3.0, 3.2), sag=(g0 + 0.8, -3.0, 3.2), piyon=(0, 0, 2.2))
    kamera([(0, (0, -11.5, 2.6), (0, 0, 1.1)), (sure, (0, -9.0, 2.0), (0, 0, 1.0))], 34, 2.8)

@sahne
def dugmeler(sure, ev):
    """Ahşap panelde iki büyük düğme. tahmin: sol düğmenin içi altın yanar (beyin önceden biliyor). bas: sol düğmeye basılır."""
    sc = sifirla(sure); masa(26, 16)
    t_t = ev.get('tahmin', 2.0); t_b = ev.get('bas', t_t + 3.0)
    BEZ = pirinc('bezel', (0.75, 0.5, 0.2), 0.3)
    for side in (-1, 1):
        x = side * 2.2
        silindir((x, 0, 0.12), 1.05, 0.24, BEZ)
        m = mat('kapak%d' % side, (0.07, 0.018, 0.012), 0.3, coat=1.0, emis=(1.0, 0.36, 0.03), guc=0.0)
        c = silindir((x, 0, 0.42), 0.8, 0.4, m)
        if side < 0:
            s = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
            for t, v in ((0, 0.0), (t_t, 0.0), (t_t + 0.6, 0.9), (t_b, 0.9), (t_b + 0.15, 2.0), (sure, 1.4)):
                s.default_value = v; s.keyframe_insert('default_value', frame=F(t))
            c.keyframe_insert('location', frame=F(t_b)); c.location.z = 0.26; c.keyframe_insert('location', frame=F(t_b + 0.12))
            c.location.z = 0.32; c.keyframe_insert('location', frame=F(t_b + 0.5))
        EKRAN['sol' if side < 0 else 'sag'] = (x, -1.4, 0.3)
    lamba((0, -0.8, 7.0), (4.0, 2.0), 650, yayilma=50); nokta_isik((-9, -10, 3), 50, (0.5, 0.65, 1.0))
    kamera([(0, (0, -8.6, 4.8), (0, 0, 0.3)), (sure, (1.2, -7.4, 4.0), (0, 0.2, 0.3))], 40, 2.2)

@sahne
def libet_cetvel(sure, ev):
    """Masada pirinç zaman cetveli (bir saniye). Üstünde camgöbeği beyin dalgası çizilir; hazir/karar/hareket anlarında iğneler dikilir; fark: aradaki altın çubuk."""
    sc = sifirla(sure); masa(30, 16)
    def X(ms): return -6.0 + (ms + 1000) / 1100 * 12.0
    BR = pirinc('cetvel', (0.7, 0.47, 0.2), 0.35)
    kutu((0, 0, 0.05), (13.0, 0.7, 0.1), BR, 0.02)
    for ms in range(-1000, 101, 100):
        kutu((X(ms), 0.15, 0.12), (0.04, 0.4 if ms % 500 == 0 else 0.22, 0.05), mat('cizik', (0.05, 0.03, 0.015), 0.6), 0)
    # beyin dalgası: masanın üstünde dikey düzlemde (y=0.6) eğri
    cu = bpy.data.curves.new('dalga', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.035; cu.bevel_resolution = 3
    sp_ = cu.splines.new('POLY'); pts = []
    for ms in range(-1000, 101, 10):
        rp = 0 if ms < -550 else ((ms + 550) / 550) ** 2 * 2.2
        pts.append((X(ms), 0.6, 0.9 + rp + 0.08 * math.sin(ms * 0.05) * math.sin(ms * 0.013)))
    sp_.points.add(len(pts) - 1)
    for i, q in enumerate(pts): sp_.points[i].co = (*q, 1)
    o = bpy.data.objects.new('dalga', cu); sc.collection.objects.link(o); o.data.materials.append(isik_mat('camgobegi', (0.1, 0.7, 0.85), 1.3))
    t_c = ev.get('ciz', 0.3)
    cu.bevel_factor_end = 0.0; cu.keyframe_insert('bevel_factor_end', frame=max(1, F(t_c)))
    cu.bevel_factor_end = 1.0; cu.keyframe_insert('bevel_factor_end', frame=F(t_c + ev.get('ciz_sure', 3.0)))
    for key, ms, renk, hh in (('hazir', -550, (0.1, 0.7, 0.85), 2.6), ('karar', -200, (1.0, 0.45, 0.05), 3.3), ('hareket', 0, (1.0, 0.85, 0.6), 3.9)):
        t = ev.get(key)
        if t is None: continue
        im = isik_mat('igne_' + key, renk, 1.3)
        ig = silindir((X(ms), 0.0, hh / 2), 0.03, hh, im); bas = kure((X(ms), 0.0, hh), 0.11, im, 24)
        for ob in (ig, bas):
            ob.scale = (1, 1, 0) if ob is ig else (0, 0, 0); ob.keyframe_insert('scale', frame=max(1, F(t)))
            ob.scale = (1, 1, 1); ob.keyframe_insert('scale', frame=F(t + 0.35))
        ig.location.z = 0; bpy.context.view_layer.update()
        EKRAN[key] = (X(ms), 0.0, hh + 0.35)
    if ev.get('fark') is not None:
        fb = kutu(((X(-550) + X(-200)) / 2, -0.75, 0.06), (X(-200) - X(-550), 0.12, 0.06), isik_mat('fark', (1.0, 0.45, 0.05), 1.6), 0)
        bpy.ops.object.transform_apply(scale=True)
        fb.scale = (0, 1, 1); fb.keyframe_insert('scale', frame=F(ev['fark'])); fb.scale = (1, 1, 1); fb.keyframe_insert('scale', frame=F(ev['fark'] + 0.6))
        EKRAN['fark'] = ((X(-550) + X(-200)) / 2, -1.2, 0.0)
    EKRAN['bas'] = (X(-1000), -0.6, 0.0)
    lamba((0, -1.5, 7.5), (8.0, 2.0), 650, yayilma=60); nokta_isik((-9, -10, 3), 50, (0.5, 0.65, 1.0))
    kamera([(0, (-0.4, -14.0, 4.6), (0, 0.3, 1.5)), (sure, (0.4, -13.4, 4.3), (0.1, 0.3, 1.5))], 32, 5.0)
    # iğneler zemine otursun diye ölçek tabanı: silindirin merkezi hh/2; z ölçeği 0'dan 1'e büyürken ortadan büyür — bu yüzden konumu da anahtarlıyoruz
    for ob in bpy.data.objects:
        if ob.name.startswith('Cylinder') and ob.data.materials and ob.data.materials[0].name.startswith('igne_'):
            hh = ob.dimensions.z if ob.dimensions.z > 0 else 1
            # orijini tabana taşı
            me = ob.data; z0 = min(v.co.z for v in me.vertices)
            for v in me.vertices: v.co.z -= z0
            ob.location.z = 0

@sahne
def yigin(sure, ev):
    """2020 anketi: üç para kulesi (%59, %19, %11). ciz: paralar sırayla kulelere düşer."""
    sc = sifirla(sure); masa(26, 16)
    t0 = ev.get('ciz', 0.5); r, h = 0.62, 0.09
    MS = [(pirinc('k1', (0.85, 0.6, 0.26), 0.25), 59), (mat('k2', (0.12, 0.42, 0.45), 0.35, metal=0.8), 19), (mat('k3', (0.4, 0.3, 0.2), 0.5, metal=0.7), 11)]
    for j, (m, p) in enumerate(MS):
        x = (j - 1) * 2.4; n = max(1, round(p / 2))
        for i in range(n):
            z = h / 2 + i * h * 1.02; tt = t0 + j * 0.5 + i * 0.045
            c = silindir((x, 0, z), r, h, m, v=40); c.rotation_euler = (0, 0, random.uniform(0, 6.3))
            c.location.z = z + 4.0; c.keyframe_insert('location', frame=1); c.keyframe_insert('location', frame=max(1, F(tt)))
            c.location.z = z; c.keyframe_insert('location', frame=F(tt + 0.22))
        EKRAN['k%d' % (j + 1)] = (x, -0.9, n * h + 0.5)
    lamba((0, -1.0, 8.0), (5.0, 2.5), 1100, yayilma=55); nokta_isik((-9, -10, 3), 50, (0.5, 0.65, 1.0))
    kamera([(0, (-1.4, -10.0, 4.0), (0, 0, 1.3)), (sure, (1.4, -9.2, 3.4), (0, 0, 1.4))], 36, 3.2)

def ekran_yaz(out, sure):
    if not EKRAN: return
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; d = {}
    for t in (0.0, sure / 2, sure):
        sc.frame_set(F(t)); d[str(round(t, 2))] = {k: [round(v.x, 4), round(1 - v.y, 4)] for k, v in ((k, world_to_camera_view(sc, sc.camera, Vector(p))) for k, p in EKRAN.items())}
    os.makedirs(out, exist_ok=True); json.dump(d, open(os.path.join(out, 'ekran.json'), 'w'), indent=1)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    ad, sure, out = a[0], float(a[1]), a[2]
    ev = json.loads(a[3]) if len(a) > 3 else {}
    w = int(a[4]) if len(a) > 4 else 1280; orn = int(a[5]) if len(a) > 5 else 8
    f0 = int(a[6]) if len(a) > 6 else None; f1 = int(a[7]) if len(a) > 7 else None
    SAHNE[ad](sure, ev)
    ekran_yaz(out, sure)
    cizdir(out, w, orn, f0, f1)
    print('bitti', ad)
