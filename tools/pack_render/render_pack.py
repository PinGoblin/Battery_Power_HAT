"""PinGoblin UPS Pack renders straight from the KiCad PCB (no Gerbers needed).

python3 render_pack.py board.kicad_pcb out_prefix
  -> <prefix>-top.png      populated top view, labelled (what the customer sees)
     <prefix>-bottom.png   bottom view (board flipped), labelled test points
     <prefix>-3d.png       angled view, empty holders (packs ship without cells)

Style matches gen/hat_render (UPS HAT+ manual images).
"""
import math, sys, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ------------------------------------------------------------------ s-expr
def parse(s):
    toks = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', s)
    st = [[]]
    for t in toks:
        if t == '(':
            st.append([])
        elif t == ')':
            x = st.pop(); st[-1].append(x)
        else:
            st[-1].append(t[1:-1].replace('\\n', '\n').replace('\\"', '"') if t.startswith('"') else t)
    return st[0][0]

def find(n, k): return [c for c in n if isinstance(c, list) and c and c[0] == k]
def one(n, k):
    r = find(n, k); return r[0] if r else None
def fl(n, i=1): return float(n[i])
def has(n, word): return any(c == word or (isinstance(c, list) and c and c[0] == word and (len(c) < 2 or c[1] in ('yes',))) for c in n)

# ------------------------------------------------------------------ colours
MASK = (24, 92, 52); MASK_CU = (40, 122, 70); ENIG = (214, 178, 92); SILK = (240, 240, 236); FR4 = (196, 182, 132)
BLACK = (28, 28, 30); FLOOR = (44, 44, 48); TAN = (196, 160, 104); SILVER = (190, 192, 196); TIN = (205, 205, 208)
YELLOW = (236, 186, 40); HEATPAD = (232, 206, 96); GOLD = (222, 184, 90); MARK = (112, 112, 118); FUSE = (226, 222, 210)
FONT = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
if not os.path.exists(FONT):
    FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SILKFONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf"
SILKFONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"

# ------------------------------------------------------------------ geometry
def rot(px, py, deg):
    t = math.radians(deg)
    return px * math.cos(t) + py * math.sin(t), -px * math.sin(t) + py * math.cos(t)

def arc3(a, m, b, n=24):
    (x1, y1), (x2, y2), (x3, y3) = a, m, b
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(d) < 1e-9: return [a, b]
    ux = ((x1**2 + y1**2) * (y2 - y3) + (x2**2 + y2**2) * (y3 - y1) + (x3**2 + y3**2) * (y1 - y2)) / d
    uy = ((x1**2 + y1**2) * (x3 - x2) + (x2**2 + y2**2) * (x1 - x3) + (x3**2 + y3**2) * (x2 - x1)) / d
    r = math.hypot(x1 - ux, y1 - uy)
    t1, t2, t3 = (math.atan2(p[1] - uy, p[0] - ux) for p in (a, m, b))
    def ccw(s, e): return (e - s) % (2 * math.pi)
    if ccw(t1, t2) < ccw(t1, t3): sw = ccw(t1, t3)
    else: sw = -ccw(t3, t1)
    return [(ux + r * math.cos(t1 + sw * i / n), uy + r * math.sin(t1 + sw * i / n)) for i in range(n + 1)]

def pad_poly(shape, w, h, rr=0.25, n=8):
    if shape == 'circle' or (shape == 'oval' and abs(w - h) < 1e-6):
        r = w / 2; return [(r * math.cos(2 * math.pi * i / 40), r * math.sin(2 * math.pi * i / 40)) for i in range(40)]
    if shape == 'oval':
        r = min(w, h) / 2
    elif shape == 'roundrect':
        r = rr * min(w, h)
    else:
        return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            t = math.radians(a0 + 90 * i / n); pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return pts

# ------------------------------------------------------------------ board model
class Board:
    def __init__(self, path):
        self.T = parse(open(path, encoding='utf-8').read())
        self.fps = []
        for f in find(self.T, 'footprint'):
            at = one(f, 'at'); X, Y = fl(at, 1), fl(at, 2); R = fl(at, 3) if len(at) > 3 else 0.0
            ref = next((p[2] for p in find(f, 'property') if p[1] == 'Reference'), '')
            self.fps.append(dict(node=f, ref=ref, x=X, y=Y, r=R, side='F' if one(f, 'layer')[1] == 'F.Cu' else 'B'))
        self.outline = self._outline()
        xs = [p[0] for p in self.outline]; ys = [p[1] for p in self.outline]
        self.X0, self.X1, self.Y0, self.Y1 = min(xs), max(xs), min(ys), max(ys)

    def xf(self, fp, x, y):
        dx, dy = rot(x, y, fp['r']); return fp['x'] + dx, fp['y'] + dy

    def _outline(self):
        segs = []
        for n in self.T:
            if not (isinstance(n, list) and n and n[0] in ('gr_line', 'gr_arc')): continue
            if one(n, 'layer')[1] != 'Edge.Cuts': continue
            s = (fl(one(n, 'start')), fl(one(n, 'start'), 2)); e = (fl(one(n, 'end')), fl(one(n, 'end'), 2))
            if n[0] == 'gr_arc':
                m = (fl(one(n, 'mid')), fl(one(n, 'mid'), 2)); segs.append(arc3(s, m, e))
            else:
                segs.append([s, e])
        path = segs.pop(0)
        while segs:
            end = path[-1]
            for i, sg in enumerate(segs):
                if math.dist(sg[0], end) < 1e-3: path += sg[1:]; segs.pop(i); break
                if math.dist(sg[-1], end) < 1e-3: path += sg[::-1][1:]; segs.pop(i); break
            else:
                break
        return path

    def pads(self):
        for fp in self.fps:
            for p in find(fp['node'], 'pad'):
                at = one(p, 'at'); px, py = fl(at, 1), fl(at, 2); pa = fl(at, 3) if len(at) > 3 else 0.0
                size = one(p, 'size'); w, h = fl(size, 1), fl(size, 2)
                rr = one(p, 'roundrect_rratio'); rr = fl(rr) if rr else 0.25
                layers = one(p, 'layers')[1:]
                dr = one(p, 'drill'); drill = None
                if dr:
                    v = [c for c in dr[1:] if not isinstance(c, list)]
                    if v and v[0] == 'oval': v = v[1:]
                    drill = float(v[0]) if v else None
                cx, cy = self.xf(fp, px, py)
                poly = [(cx + a, cy + b) for a, b in (rot(x, y, pa) for x, y in pad_poly(p[3], w, h, rr))]
                net = one(p, 'net')
                yield dict(fp=fp, num=p[1], kind=p[2], shape=p[3], x=cx, y=cy, poly=poly, layers=layers, drill=drill,
                           net=net[-1] if net else '')

    def on(self, layers, L):  # L = 'F.Cu' etc
        side, kind = L.split('.')
        return L in layers or f'*.{kind}' in layers or (kind == 'Cu' and 'F&B.Cu' in layers)

# ------------------------------------------------------------------ raster
class Canvas:
    def __init__(self, bd, s, side, pad=0.0):
        self.bd, self.s, self.side, self.pad = bd, s, side, pad
        self.W = int(round((bd.X1 - bd.X0 + 2 * pad) * s)); self.H = int(round((bd.Y1 - bd.Y0 + 2 * pad) * s))
    def p(self, x, y):
        if self.side == 'F': u = (x - self.bd.X0 + self.pad) * self.s
        else: u = (self.bd.X1 - x + self.pad) * self.s
        return u, (y - self.bd.Y0 + self.pad) * self.s
    def L(self): return Image.new('L', (self.W, self.H), 0)

def draw_line(d, cv, a, b, w):
    pa, pb = cv.p(*a), cv.p(*b); r = max(0.5, w * cv.s / 2)
    d.line([pa, pb], fill=255, width=max(1, int(round(w * cv.s))))
    for q in (pa, pb): d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=255)

def draw_poly(d, cv, pts, fill=255):
    d.polygon([cv.p(*q) for q in pts], fill=fill)

def text_into(mask, cv, txt, x, y, ang, size, thick, justify, bold=False):
    """KiCad-ish text: size = cap height (mm). Bottom-side text is stored mirrored, so in the flipped view it reads normally."""
    s = cv.s
    fnt = ImageFont.truetype(SILKFONT_B if (bold or thick / size > 0.17) else SILKFONT, max(4, int(size * s / 0.73)))
    lines = txt.rstrip('\n').split('\n')
    lh = size * 1.62 * s
    tmp = ImageDraw.Draw(Image.new('L', (1, 1)))
    widths = [tmp.textlength(l, font=fnt) for l in lines]
    bw = max(widths); bh = lh * (len(lines) - 1) + size * s
    hj = 'left' if 'left' in justify else 'right' if 'right' in justify else 'center'
    vj = 'top' if 'top' in justify else 'bottom' if 'bottom' in justify else 'center'
    ax = {'left': 0, 'center': bw / 2, 'right': bw}[hj]
    ay = {'top': 0, 'center': bh / 2, 'bottom': bh}[vj]
    R = int(math.hypot(max(ax, bw - ax), max(ay, bh - ay)) + size * s) + 4
    im = Image.new('L', (2 * R, 2 * R), 0); dd = ImageDraw.Draw(im)
    ox, oy = R - ax, R - ay
    for i, l in enumerate(lines):
        lx = {'left': 0, 'center': (bw - widths[i]) / 2, 'right': bw - widths[i]}[hj]
        dd.text((ox + lx, oy + i * lh + size * s), l, font=fnt, fill=255, anchor='ls')
    a = ang if cv.side == 'F' else -ang
    im = im.rotate(a, resample=Image.BICUBIC, center=(R, R))
    px, py = cv.p(x, y)
    mask.paste(255, (int(px - R), int(py - R)), im)

def silk_items(bd, layer):
    """yield primitives on a silkscreen layer: ('line',a,b,w) ('poly',pts) ('circle',c,r,w,fill) ('text',...)"""
    def pt(n, k, fp=None):
        q = one(n, k); x, y = fl(q), fl(q, 2)
        return bd.xf(fp, x, y) if fp else (x, y)
    def stroke(n):
        st = one(n, 'stroke'); w = one(st, 'width') if st else one(n, 'width')
        return fl(w) if w else 0.12
    def filled(n):
        f = one(n, 'fill'); return bool(f) and f[1] in ('yes', 'solid')
    def items(n, fp):
        k = n[0].split('_', 1)[1]
        if k == 'line': yield ('line', pt(n, 'start', fp), pt(n, 'end', fp), stroke(n))
        elif k == 'arc':
            ps = arc3(pt(n, 'start', fp), pt(n, 'mid', fp), pt(n, 'end', fp))
            for a, b in zip(ps, ps[1:]): yield ('line', a, b, stroke(n))
        elif k == 'circle':
            c = pt(n, 'center', fp); e = pt(n, 'end', fp); yield ('circle', c, math.dist(c, e), stroke(n), filled(n))
        elif k == 'rect':
            a = one(n, 'start'); b = one(n, 'end'); x0, y0, x1, y1 = fl(a), fl(a, 2), fl(b), fl(b, 2)
            ps = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            ps = [bd.xf(fp, *q) for q in ps] if fp else ps
            if filled(n): yield ('poly', ps)
            for a_, b_ in zip(ps, ps[1:] + ps[:1]): yield ('line', a_, b_, stroke(n))
        elif k == 'poly':
            ps = [(fl(q), fl(q, 2)) for q in find(one(n, 'pts'), 'xy')]
            ps = [bd.xf(fp, *q) for q in ps] if fp else ps
            if filled(n) or one(n, 'fill') is None: yield ('poly', ps)
            if stroke(n) > 0:
                for a_, b_ in zip(ps, ps[1:] + ps[:1]): yield ('line', a_, b_, stroke(n))
    def text(n, fp, s):
        eff = one(n, 'effects')
        if eff is None or one(eff, 'hide') or one(n, 'hide') or 'hide' in n: return None
        at = one(n, 'at'); x, y = fl(at), fl(at, 2); a = fl(at, 3) if len(at) > 3 else 0.0
        if fp: x, y = bd.xf(fp, x, y)
        fo = one(eff, 'font'); sz = one(fo, 'size'); th = one(fo, 'thickness')
        just = list((one(eff, 'justify') or [])[1:])
        if fp is not None and 90 < (a % 360) <= 270:        # KiCad keeps footprint text upright
            a = (a + 180) % 360
            just = [{'left': 'right', 'right': 'left', 'top': 'bottom', 'bottom': 'top'}.get(j, j) for j in just]
        return ('text', s, x, y, a, fl(sz), fl(th) if th else 0.15, just, bool(one(fo, 'bold')))
    for n in bd.T:
        if isinstance(n, list) and n and n[0].startswith('gr_') and one(n, 'layer') and one(n, 'layer')[1] == layer:
            if n[0] == 'gr_text':
                t = text(n, None, n[1]);  t and (yield t)
            else:
                yield from items(n, None)
    for fp in bd.fps:
        f = fp['node']
        for g in f:
            if not (isinstance(g, list) and g): continue
            ly = one(g, 'layer')
            if not ly or ly[1] != layer: continue
            if g[0] in ('fp_line', 'fp_arc', 'fp_circle', 'fp_rect', 'fp_poly'): yield from items(g, fp)
            elif g[0] == 'fp_text' and g[1] != 'user':
                t = text(g, fp, g[2]); t and (yield t)
            elif g[0] == 'fp_text' and g[2] != '${REFERENCE}':
                t = text(g, fp, g[2]); t and (yield t)
            elif g[0] == 'property' and g[1] == 'Reference':
                t = text(g, fp, fp['ref']); t and (yield t)

def texture(bd, s, side, ss=2):
    S = s * ss; cv = Canvas(bd, S, side)
    L = side + '.'
    board = cv.L(); ImageDraw.Draw(board).polygon([cv.p(*q) for q in bd.outline], fill=255)
    cu = cv.L(); dc = ImageDraw.Draw(cu)
    for z in find(bd.T, 'zone'):
        for fp_ in find(z, 'filled_polygon'):
            if one(fp_, 'layer')[1] == L + 'Cu':
                draw_poly(dc, cv, [(fl(q), fl(q, 2)) for q in find(one(fp_, 'pts'), 'xy')])
    for t in find(bd.T, 'segment'):
        if one(t, 'layer')[1] == L + 'Cu':
            draw_line(dc, cv, (fl(one(t, 'start')), fl(one(t, 'start'), 2)), (fl(one(t, 'end')), fl(one(t, 'end'), 2)), fl(one(t, 'width')))
    for t in find(bd.T, 'arc'):
        if one(t, 'layer')[1] == L + 'Cu':
            ps = arc3(*[(fl(one(t, k)), fl(one(t, k), 2)) for k in ('start', 'mid', 'end')])
            for a, b in zip(ps, ps[1:]): draw_line(dc, cv, a, b, fl(one(t, 'width')))
    vias = []
    for v in find(bd.T, 'via'):
        at = one(v, 'at'); x, y = fl(at), fl(at, 2); r = fl(one(v, 'size')) / 2
        q = cv.p(x, y); dc.ellipse([q[0] - r * S, q[1] - r * S, q[0] + r * S, q[1] + r * S], fill=255)
        vias.append((x, y, fl(one(v, 'drill')) / 2))
    opening = cv.L(); do = ImageDraw.Draw(opening)
    holes = cv.L(); dh = ImageDraw.Draw(holes)
    for p in bd.pads():
        if bd.on(p['layers'], L + 'Cu'): draw_poly(dc, cv, p['poly'])
        if bd.on(p['layers'], L + 'Mask'): draw_poly(do, cv, p['poly'])
        if p['drill']:
            q = cv.p(p['x'], p['y']); r = p['drill'] / 2 * S
            dh.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=255)
    silk = cv.L(); dsk = ImageDraw.Draw(silk)
    for it in silk_items(bd, L + 'SilkS'):
        if it[0] == 'line': draw_line(dsk, cv, it[1], it[2], it[3])
        elif it[0] == 'poly': draw_poly(dsk, cv, it[1])
        elif it[0] == 'circle':
            q = cv.p(*it[1]); r = it[2] * S; w = it[3] * S
            if it[4]: dsk.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=255)
            else: dsk.ellipse([q[0] - r - w / 2, q[1] - r - w / 2, q[0] + r + w / 2, q[1] + r + w / 2], outline=255, width=max(1, int(w)))
        elif it[0] == 'text':
            _, txt, x, y, a, sz, th, just, bold = it
            text_into(silk, cv, txt, x, y, a, sz, th, just, bold)
    B_ = np.array(board) > 127; C = np.array(cu) > 127; O = np.array(opening) > 127; H = np.array(holes) > 127; K = np.array(silk) > 127
    img = np.zeros((cv.H, cv.W, 4), np.uint8)
    img[B_] = MASK + (255,)
    img[B_ & C] = MASK_CU + (255,)
    img[B_ & O & ~C] = FR4 + (255,)
    img[B_ & O & C] = ENIG + (255,)
    img[B_ & K & ~O] = SILK + (255,)
    vh = cv.L(); dv = ImageDraw.Draw(vh)
    for x, y, r in vias:
        q = cv.p(x, y); dv.ellipse([q[0] - r * S, q[1] - r * S, q[0] + r * S, q[1] + r * S], fill=255)
    img[np.array(vh) > 127] = (30, 78, 46, 255)
    img[H] = (0, 0, 0, 0)
    im = Image.fromarray(img, 'RGBA').resize((cv.W // ss, cv.H // ss), Image.LANCZOS)
    return im, Canvas(bd, s, side)

# ------------------------------------------------------------------ parts (z in mm above the visible face)
def fab_bbox(bd, fp):
    pts = []
    for g in fp['node']:
        if isinstance(g, list) and g and g[0] in ('fp_line', 'fp_rect', 'fp_poly', 'fp_circle', 'fp_arc'):
            ly = one(g, 'layer')
            if ly and ly[1].endswith('Fab'):
                for k in ('start', 'end', 'mid', 'center'):
                    q = one(g, k)
                    if q: pts.append(bd.xf(fp, fl(q), fl(q, 2)))
                pp = one(g, 'pts')
                if pp: pts += [bd.xf(fp, fl(q), fl(q, 2)) for q in find(pp, 'xy')]
    if not pts: return None
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)

SPRINGS = {}   # ref -> (x of plate face, direction into the cavity, y centre)
XT30 = {}      # ref -> outer outline (KiCad coords)

def fab_poly(bd, fp):
    segs = []
    for g in fp['node']:
        if isinstance(g, list) and g and g[0] == 'fp_line' and one(g, 'layer')[1].endswith('Fab'):
            segs.append([bd.xf(fp, fl(one(g, 'start')), fl(one(g, 'start'), 2)), bd.xf(fp, fl(one(g, 'end')), fl(one(g, 'end'), 2))])
    if not segs: return None
    path = segs.pop(0)
    while segs:
        for i, sg in enumerate(segs):
            if math.dist(sg[0], path[-1]) < 1e-3: path.append(sg[1]); segs.pop(i); break
            if math.dist(sg[1], path[-1]) < 1e-3: path.append(sg[0]); segs.pop(i); break
        else: break
    if math.dist(path[0], path[-1]) < 1e-3: path.pop()
    return path

def inset(poly, dd):
    """offset a convex polygon inwards by dd"""
    n = len(poly); area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sgn = 1 if area > 0 else -1
    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        L = math.hypot(x2 - x1, y2 - y1); nx, ny = -(y2 - y1) / L * sgn, (x2 - x1) / L * sgn
        lines.append(((x1 + nx * dd, y1 + ny * dd), (x2 - x1, y2 - y1)))
    out = []
    for i in range(n):
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]
        den = d1[0] * d2[1] - d1[1] * d2[0]
        t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
        out.append((p1[0] + d1[0] * t, p1[1] + d1[1] * t))
    return out

SPRING_Z = 10.0
SPRING_L_CELLS = 3.4      # spring length when a cell compresses it
def helix(x_plate, sg, ym, zc=SPRING_Z, L=6.0, r0=4.3, r1=2.5, turns=4.5, n=220):
    """conical compression spring, big end on the plate; returns [(x, y, z, angle)]"""
    pts = []
    for i in range(n + 1):
        u = i / n; t = 2 * math.pi * turns * u
        # closed (flat) first turn against the plate, then pitch opens up
        xx = x_plate + sg * (0.35 + L * (u ** 1.15))
        r = r0 + (r1 - r0) * u
        pts.append((xx, ym + r * math.cos(t), zc + r * math.sin(t), t))
    return pts

WIRE = 0.75
def draw_spring(d, pts, to_screen, scale, depth=None, view_up=None):
    """draw a wire helix: back half dark first, then front half bright, each segment as a round-capped stroke"""
    segs = list(zip(pts, pts[1:]))
    key = (lambda sg: -depth(sg[0])) if depth else (lambda sg: sg[0][2])
    w = max(2, int(WIRE * scale))
    for a, b in sorted(segs, key=key):
        t = a[3]
        lit = 0.5 * (1 + math.sin(t)) if view_up is None else view_up(t)
        base = tuple(int(90 + 120 * lit) for _ in range(3))
        pa, pb = to_screen(a), to_screen(b)
        d.line([pa, pb], fill=(base[0] - 30, base[1] - 30, base[2] - 26), width=w + 2)
        r = (w + 2) / 2; d.ellipse([pb[0] - r, pb[1] - r, pb[0] + r, pb[1] + r], fill=(base[0] - 30, base[1] - 30, base[2] - 26))
    for a, b in sorted(segs, key=key):
        t = a[3]
        lit = 0.5 * (1 + math.sin(t)) if view_up is None else view_up(t)
        if lit < 0.35: continue
        col = tuple(min(255, int(110 + 140 * lit)) for _ in range(3))
        d.line([to_screen(a), to_screen(b)], fill=col, width=max(1, w // 3))

def holder_boxes(ref, b, plus_x):
    x0, y0, x1, y1 = b; ym = (y0 + y1) / 2; e, t = 3.0, 1.6
    out = [(ref, x0 + e, y0 + t, x1 - e, y1 - t, 0, 1.5, FLOOR, 'floor'),
           (ref, x0 + e, y0, x1 - e, y0 + t, 0, 9.0, BLACK, 'wall'), (ref, x0 + e, y1 - t, x1 - e, y1, 0, 9.0, BLACK, 'wall'),
           (ref, x0, y0, x0 + e, y1, 0, 17.0, BLACK, 'wall'), (ref, x1 - e, y0, x1, y1, 0, 17.0, BLACK, 'wall')]
    plus_left = abs(plus_x - x0) < abs(plus_x - x1)
    xp = x0 + e if plus_left else x1 - e            # inner face of the + end wall
    xn = x1 - e if plus_left else x0 + e
    sg = 1 if plus_left else -1
    out.append((ref, min(xp, xp + sg * 0.5), ym - 4.5, max(xp, xp + sg * 0.5), ym + 4.5, 1.5, 14.0, SILVER, 'plate'))
    out.append((ref, min(xn, xn - sg * 0.5), ym - 4.5, max(xn, xn - sg * 0.5), ym + 4.5, 1.5, 14.0, SILVER, 'plate'))
    out.append((ref, min(xn - sg * 0.5, xn - sg * 6.8), ym - 4.3, max(xn - sg * 0.5, xn - sg * 6.8), ym + 4.3, SPRING_Z - 4.3, SPRING_Z + 4.3, SILVER, 'spring'))
    SPRINGS[ref] = (xn - sg * 0.5, -sg, ym)
    cx = xp + sg * 8.0                               # moulded + mark
    out += [(ref, cx - 2.2, ym - 0.45, cx + 2.2, ym + 0.45, 1.5, 1.62, MARK, 'mark'), (ref, cx - 0.45, ym - 2.2, cx + 0.45, ym + 2.2, 1.5, 1.62, MARK, 'mark')]
    cx = xn - sg * 10.5                              # moulded - mark
    out.append((ref, cx - 2.2, ym - 0.45, cx + 2.2, ym + 0.45, 1.5, 1.62, MARK, 'mark'))
    return out

def part_boxes(bd, side, sw_pos='OFF'):
    out = []
    for fp in bd.fps:
        ref = fp['ref']; p = ref.rstrip('0123456789')
        b = fab_bbox(bd, fp)
        if fp['side'] != side:
            if side == 'B':   # THT pins of top parts show as solder joints underneath
                for pd in bd.pads():
                    if pd['fp'] is fp and pd['drill'] and pd['kind'] == 'thru_hole':
                        r = max(math.dist(q, (pd['x'], pd['y'])) for q in pd['poly']) * 0.72
                        out.append((ref, pd['x'] - r, pd['y'] - r, pd['x'] + r, pd['y'] + r, 0, 0.9, TIN, 'joint'))
            continue
        if b is None and 'SW-SMD_4P' in fp['node'][1]:
            cx, cy = fp['x'], fp['y']
            out.append((ref, cx - 2.05, cy - 2.7, cx + 2.05, cy + 2.7, 0, 1.6, (36, 72, 168), 'dip'))
            for pd in bd.pads():
                if pd['fp'] is fp and pd['x'] < cx:
                    out.append((ref, cx - 1.3, pd['y'] - 0.32, cx + 1.3, pd['y'] + 0.32, 1.6, 1.7, (235, 235, 235), 'dipslot'))
                    out.append((ref, cx - 1.3, pd['y'] - 0.32, cx - 0.3, pd['y'] + 0.32, 1.7, 2.0, (250, 250, 250), 'dipknob'))
            continue
        if b is None: continue
        x0, y0, x1, y1 = b; w, h = x1 - x0, y1 - y0; horiz = w >= h; Lg = max(w, h)
        def ends(cap, zt, col=TIN):
            if horiz: out.extend([(ref, x0, y0, x0 + cap, y1, 0, zt, col, 'end'), (ref, x1 - cap, y0, x1, y1, 0, zt, col, 'end')])
            else: out.extend([(ref, x0, y0, x1, y0 + cap, 0, zt, col, 'end'), (ref, x0, y1 - cap, x1, y1, 0, zt, col, 'end')])
        def body(cap, zt, col, tag='body'):
            if horiz: out.append((ref, x0 + cap, y0, x1 - cap, y1, 0, zt, col, tag))
            else: out.append((ref, x0, y0 + cap, x1, y1 - cap, 0, zt, col, tag))
        if p == 'BT':
            plus = next(pd for pd in bd.pads() if pd['fp'] is fp and pd['num'] == '1')
            out += holder_boxes(ref, b, plus['x'])
        elif ref == 'J1' and 'XT30' in fp['node'][1]:
            XT30[ref] = fab_poly(bd, fp)
            out.append((ref, x0, y0, x1, y1, 0, 10.0, YELLOW, 'xt30f'))
        elif p == 'SW':
            out.append((ref, x0, y0, x1, y1, 0, 3.5, SILVER, 'sw'))
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; off = 1.4 if sw_pos == 'ON' else -1.4
            if horiz: out.append((ref, cx + off - 0.8, cy - 0.75, cx + off + 0.8, cy + 0.75, 3.5, 5.0, (40, 40, 42), 'knob'))
            else: out.append((ref, cx - 0.75, cy + off - 0.8, cx + 0.75, cy + off + 0.8, 3.5, 5.0, (40, 40, 42), 'knob'))
        elif p == 'R' or p == 'RT':
            cap = 0.32 * Lg / 2; body(cap, 0.45, BLACK); ends(cap, 0.5)
            if p == 'RT':   # hand-fitted heat pad (t-Global TG-A3500, yellow silicone) standing on the NTC in the slot
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                hb = [fab_bbox(bd, f) for f in bd.fps if f['ref'].startswith('BT') and f['side'] == side]
                above = max([q[3] for q in hb if q and q[3] <= cy] or [cy - 1.5])
                below = min([q[1] for q in hb if q and q[1] >= cy] or [cy + 1.5])
                out.append((ref + '_PAD', cx - 1.8, above + 0.05, cx + 1.8, below - 0.05, 0.5, 10.0, HEATPAD, 'body'))
        elif p == 'C':
            cap = 0.25 * Lg / 2; body(cap, 0.8, TAN); ends(cap, 0.8)
        elif p == 'F':
            cap = 0.18 * Lg; body(cap, 1.6, FUSE); ends(cap, 1.6)
        elif p == 'D' and 'LED' in fp['node'][1]:
            cap = 0.22 * Lg; body(cap, 0.75, (205, 40, 38), 'led'); ends(cap, 0.6)
        elif p == 'D':
            cap = 0.16 * Lg; body(cap, 1.1, BLACK, 'ic'); ends(cap, 0.5)
        elif p == 'J' and 'PinHeader' in fp['node'][1]:
            out.append((ref, x0 + 0.08, y0 + 0.08, x1 - 0.08, y1 - 0.08, 0, 2.5, BLACK, 'hdr'))
            for pd in bd.pads():
                if pd['fp'] is fp:
                    out.append((ref, pd['x'] - 0.32, pd['y'] - 0.32, pd['x'] + 0.32, pd['y'] + 0.32, 2.5, 8.5, GOLD, 'pin'))
        elif p in ('U', 'Q'):
            out.append((ref, x0, y0, x1, y1, 0, 1.5 if 'SOIC' in fp['node'][1] else 0.9, BLACK, 'ic'))
    return out

def pin1_map(bd):
    return {pd['fp']['ref']: (pd['x'], pd['y']) for pd in bd.pads() if pd['num'] == '1'}

# ------------------------------------------------------------------ XT30 female: shroud + gold socket contacts
XT_WALL, XT_TOP, XT_FLOOR, XT_TUBE = 0.8, 9.0, 2.6, 8.2
XT_OUT, XT_IN = 1.0, 0.55     # contact tube radii
def xt30_contacts(bd, ref):
    return [(pd['x'], pd['y']) for pd in bd.pads() if pd['fp']['ref'] == ref and pd['drill']]

# ------------------------------------------------------------------ flat view
def flat_view(bd, s, side, sw_pos='OFF'):
    tex, cv = texture(bd, s, side)
    bx = part_boxes(bd, side, sw_pos); pin1 = pin1_map(bd)
    def rect(x0, y0, x1, y1):
        a, b = cv.p(x0, y0), cv.p(x1, y1)
        return [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]
    sh = Image.new('L', tex.size, 0); ds = ImageDraw.Draw(sh)
    for ref, x0, y0, x1, y1, z0, z1, col, tag in bx:
        if tag in ('mark', 'plate', 'spring', 'floor'): continue
        off = min(z1, 9) * 0.22 * s; r = rect(x0, y0, x1, y1)
        ds.rectangle([r[0] + off, r[1] + off, r[2] + off, r[3] + off], fill=int(min(170, 60 + z1 * 18)))
    sh = sh.filter(ImageFilter.GaussianBlur(s * 0.35))
    alpha = (np.array(sh).astype(np.float32) * (np.array(tex)[:, :, 3] > 0) * 0.55).astype(np.uint8)
    img = Image.composite(Image.new('RGBA', tex.size, (0, 0, 0, 255)), tex, Image.fromarray(alpha))
    d = ImageDraw.Draw(img)
    # inner shadow cast by holder walls onto the floor
    for ref, x0, y0, x1, y1, z0, z1, col, tag in sorted(bx, key=lambda t: (t[6], t[5])):
        r = rect(x0, y0, x1, y1); rr = 0.12 * s
        if tag == 'joint':
            d.ellipse(r, fill=(176, 178, 182)); k = (r[2] - r[0]) * 0.16
            d.ellipse([r[0] + k, r[1] + k, r[2] - k, r[3] - k], fill=(214, 215, 218))
            cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2; k = 0.42 * s
            d.rectangle([cx - k, cy - k, cx + k, cy + k], fill=(150, 152, 156)); continue
        if tag == 'spring':
            xpl, sgn, ym = SPRINGS[ref]
            draw_spring(d, helix(xpl, sgn, ym), lambda q: cv.p(q[0], q[1]), s)
            continue
        if tag == 'xt30f':
            draw_xt30_flat(d, cv, bd, ref, s); continue
        d.rounded_rectangle(r, radius=rr, fill=col)
        if tag == 'floor':
            w = int(1.2 * s); g = Image.new('L', img.size, 0); ImageDraw.Draw(g).rectangle(r, outline=255, width=w)
            g = g.filter(ImageFilter.GaussianBlur(s * 0.5)); m = Image.new('L', img.size, 0); ImageDraw.Draw(m).rectangle(r, fill=255)
            g = Image.fromarray((np.minimum(np.array(g), np.array(m)) * 0.6).astype(np.uint8))
            img.paste((10, 10, 12, 255), (0, 0), g); d = ImageDraw.Draw(img)
        hi = tuple(min(255, int(c * 1.12) + 6) for c in col)
        inset = max(1, 0.12 * s)
        if tag in ('body', 'ic', 'sw', 'end', 'wall', 'xt30f') and r[2] - r[0] > 2 * inset + 2 and r[3] - r[1] > 2 * inset + 2:
            d.rounded_rectangle([r[0] + inset, r[1] + inset, r[2] - inset, r[3] - inset], radius=rr, outline=hi, width=max(1, int(s * 0.05)))
        if tag == 'ic' and ref in pin1 and (ref.startswith('U')):
            px, py = cv.p(*pin1[ref]); cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            qx = cx + ((r[2] - r[0]) / 2 - 0.45 * s) * (1 if px > cx else -1); qy = cy + ((r[3] - r[1]) / 2 - 0.45 * s) * (1 if py > cy else -1)
            k = 0.22 * s; d.ellipse([qx - k, qy - k, qx + k, qy + k], fill=(70, 70, 74))
        if tag == 'sw':
            k = 0.5 * s
            d.rounded_rectangle([r[0] + k, r[1] + k * 2, r[2] - k, r[3] - k * 2], radius=rr, fill=(70, 72, 76))
    return img, cv, bx

def labelled(img, cv, labels):
    s = cv.s
    f = ImageFont.truetype(FONT, int(2.5 * s)); dd = ImageDraw.Draw(img)
    def wmax(sd):
        w = [dd.textlength(t, font=f) for _, t, side, _ in labels if side == sd]; return max(w) if w else 0
    mL, mR = int(wmax('left') + 3.5 * s) if wmax('left') else int(2 * s), int(wmax('right') + 3.5 * s) if wmax('right') else int(2 * s)
    mT = int(8 * s) if any(l[2] == 'top' for l in labels) else int(2 * s)
    mB = int(8 * s) if any(l[2] == 'bottom' for l in labels) else int(2 * s)
    W, H = img.width + mL + mR, img.height + mT + mB
    out = Image.new('RGBA', (W, H), (255, 255, 255, 0)); out.alpha_composite(img, (mL, mT))
    d = ImageDraw.Draw(out)
    ink = (34, 34, 38, 255); line = (230, 90, 40, 255); halo = (255, 255, 255, 255)
    for (tx_mm, ty_mm), text, side, pos in labels:
        px, py = cv.p(tx_mm, ty_mm); px += mL; py += mT
        tw = d.textlength(text, font=f); th = f.size
        if side == 'left':
            ty = cv.p(cv.bd.X0, pos)[1] + mT; tx = mL - tw - 1.2 * s; ax = mL - 0.6 * s; ay = ty
        elif side == 'right':
            ty = cv.p(cv.bd.X0, pos)[1] + mT; tx = mL + img.width + 1.2 * s; ax = tx - 0.6 * s; ay = ty
        elif side == 'top':
            tx = cv.p(pos, cv.bd.Y0)[0] + mL - tw / 2; ty = mT - 3.2 * s; ax = tx + tw / 2; ay = ty + th * 0.6
        else:
            tx = cv.p(pos, cv.bd.Y0)[0] + mL - tw / 2; ty = mT + img.height + 3.2 * s; ax = tx + tw / 2; ay = ty - th * 0.6
        d.line([(ax, ay), (px, py)], fill=halo, width=int(s * 0.45))
        d.line([(ax, ay), (px, py)], fill=line, width=int(s * 0.22))
        r = 0.6 * s; d.ellipse([px - r, py - r, px + r, py + r], fill=line, outline=halo, width=int(s * 0.1))
        d.text((tx, ty), text, font=f, fill=ink, anchor='lm')
    return out

# ------------------------------------------------------------------ angled view
WRAP = (46, 96, 168)
def cell_of(ts):
    fl_ = next(t for t in ts if t[8] == 'floor'); sp = next(t for t in ts if t[8] == 'spring')
    x0, y0, x1, y1 = fl_[1], fl_[2], fl_[3], fl_[4]
    ym = (y0 + y1) / 2; r = 9.25
    spring_left = sp[1] < (x0 + x1) / 2
    xpl, sgn, _ = SPRINGS[ts[0][0]]
    tip = xpl + sgn * (0.35 + SPRING_L_CELLS + WIRE / 2)
    xa, xb = (tip, x1 - 0.5) if spring_left else (x0 + 0.5, tip)
    return xa, xb, ym, 1.5 + r, r, spring_left

def draw_cell(d, S, proj, a, e, xa, xb, ym, zc, r, spring_left, n=48):
    view = (0.0, -math.cos(e), math.sin(e)); Lt = (-0.35, -0.45, 0.82)
    def shade(col, f): return tuple(max(0, min(255, int(c * f))) for c in col)
    def rn(nx, ny, nz):
        return nx * math.cos(a) - ny * math.sin(a), nx * math.sin(a) + ny * math.cos(a), nz
    # end caps (only the one facing the camera shows)
    for xe, nx in ((xa, -1), (xb, 1)):
        rx, ry, rz = rn(nx, 0, 0)
        if ry * view[1] + rz * view[2] <= 0: continue
        ring = [S(xe, ym + r * math.cos(q), zc + r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40)]
        d.polygon(ring, fill=shade(WRAP, 0.55))
        plus_end = (xe == xb) if spring_left else (xe == xa)
        rr = r * (0.55 if plus_end else 0.8)
        d.polygon([S(xe + nx * (0.6 if plus_end else 0.1), ym + rr * math.cos(q), zc + rr * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40)], fill=(178, 180, 186))
    for i in range(n):
        t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; tm = (t0 + t1) / 2
        nx, ny, nz = rn(0, math.cos(tm), math.sin(tm))
        if ny * view[1] + nz * view[2] <= 0: continue
        lam = max(0.0, nx * Lt[0] + ny * Lt[1] + nz * Lt[2])
        hl = max(0.0, nx * 0 + ny * (-0.2) + nz * 0.98) ** 24
        col = shade(WRAP, 0.5 + 0.6 * lam)
        col = tuple(min(255, int(c + 120 * hl)) for c in col)
        q = [S(xa, ym + r * math.cos(t0), zc + r * math.sin(t0)), S(xb, ym + r * math.cos(t0), zc + r * math.sin(t0)),
             S(xb, ym + r * math.cos(t1), zc + r * math.sin(t1)), S(xa, ym + r * math.cos(t1), zc + r * math.sin(t1))]
        d.polygon(q, fill=col)

# ------------------------------------------------------------------ XT30 female (board-mounted XT30UPB-F): base block + two barrels, no shroud
XF_BASE, XF_TOP, XF_R, XF_WEB, XF_BORE = 3.2, 10.0, 2.2, 1.2, 1.25
def xt30f_shapes(bd, ref):
    pads = sorted([pd for pd in bd.pads() if pd['fp']['ref'] == ref and pd['drill']], key=lambda p: p['num'])
    (x1, y1), (x2, y2) = (pads[0]['x'], pads[0]['y']), (pads[1]['x'], pads[1]['y'])
    L = math.dist((x1, y1), (x2, y2)); ux, uy = (x2 - x1) / L, (y2 - y1) / L; vx, vy = -uy, ux
    P = lambda cx, cy, u, v: (cx + u * ux + v * vx, cy + u * uy + v * vy)
    b1 = [P(x1, y1, XF_R * math.cos(t), XF_R * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    b2 = [P(x2, y2, XF_R * math.cos(t), XF_R * math.sin(t)) for t in np.linspace(math.pi / 2, 3 * math.pi / 2, 25)]
    b2 += [P(x2, y2, XF_R, -XF_R), P(x2, y2, XF_R, XF_R)]
    web = [P(x1, y1, 0, -XF_WEB), P(x1, y1, L, -XF_WEB), P(x1, y1, L, XF_WEB), P(x1, y1, 0, XF_WEB)]
    return XT30[ref], b1, b2, web, [(x1, y1), (x2, y2)]

def draw_xt30_flat(d, cv, bd, ref, s):
    base, b1, b2, web, cs = xt30f_shapes(bd, ref)
    d.polygon([cv.p(*q) for q in base], fill=(214, 166, 30))
    for poly in (web, b1, b2): d.polygon([cv.p(*q) for q in poly], fill=YELLOW)
    for poly in (b1, b2): d.polygon([cv.p(*q) for q in poly], outline=(250, 214, 96), width=max(1, int(s * 0.08)))
    for x, y in cs:
        q = cv.p(x, y)
        for rr_, c_ in ((0.85, (246, 214, 130)), (0.6, (70, 52, 14))):
            k = rr_ * s; d.ellipse([q[0] - k, q[1] - k, q[0] + k, q[1] + k], fill=c_)

def draw_xt30_iso(canvas, d, S, proj, a, e, bd, ref, U, k):
    d = ImageDraw.Draw(canvas)
    def shade(col, f): return tuple(max(0, min(255, int(c * f))) for c in col)
    cam = (0.0, -math.cos(e), math.sin(e))
    base, b1, b2, web, cs = xt30f_shapes(bd, ref)
    flip = lambda poly: [(x, U(y)) for x, y in poly]
    def prism(poly, z0, z1, col):
        poly = flip(poly); n = len(poly)
        area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
        for i in range(n):
            p1, p2 = poly[i], poly[(i + 1) % n]; dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            nx, ny = (dy, -dx) if area > 0 else (-dy, dx); Ln = math.hypot(nx, ny) or 1; nx, ny = nx / Ln, ny / Ln
            nxr = nx * math.cos(a) - ny * math.sin(a); nyr = nx * math.sin(a) + ny * math.cos(a)
            if nyr * cam[1] > 0:
                d.polygon([S(p1[0], p1[1], z0), S(p2[0], p2[1], z0), S(p2[0], p2[1], z1), S(p1[0], p1[1], z1)], fill=shade(col, 0.6 + 0.25 * nxr))
        d.polygon([S(x, y, z1) for x, y in poly], fill=col)
    prism(base, 0, XF_BASE, (214, 166, 30))
    parts = [(b1, cs[0]), (b2, cs[1]), (web, ((cs[0][0] + cs[1][0]) / 2, (cs[0][1] + cs[1][1]) / 2))]
    parts.sort(key=lambda t: -proj(t[1][0], U(t[1][1]), 0)[2])
    for poly, c in parts:
        prism(poly, XF_BASE, XF_TOP - (0.4 if poly is web else 0), YELLOW)
        if poly is not web:
            x, y = c[0], U(c[1])
            circ = lambda r: [S(x + r * math.cos(q), y + r * math.sin(q), XF_TOP) for q in np.linspace(0, 2 * math.pi, 40)]
            # gold socket tube flush with the housing face: no gap between them
            d.polygon(circ(0.85), fill=(246, 214, 130)); d.polygon(circ(0.6), fill=(70, 52, 14))

def iso(bd, s=14, az=-28.0, el=38.0, out_w=2000, sw_pos='OFF', cells=False):
    tex, cv = texture(bd, s, 'F')
    bx = part_boxes(bd, 'F', sw_pos)
    X0, X1, Y0, Y1 = bd.X0, bd.X1, bd.Y0, bd.Y1
    U = lambda y: Y0 + Y1 - y           # KiCad y-down -> y-up
    a, e = math.radians(az), math.radians(el)
    def proj(x, y, z):
        xr = x * math.cos(a) - y * math.sin(a); yr = x * math.sin(a) + y * math.cos(a)
        return xr, -(yr * math.sin(e) + z * math.cos(e)), yr * math.cos(e) - z * math.sin(e)
    corners = [proj(x, y, z) for x in (X0, X1) for y in (Y0, Y1) for z in (-1.6, 18)]
    umin = min(c[0] for c in corners); umax = max(c[0] for c in corners)
    vmin = min(c[1] for c in corners); vmax = max(c[1] for c in corners)
    pad = 4; k = out_w / (umax - umin + 2 * pad)
    Wd, Hd = out_w, int((vmax - vmin + 2 * pad) * k)
    def S(x, y, z):
        u, v, _ = proj(x, y, z); return ((u - umin + pad) * k, (v - vmin + pad) * k)
    def aff(z):
        o = np.array(S(X0, Y1, z)); ex = np.array(S(X0 + 1, Y1, z)) - o; ey = np.array(S(X0, Y1 - 1, z)) - o
        M = np.array([[ex[0] / s, ey[0] / s, o[0]], [ex[1] / s, ey[1] / s, o[1]], [0, 0, 1]])
        return tuple(np.linalg.inv(M)[:2].ravel())
    canvas = Image.new('RGBA', (Wd, Hd), (255, 255, 255, 0))
    alpha = tex.split()[3]
    shadow = alpha.transform((Wd, Hd), Image.AFFINE, aff(-9.0), resample=Image.BILINEAR).filter(ImageFilter.GaussianBlur(18))
    canvas = Image.composite(Image.new('RGBA', (Wd, Hd), (0, 0, 0, 255)), canvas, shadow.point(lambda v: int(v * 0.28)))
    for i in range(14):
        z = -1.6 + 1.6 * i / 13
        m = alpha.transform((Wd, Hd), Image.AFFINE, aff(z), resample=Image.BILINEAR)
        sh = int(140 + 40 * i / 13)
        canvas = Image.composite(Image.new('RGBA', (Wd, Hd), (sh, sh - 6, 96, 255)), canvas, m)
    canvas.alpha_composite(tex.transform((Wd, Hd), Image.AFFINE, aff(0), resample=Image.BICUBIC))
    d = ImageDraw.Draw(canvas)
    cam = (0.0, -math.cos(e), math.sin(e))
    def shade(col, f): return tuple(max(0, min(255, int(c * f))) for c in col)
    boxes = [(r, x0, U(y1), x1, U(y0), z0, z1, col, tag) for r, x0, y0, x1, y1, z0, z1, col, tag in bx]
    def depth(t):
        _, x0, y0, x1, y1, z0, z1, *_ = t
        return proj((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)[2]
    # draw holders as groups so their parts never interleave with other parts
    order = sorted(boxes, key=lambda t: (depth(t) if not t[0].startswith('BT') else 0))
    groups = {}
    for t in boxes: groups.setdefault(t[0], []).append(t)
    def gdepth(ts):
        x0 = min(t[1] for t in ts); x1 = max(t[3] for t in ts); y0 = min(t[2] for t in ts); y1 = max(t[4] for t in ts)
        return proj((x0 + x1) / 2, (y0 + y1) / 2, 0)[2]
    seq = []
    for ref in sorted(groups, key=lambda r: gdepth(groups[r]), reverse=True):
        ts = groups[ref]
        if ref.startswith('BT'):
            walls = [t for t in ts if t[8] == 'wall']; c = gdepth(ts)
            seq += sorted([t for t in walls if depth(t) >= c], key=depth, reverse=True)
            seq += [t for t in ts if t[8] == 'floor'] + [t for t in ts if t[8] == 'mark']
            seq += sorted([t for t in ts if t[8] in ('plate', 'spring')], key=depth, reverse=True)
            if cells:
                cell = ('CELL',) + cell_of(ts)
                sprs = [t for t in seq if t[0] == ref and t[8] == 'spring']
                xpl, sgn, _ = SPRINGS[ref]
                nxr, nyr = -sgn * math.cos(a), -sgn * math.sin(a)     # outward normal of the spring end (sgn points into the cavity)
                if nyr * cam[1] > 0:          # that end faces the camera: the spring sits in front of the cell
                    for t_ in sprs: seq.remove(t_)
                    seq.append(cell); seq += sprs
                else:
                    seq.append(cell)
            seq += sorted([t for t in walls if depth(t) < c], key=depth, reverse=True)
        else:
            seq += sorted(ts, key=depth, reverse=True)
    for t in seq:
        if t[0] == 'CELL':
            draw_cell(d, S, proj, a, e, *t[1:]); continue
        ref, x0, y0, x1, y1, z0, z1, col, tag = t
        if tag == 'spring':
            xpl, sgn, ym = SPRINGS[ref]; ym = U(ym)
            pts = helix(xpl, sgn, ym, L=SPRING_L_CELLS if cells else 6.0)
            Lv = (-0.3, -0.5, 0.81)
            def lit(tt):
                ny, nz = math.cos(tt), math.sin(tt)
                nyr = -0 * math.sin(a) + ny * math.cos(a)
                return max(0.0, min(1.0, 0.15 + 0.85 * (ny * -0.55 * math.cos(a) + nz * 0.83)))
            draw_spring(d, pts, lambda q: S(q[0], q[1], q[2]), k, depth=lambda q: proj(q[0], q[1], q[2])[2], view_up=lit)
            continue
        if tag == 'xt30f':
            draw_xt30_iso(canvas, d, S, proj, a, e, bd, ref, U, k); d = ImageDraw.Draw(canvas); continue
        P = {(xi, yi, zi): S(X, Y, Z) for xi, X in enumerate((x0, x1)) for yi, Y in enumerate((y0, y1)) for zi, Z in enumerate((z0, z1))}
        faces = [([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], (0, -1, 0)), ([(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)], (0, 1, 0)),
                 ([(0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1)], (-1, 0, 0)), ([(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], (1, 0, 0))]
        if tag != 'mark':
            for idx, n in faces:
                nxr = n[0] * math.cos(a) - n[1] * math.sin(a); nyr = n[0] * math.sin(a) + n[1] * math.cos(a)
                if nyr * cam[1] <= 0: continue
                d.polygon([P[i] for i in idx], fill=shade(col, 0.62 + 0.22 * nxr))
        d.polygon([P[(0, 0, 1)], P[(1, 0, 1)], P[(1, 1, 1)], P[(0, 1, 1)]], fill=shade(col, 1.0))
        if tag == 'spring':
            for i in range(7):
                X = x0 + (x1 - x0) * i / 6
                d.line([S(X, y0, z1), S(X, y1, z1)], fill=(120, 122, 126), width=max(1, int(k * 0.14)))
        if tag == 'sw':
            kk = 0.5
            if (x1 - x0) < (y1 - y0):
                d.polygon([S(x0 + kk, y0 + 2 * kk, z1), S(x1 - kk, y0 + 2 * kk, z1), S(x1 - kk, y1 - 2 * kk, z1), S(x0 + kk, y1 - 2 * kk, z1)], fill=(70, 72, 76))
    bbox = canvas.getbbox()
    return canvas.crop((max(0, bbox[0] - 30), max(0, bbox[1] - 30), min(Wd, bbox[2] + 30), min(Hd, bbox[3] + 30)))

if __name__ == '__main__':
    pcb = sys.argv[1] if len(sys.argv) > 1 else 'pack.kicad_pcb'
    pre = sys.argv[2] if len(sys.argv) > 2 else 'pack'
    bd = Board(pcb)
    img, cv, bx = flat_view(bd, 20, 'F'); img.save(pre + '-top-raw.png')
    img, cv, bx = flat_view(bd, 20, 'B'); img.save(pre + '-bottom-raw.png')
    iso(bd, 14).save(pre + '-3d.png')
    iso(bd, 14, cells=True, sw_pos='ON').save(pre + '-3d-cells.png')
    print('ok', bd.X0, bd.X1, bd.Y0, bd.Y1)
