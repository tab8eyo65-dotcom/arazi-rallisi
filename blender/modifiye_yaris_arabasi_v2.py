# Modifiye yaris arabasi v2. Blender: Scripting sekmesi > Open > Run Script.
# Blender disinda da calisir (sadece geometri uretir). On taraf -Y, yukari Z, birim metre.
import math
from math import sin, cos, pi, sqrt, exp

MATS = {1: ('Boya', (0.012, 0.16, 0.72), 0.85, 0.18), 2: ('Karbon', (0.018, 0.022, 0.03), 0.4, 0.35),
        3: ('Cam', (0.012, 0.03, 0.05), 0.0, 0.04), 4: ('Lastik', (0.012, 0.013, 0.017), 0.0, 0.85),
        5: ('Alasim', (0.42, 0.48, 0.56), 1.0, 0.22), 6: ('Kaliper', (0.6, 0.014, 0.01), 0.3, 0.3),
        7: ('Far', (0.78, 0.92, 1.0), 0.0, 0.2), 8: ('Stop', (0.8, 0.008, 0.015), 0.0, 0.2)}
AXF, AXR, TRACK, RW, TW = -1.38, 1.38, 0.86, 0.41, 0.32   # on/arka aks, iz genisligi, teker

def curve(pts, t):  # monoton kubik egri
    n = len(pts)
    if t <= pts[0][0]: return pts[0][1]
    if t >= pts[-1][0]: return pts[-1][1]
    d = [(pts[i+1][1]-pts[i][1])/(pts[i+1][0]-pts[i][0]) for i in range(n-1)]
    m = [d[0]] + [0 if d[i-1]*d[i] <= 0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1, n-1)] + [d[-1]]
    i = max(k for k in range(n-1) if pts[k][0] <= t)
    h = pts[i+1][0]-pts[i][0]; s = (t-pts[i][0])/h
    return ((2*s**3-3*s*s+1)*pts[i][1] + (s**3-2*s*s+s)*h*m[i] + (-2*s**3+3*s*s)*pts[i+1][1] + (s**3-s*s)*h*m[i+1])

W = [(-2.32, .66), (-2.22, .84), (-2.0, .93), (-1.38, 1.0), (-.6, .93), (.3, .91), (1.38, 1.02), (2.0, .96), (2.25, .84)]
SH = [(-2.32, .44), (-2.2, .53), (-1.9, .71), (-1.38, .905), (-.8, .83), (0, .80), (.8, .85), (1.38, .93), (1.9, .90), (2.25, .82)]
CR = [(-2.32, .48), (-2.2, .56), (-1.9, .68), (-1.38, .80), (-.85, .86), (0, .84), (.9, .86), (1.5, .91), (2.0, .92), (2.25, .86)]
BOT = [(-2.32, .27), (-2.15, .17), (-1.9, .15), (1.6, .16), (2.0, .27), (2.25, .40)]

def arch(y):
    z = 0
    for a in (AXF, AXR):
        r = RW + .05
        if abs(y-a) < r: z = max(z, RW + sqrt(r*r-(y-a)**2))
    return z

def section(y):  # sag yari kesit, alttan ust ortaya
    w, s, c, b = curve(W, y), curve(SH, y), curve(CR, y), curve(BOT, y)
    ar = arch(y); inner = min(TRACK-TW/2-.05, w*.8)
    up = lambda z: max(z, ar)
    s2 = max(s, ar+.035)
    return [(0, b), (inner*.6, b), (inner, b), (inner, up(b)), (w*.955, up(b+.01)), (w*.995, up(b+.10)),
            (w*.975, up(b+.20)), (w, up(.55) if ar < .55 else ar+.02), (w*.985, max(s2-.09, ar+.035)), (w*.945, s2-.025),
            (w*.87, s2+.005), (w*.72, max(c-.015, s2-.02)), (w*.42, c+.005), (0, c+.015)]

G = {}
def face(mat, pts, part='body'):
    G.setdefault((part, mat), []).append([tuple(p) for p in pts])

def stations(a, b, n, extra=()):
    s = {round(a+(b-a)*i/n, 4) for i in range(n+1)} | {e for e in extra if a < e < b}
    return sorted(s)

def body():
    r = RW+.05
    ex = [a+r*k for a in (AXF, AXR) for k in (-1, -.985, -.94, -.86, .86, .94, .985, 1)]
    ys = stations(-2.32, 2.25, 130, ex)
    S = [section(y) for y in ys]
    for i in range(len(ys)-1):
        for j in range(len(S[0])-1):
            m = 2 if j < 5 else 1
            a, b = S[i], S[i+1]
            q = [(a[j][0], ys[i], a[j][1]), (b[j][0], ys[i+1], b[j][1]), (b[j+1][0], ys[i+1], b[j+1][1]), (a[j+1][0], ys[i], a[j+1][1])]
            face(m, q); face(m, [(-p[0], p[1], p[2]) for p in q[::-1]])
    for i, flip in ((0, False), (len(ys)-1, True)):  # burun ve kuyruk kapagi
        ring = [(x, ys[i], z) for x, z in S[i]] + [(-x, ys[i], z) for x, z in S[i][-2:0:-1]]
        face(1, ring[::-1] if flip else ring)

ROOF = [(-.88, .85), (-.55, 1.04), (-.2, 1.19), (.2, 1.24), (.65, 1.21), (1.05, 1.11), (1.45, .98), (1.62, .91)]
def cabin():
    ys = stations(-.88, 1.62, 90, (-.2, .52, .6, 1.0))
    def sec(y):
        h = curve(ROOF, y); base = curve(CR, y)-.035; w = curve(W, y)*.76
        t = max(0, min(1, (h-base)/.4)); tw = w*(1-.34*t)
        d = max(0, h-base)
        return [(w, base), (w*(1-.07*t), base+d*.3), (tw*1.035, base+d*.74), (tw*.97, base+d*.90), (tw*.84, base+d*.965), (tw*.45, base+d*.995), (0, base+d)]
    S = [sec(y) for y in ys]
    for i in range(len(ys)-1):
        ym = (ys[i]+ys[i+1])/2
        for j in range(6):
            if j < 3: m = 2 if (.52 < ym < .6) else (3 if -.66 < ym < 1.0 else 1)
            elif j == 3: m = 2 if -.7 < ym < 1.05 else 1
            else: m = 3 if (ym < -.2 or ym > .82) else 1
            a, b = S[i], S[i+1]
            q = [(a[j][0], ys[i], a[j][1]), (b[j][0], ys[i+1], b[j][1]), (b[j+1][0], ys[i+1], b[j+1][1]), (a[j+1][0], ys[i], a[j+1][1])]
            face(m, q); face(m, [(-p[0], p[1], p[2]) for p in q[::-1]])

def tube(mat, path, radius, n=8, part='body', caps=True):
    rings = []
    for k, p in enumerate(path):
        a, b = path[max(k-1, 0)], path[min(k+1, len(path)-1)]
        d = [b[i]-a[i] for i in range(3)]; L = sqrt(sum(v*v for v in d)) or 1; d = [v/L for v in d]
        ref = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)
        u = (d[1]*ref[2]-d[2]*ref[1], d[2]*ref[0]-d[0]*ref[2], d[0]*ref[1]-d[1]*ref[0])
        L = sqrt(sum(v*v for v in u)); u = [v/L for v in u]
        v = (d[1]*u[2]-d[2]*u[1], d[2]*u[0]-d[0]*u[2], d[0]*u[1]-d[1]*u[0])
        r = radius[k] if isinstance(radius, list) else radius
        rings.append([tuple(p[i]+r*(u[i]*cos(2*pi*j/n)+v[i]*sin(2*pi*j/n)) for i in range(3)) for j in range(n)])
    for a, b in zip(rings, rings[1:]):
        for j in range(n):
            face(mat, [a[j], a[(j+1) % n], b[(j+1) % n], b[j]], part)
    if caps:
        face(mat, rings[0][::-1], part); face(mat, rings[-1], part)

def box(mat, c, size, part='body', bev=.015):
    # pahli kutu: kosesi kesik 24 noktali digbukey govde
    hx, hy, hz = [s/2 for s in size]; b = min(bev, hx*.7, hy*.7, hz*.7)
    H = (hx, hy, hz)
    def P(ax, sg):  # ax eksenine bakan yuzdeki nokta
        def f(o1, o2):
            p = [0, 0, 0]; a1, a2 = (ax+1) % 3, (ax+2) % 3
            p[ax] = sg[ax]*H[ax]; p[a1] = o1*(H[a1]-b); p[a2] = o2*(H[a2]-b)
            return tuple(c[i]+p[i] for i in range(3))
        return f
    for ax in range(3):
        for s in (-1, 1):
            f = P(ax, [s, s, s]); q = [f(-1, -1), f(1, -1), f(1, 1), f(-1, 1)]
            face(mat, q if s > 0 else q[::-1], part)
    def V(ax, sx, sy, sz):
        sg = (sx, sy, sz); p = [sg[i]*(H[i] if i == ax else H[i]-b) for i in range(3)]
        return tuple(c[i]+p[i] for i in range(3))
    def out(q):
        a, b_, d = q[0], q[1], q[2]
        u = [b_[i]-a[i] for i in range(3)]; v = [d[i]-a[i] for i in range(3)]
        nr = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        mid = [sum(p[i] for p in q)/len(q)-c[i] for i in range(3)]
        face(mat, q if sum(nr[i]*mid[i] for i in range(3)) > 0 else q[::-1], part)
    for s in (-1, 1):
        for t in (-1, 1):
            out([V(0, s, t, -1), V(0, s, t, 1), V(1, s, t, 1), V(1, s, t, -1)])
            out([V(1, -1, s, t), V(1, 1, s, t), V(2, 1, s, t), V(2, -1, s, t)])
            out([V(2, s, -1, t), V(2, s, 1, t), V(0, s, 1, t), V(0, s, -1, t)])
            for u in (-1, 1):
                out([V(0, s, t, u), V(1, s, t, u), V(2, s, t, u)])

def side_x(y, z):  # govdenin yan yuzeyindeki x
    pts = section(y)[4:11]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if z0 <= z <= z1 and z1 > z0: return x0+(x1-x0)*(z-z0)/(z1-z0)
    return pts[-1][0]

def details():
    for s in (-1, 1):
        # farlar: burunda koyu yuva ve LED cizgisi
        path = [(s*(.30+.38*t), -2.335+.05*t*t, .385+.04*t) for t in (0, .25, .5, .75, 1)]
        tube(2, path, .05); tube(7, [(x, y-.042, z+.008) for x, y, z in path], .019)
        tube(7, [(s*.50, -2.345, .33), (s*.62, -2.33, .34)], .012)
        # kapi cizgisi ve kolu
        for yy in (-.55, .55):
            tube(2, [(s*(side_x(yy, z)+.001), yy, z) for z in (.24, .34, .44, .54, .62, .70)], .006, 5)
        box(2, (s*(side_x(.33, .68)+.006), .33, .68), (.022, .17, .03))
        # yan hava girisi
        for k in range(3):
            tube(2, [(s*(side_x(y, z)+.004), y, z) for y, z in ((.70+k*.07, .40), (.74+k*.07, .52), (.80+k*.07, .66))], .018, 6)
        # marspiyel
        box(2, (s*.90, 0, .165), (.14, 1.80, .06), bev=.025)
        # ayna
        tube(2, [(s*.72, -.55, .86), (s*.99, -.55, .93)], .022)
        tube(1, [(s*(.94+.05*i), -.545, .95) for i in range(5)], [.035, .072, .078, .065, .025], 12)
        box(3, (s*1.04, -.485, .95), (.15, .012, .085))
        # kanat ayaklari ve uc plakalari
        box(2, (s*.52, 1.98, 1.02), (.035, .16, .28))
        box(2, (s*.95, 2.07, 1.17), (.028, .38, .17))
        # egzoz
        for x in (.30, .47):
            tube(5, [(s*x, 2.14, .34), (s*x, 2.29, .34)], .068, 16, caps=False)
            tube(2, [(s*x, 2.14, .34), (s*x, 2.265, .34)], .052, 16)
        # kaliper (donmez)
        for a in (AXF, AXR):
            tube(6, [(s*(TRACK+.005), a+.215*cos(t), RW+.215*sin(t)) for t in [-.75+i*.25 for i in range(7)]], .038, 10)
        # davlumbaz ici
        for a in (AXF, AXR):
            tube(2, [(s*.58, a, RW), (s*.62, a, RW)], RW+.02, 32)
        # kaput izgaralari
        for k in range(4):
            y = -1.45+k*.09
            tube(2, [(s*.22, y, curve(CR, y)+.012), (s*.48, y+.04, curve(CR, y+.04)+.004)], .011, 6)
    # on izgara, splitter, plaka
    box(2, (0, -2.315, .30), (.82, .05, .10), bev=.02)
    for k in range(3): box(5, (0, -2.345, .275+k*.028), (.72, .008, .006), bev=.002)
    box(2, (0, -2.22, .135), (1.66, .34, .035))
    # arka stop bandi, difuzor, plaka
    box(2, (0, 2.255, .72), (1.56, .03, .12), bev=.012)
    tube(8, [(-.74, 2.276, .735), (.74, 2.276, .735)], .020, 10)
    for x in (-.62, .62): box(8, (x, 2.272, .70), (.20, .018, .028), bev=.006)
    box(5, (0, 2.255, .56), (.42, .012, .12), bev=.004)
    box(2, (0, 2.14, .32), (1.40, .24, .16), bev=.04)
    for x in (-.14, 0, .14): box(2, (x, 2.19, .22), (.022, .30, .14), bev=.006)
    # kanat: aerodinamik kesit
    prof = [(-.19, 0), (-.16, .026), (-.08, .038), (.06, .03), (.19, .012), (.19, .0), (.04, -.006), (-.12, -.014)]
    A = [(-.95, 2.07+y, 1.165+z) for y, z in prof]; B = [(.95, 2.07+y, 1.165+z) for y, z in prof]
    for i in range(len(prof)):
        j = (i+1) % len(prof); face(1, [A[i], B[i], B[j], A[j]])
    face(1, A); face(1, B[::-1])
    # anten ve sileceklar
    tube(2, [(0, .72, 1.20), (0, .92, 1.30)], [.022, .006])
    for x in (-.30, .22):
        tube(2, [(x, -.80, .895), (x+.34, -.66, .985)], .008, 5)

def lathe(mat, prof, cx, cy, cz, sx, n=72, part='w'):
    # prof: (eksen boyunca x, yaricap); sx: +1 sag, -1 sol
    ring = lambda x, r: [(cx+sx*x, cy+r*cos(2*pi*k/n), cz+r*sin(2*pi*k/n)) for k in range(n)]
    R = [ring(x, r) for x, r in prof]
    for a, b in zip(R, R[1:]):
        for k in range(n):
            q = [a[k], a[(k+1) % n], b[(k+1) % n], b[k]]
            face(mat, q if sx > 0 else q[::-1], part)

def wheel(part, s, y):
    cx, cz, h = s*TRACK, RW, TW/2
    tread = [(-h*.62, RW)]
    for gx in (-.3, 0, .3):
        tread += [(h*gx-.012, RW), (h*gx-.008, RW-.016), (h*gx+.008, RW-.016), (h*gx+.012, RW)]
    tread += [(h*.62, RW)]
    lathe(4, [(-h*.7, .29), (-h*.96, .31), (-h, .35), (-h*.9, .392)] + tread + [(h*.9, .392), (h, .35), (h*.96, .31), (h*.7, .29)], cx, y, cz, s, part=part)
    lathe(5, [(-h*.7, .292), (h*.62, .288), (h*.78, .298), (h*.80, .272), (h*.60, .262), (-h*.6, .255)], cx, y, cz, s, part=part)
    lathe(2, [(-h*.2, .262), (-h*.2, .02)], cx, y, cz, s, part=part)
    lathe(5, [(0, .09), (.022, .235), (.040, .235), (.040, .09), (0, .09)], cx, y, cz, s, part=part)  # fren diski
    def P(x, r, a): return (cx+s*x, y+r*cos(a), cz+r*sin(a))
    for k in range(5):  # 5 cift kol
        a = 2*pi*k/5
        for d in (-1, 1):
            tube(5, [P(h*.86, .05, a+d*.22), P(h*.70, .14, a+d*.16), P(h*.66, .21, a+d*.14), P(h*.74, .272, a+d*.13)], [.027, .022, .020, .022], 8, part)
        tube(5, [P(h*.80, .045, a+pi/5), P(h*.98, .045, a+pi/5)], .013, 8, part)  # bijon
    lathe(5, [(h*.55, .09), (h*.82, .082), (h*.9, .060), (h*.92, .001)], cx, y, cz, s, 24, part)
    lathe(6, [(h*.925, .028), (h*.945, .001)], cx, y, cz, s, 24, part)

def build():
    G.clear(); body(); cabin(); details()
    centers = []
    for i, (s, y) in enumerate(((-1, AXF), (1, AXF), (-1, AXR), (1, AXR))):
        wheel('w%d' % i, s, y); centers.append((s*TRACK, y, RW))
    return G, centers

def to_blender():
    import bpy
    geo, _ = build()
    old = bpy.data.collections.get('YarisArabasi')
    if old:
        for o in list(old.objects): bpy.data.objects.remove(o)
        bpy.data.collections.remove(old)
    col = bpy.data.collections.new('YarisArabasi'); bpy.context.scene.collection.children.link(col)
    mats = {}
    for i, (name, rgb, metal, rough) in MATS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True
        p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = (*rgb, 1); p.inputs['Metallic'].default_value = metal
        p.inputs['Roughness'].default_value = rough
        if i in (7, 8):
            for key in ('Emission Color', 'Emission'):
                if key in p.inputs: p.inputs[key].default_value = (*rgb, 1); break
            if 'Emission Strength' in p.inputs: p.inputs['Emission Strength'].default_value = 3
        mats[i] = m
    for (part, mat), faces in geo.items():
        idx, verts, polys = {}, [], []
        for f in faces:
            poly = []
            for p in f:
                k = tuple(round(v, 5) for v in p)
                if k not in idx: idx[k] = len(verts); verts.append(k)
                if idx[k] not in poly: poly.append(idx[k])
            if len(poly) > 2: polys.append(poly)
        me = bpy.data.meshes.new(part+'_'+MATS[mat][0]); me.from_pydata(verts, [], polys); me.validate()
        for p in me.polygons: p.use_smooth = True
        if hasattr(me, 'set_sharp_from_angle'): me.set_sharp_from_angle(angle=math.radians(38))
        me.materials.append(mats[mat])
        col.objects.link(bpy.data.objects.new(me.name, me))

if __name__ == '__main__':
    try:
        import bpy
    except ImportError:
        pass
    else:
        to_blender()
