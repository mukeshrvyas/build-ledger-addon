#!/usr/bin/env python3
"""Builds the yEd (.graphml) diagrams for Build Ledger, plus PNG previews.

Each diagram is described below as lanes, nodes and edges on a simple grid. Run:
    python3 docs/diagrams/make_diagrams.py
Open the .graphml files in yEd (free, https://www.yworks.com/products/yed). The layout is
already set; in yEd you can still move things or use Layout > Hierarchical / Orthogonal.
Previews need Pillow (pip install pillow); the .graphml files do not.
"""
import os
from xml.sax.saxutils import escape

OUT = os.path.dirname(os.path.abspath(__file__))
CW, RH = 230, 100          # grid cell size in pixels
X0, Y0 = 175, 150          # where column 0 / row 0 sit
STYLE = {                  # shape, fill, border, text colour
    'start':    ('ellipse',        '#1F5C5A', '#1F5C5A', '#FFFFFF'),
    'step':     ('roundrectangle', '#E8F1F0', '#1F5C5A', '#1B2527'),
    'decision': ('diamond',        '#FFF4D6', '#B7791F', '#1B2527'),
    'store':    ('rectangle3d',    '#EDE7F6', '#5B4B8A', '#1B2527'),
    'key':      ('hexagon',        '#FDECEA', '#A3352B', '#1B2527'),
    'server':   ('rectangle',      '#E3EEFA', '#2B5C9E', '#1B2527'),
    'ok':       ('roundrectangle', '#DFF3E4', '#2E7D4F', '#1B2527'),
    'bad':      ('roundrectangle', '#FDECEA', '#A3352B', '#1B2527'),
    'note':     ('rectangle',      '#FFFFFF', '#8A9599', '#3D4A4D'),
    'tab':      ('roundrectangle', '#1F5C5A', '#1F5C5A', '#FFFFFF'),
}
LANE_FILL = ['#F6F8F7', '#F3F6FA', '#FAF7F2', '#F7F4FA', '#F2F7F4', '#FAF5F5']


class D:
    def __init__(self, name, title):
        self.name, self.title, self.lanes, self.nodes, self.edges = name, title, [], {}, []

    def lane(self, label, c0, r0, c1, r1):
        self.lanes.append((label, c0, r0, c1, r1))

    def n(self, id, label, c, r, kind='step', w=190, h=60):
        if kind == 'decision': w, h = max(w, 170), max(h, 86)
        self.nodes[id] = dict(label=label, c=c, r=r, kind=kind, w=w, h=h)

    def e(self, a, b, label='', dashed=False, via=(), sp=None):
        self.edges.append((a, b, label, dashed, via, sp))  # sp: start point offset (px) from the source centre

    # ---- geometry ----
    def xy(self, id):
        n = self.nodes[id]; return n['c'] * CW + X0, n['r'] * RH + Y0

    def lane_box(self, c0, r0, c1, r1):
        return c0 * CW - CW / 2 + X0 + 6, r0 * RH - RH / 2 + Y0 - 30, (c1 - c0 + 1) * CW - 12, (r1 - r0 + 1) * RH + 24

    # ---- yEd GraphML ----
    def graphml(self):
        o = ['<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
             '<graphml xmlns="http://graphml.graphdrawing.org/xmlns" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
             'xmlns:y="http://www.yworks.com/xml/graphml" xmlns:yed="http://www.yworks.com/xml/yed/3" '
             'xsi:schemaLocation="http://graphml.graphdrawing.org/xmlns http://www.yworks.com/xml/schema/graphml/1.1/ygraphml.xsd">',
             '  <key for="graphml" id="d0" yfiles.type="resources"/>',
             '  <key attr.name="description" attr.type="string" for="graph" id="d1"/>',
             '  <key for="node" id="d6" yfiles.type="nodegraphics"/>',
             '  <key attr.name="description" attr.type="string" for="node" id="d5"/>',
             '  <key for="edge" id="d10" yfiles.type="edgegraphics"/>',
             '  <graph edgedefault="directed" id="G">',
             f'    <data key="d1">{escape(self.title)}</data>']
        lab = lambda t, size=12, style='plain', color='#1B2527', pos='c', align='center': (
            f'<y:NodeLabel alignment="{align}" autoSizePolicy="content" fontFamily="Dialog" fontSize="{size}" fontStyle="{style}" '
            f'hasBackgroundColor="false" hasLineColor="false" modelName="internal" modelPosition="{pos}" textColor="{color}" visible="true">{escape(t)}</y:NodeLabel>')
        # title
        o.append(f'    <node id="title"><data key="d6"><y:ShapeNode><y:Geometry height="40" width="1100" x="40" y="20"/>'
                 f'<y:Fill hasColor="false" transparent="false"/><y:BorderStyle hasColor="false" type="line" width="1.0"/>'
                 f'{lab(self.title, 20, "bold", "#1F5C5A", "tl", "left")}<y:Shape type="rectangle"/></y:ShapeNode></data></node>')
        for k, (label, c0, r0, c1, r1) in enumerate(self.lanes):
            x, y, w, h = self.lane_box(c0, r0, c1, r1)
            o.append(f'    <node id="lane{k}"><data key="d6"><y:ShapeNode><y:Geometry height="{h}" width="{w}" x="{x}" y="{y}"/>'
                     f'<y:Fill color="{LANE_FILL[k % len(LANE_FILL)]}" transparent="false"/><y:BorderStyle color="#C9D1CD" type="line" width="1.0"/>'
                     f'{lab(label, 14, "bold", "#3D4A4D", "tl", "left")}<y:Shape type="rectangle"/></y:ShapeNode></data></node>')
        for id, n in self.nodes.items():
            shape, fill, border, tc = STYLE[n['kind']]
            x, y = self.xy(id)
            dash = 'dashed' if n['kind'] == 'note' else 'line'
            o.append(f'    <node id="{id}"><data key="d6"><y:ShapeNode><y:Geometry height="{n["h"]}" width="{n["w"]}" x="{x - n["w"] / 2}" y="{y - n["h"] / 2}"/>'
                     f'<y:Fill color="{fill}" transparent="false"/><y:BorderStyle color="{border}" type="{dash}" width="1.5"/>'
                     f'{lab(n["label"], 12, "bold" if n["kind"] in ("start", "tab") else "plain", tc)}<y:Shape type="{shape}"/></y:ShapeNode></data></node>')
        for k, (a, b, label, dashed, via, sp) in enumerate(self.edges):
            sx, sy = sp or (0.0, 0.0)
            pts = ''.join(f'<y:Point x="{c * CW + X0}" y="{r * RH + Y0}"/>' for c, r in via)
            el = (f'<y:EdgeLabel alignment="center" backgroundColor="#FFFFFF" distance="2.0" fontFamily="Dialog" fontSize="11" fontStyle="plain" '
                  f'hasLineColor="false" modelName="centered" modelPosition="center" preferredPlacement="anywhere" ratio="0.5" textColor="#3D4A4D" visible="true">{escape(label)}</y:EdgeLabel>') if label else ''
            o.append(f'    <edge id="e{k}" source="{a}" target="{b}"><data key="d10"><y:PolyLineEdge><y:Path sx="{sx}" sy="{sy}" tx="0.0" ty="0.0">{pts}</y:Path>'
                     f'<y:LineStyle color="#55626A" type="{"dashed" if dashed else "line"}" width="1.5"/><y:Arrows source="none" target="standard"/>{el}'
                     f'<y:BendStyle smoothed="false"/></y:PolyLineEdge></data></edge>')
        o += ['  </graph>', '  <data key="d0"><y:Resources/></data>', '</graphml>']
        return '\n'.join(o)

    # ---- PNG preview (same layout) ----
    def png(self, path):
        from PIL import Image, ImageDraw, ImageFont
        F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
        fb = ImageFont.truetype(F.replace('Sans.', 'Sans-Bold.'), 13); fn = ImageFont.truetype(F, 12); fs = ImageFont.truetype(F, 11)
        ft = ImageFont.truetype(F.replace('Sans.', 'Sans-Bold.'), 22); fl = ImageFont.truetype(F.replace('Sans.', 'Sans-Bold.'), 14)
        xs = [self.xy(i)[0] + n['w'] / 2 for i, n in self.nodes.items()] + [sum(self.lane_box(*l[1:])[::2]) for l in self.lanes]
        ys = [self.xy(i)[1] + n['h'] / 2 for i, n in self.nodes.items()] + [self.lane_box(*l[1:])[1] + self.lane_box(*l[1:])[3] for l in self.lanes]
        W, H = int(max(xs) + 50), int(max(ys) + 40)
        im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
        d.text((40, 30), self.title, font=ft, fill='#1F5C5A')
        for k, (label, *box) in enumerate(self.lanes):
            x, y, w, h = self.lane_box(*box)
            d.rectangle([x, y, x + w, y + h], fill=LANE_FILL[k % len(LANE_FILL)], outline='#C9D1CD'); d.text((x + 8, y + 5), label, font=fl, fill='#3D4A4D')
        def clip(a, b):  # point on a's border towards b
            (ax, ay), (bx, by), n = self.xy(a) if isinstance(a, str) else a, self.xy(b) if isinstance(b, str) else b, self.nodes[a] if isinstance(a, str) else None
            if not n: return ax, ay
            dx, dy = bx - ax, by - ay
            if dx == dy == 0: return ax, ay
            hw, hh = n['w'] / 2, n['h'] / 2
            if n['kind'] == 'decision': t = 1 / (abs(dx) / hw + abs(dy) / hh)
            elif n['kind'] == 'start': t = 1 / ((dx / hw) ** 2 + (dy / hh) ** 2) ** .5
            else: t = min(hw / abs(dx) if dx else 9e9, hh / abs(dy) if dy else 9e9)
            return ax + dx * t, ay + dy * t
        import math
        labels = []
        for a, b, label, dashed, via, sp in self.edges:
            pts = [self.xy(a)] + [(c * CW + X0, r * RH + Y0) for c, r in via] + [self.xy(b)]
            pts[0] = (pts[0][0] + sp[0], pts[0][1] + sp[1]) if sp else clip(a, pts[1]); pts[-1] = clip(b, pts[-2])
            for p, q in zip(pts, pts[1:]):
                if dashed:
                    L = math.dist(p, q); n_ = max(1, int(L / 9))
                    for i in range(0, n_, 2): d.line([(p[0] + (q[0] - p[0]) * i / n_, p[1] + (q[1] - p[1]) * i / n_), (p[0] + (q[0] - p[0]) * min(i + 1, n_) / n_, p[1] + (q[1] - p[1]) * min(i + 1, n_) / n_)], fill='#55626A', width=2)
                else: d.line([p, q], fill='#55626A', width=2)
            (px, py), (qx, qy) = pts[-2], pts[-1]; ang = math.atan2(qy - py, qx - px)
            d.polygon([(qx, qy), (qx - 11 * math.cos(ang - .4), qy - 11 * math.sin(ang - .4)), (qx - 11 * math.cos(ang + .4), qy - 11 * math.sin(ang + .4))], fill='#55626A')
            if label:
                seg = max(zip(pts, pts[1:]), key=lambda s: math.dist(*s)); labels.append(((seg[0][0] + seg[1][0]) / 2, (seg[0][1] + seg[1][1]) / 2, label))
        for id, n in self.nodes.items():
            shape, fill, border, tc = STYLE[n['kind']]; x, y = self.xy(id); w, h = n['w'], n['h']; b = [x - w / 2, y - h / 2, x + w / 2, y + h / 2]
            if shape == 'ellipse': d.ellipse(b, fill=fill, outline=border, width=2)
            elif shape == 'diamond': d.polygon([(x, b[1]), (b[2], y), (x, b[3]), (b[0], y)], fill=fill, outline=border, width=2)
            elif shape == 'hexagon': d.polygon([(b[0] + 14, b[1]), (b[2] - 14, b[1]), (b[2], y), (b[2] - 14, b[3]), (b[0] + 14, b[3]), (b[0], y)], fill=fill, outline=border, width=2)
            elif shape == 'rectangle3d': d.rectangle([b[0] + 6, b[1] - 6, b[2] + 6, b[3] - 6], fill='#DCD3EE', outline=border); d.rectangle(b, fill=fill, outline=border, width=2)
            elif shape == 'roundrectangle': d.rounded_rectangle(b, 10, fill=fill, outline=border, width=2)
            else: d.rectangle(b, fill=fill, outline=border, width=2)
            f = fb if n['kind'] in ('start', 'tab') else fn
            lines = n['label'].split('\n'); lh = 15; y0 = y - lh * len(lines) / 2
            for i, t in enumerate(lines):
                tw = d.textlength(t, font=f); d.text((x - tw / 2, y0 + i * lh), t, font=f, fill=tc)
        for x, y, t in labels:
            lines = t.split('\n'); w = max(d.textlength(s, font=fs) for s in lines); hgt = 13 * len(lines)
            d.rectangle([x - w / 2 - 3, y - hgt / 2 - 2, x + w / 2 + 3, y + hgt / 2 + 2], fill='white')
            for i, s in enumerate(lines): d.text((x - d.textlength(s, font=fs) / 2, y - hgt / 2 + i * 13), s, font=fs, fill='#3D4A4D')
        im.save(path)

    def write(self, preview=True):
        open(os.path.join(OUT, self.name + '.graphml'), 'w', encoding='utf-8').write(self.graphml())
        if preview:
            try: self.png(os.path.join(OUT, self.name + '.png'))
            except ImportError: pass


def architecture():
    g = D('01-architecture-overview', 'Build Ledger: high-level architecture')
    g.lane('Your devices', 0, 0, 0.9, 6)
    g.lane('Build Ledger app (runs in the browser)', 1.9, 0, 3.4, 6)
    g.lane('Home Assistant host', 4.4, 0, 5.6, 6)
    g.lane('GitHub', 6.6, 0, 6.8, 6)
    g.n('phone', 'Phone\n(browser / home screen)', 0.45, 0.6, 'start', 200, 64)
    g.n('pc', 'Computer / tablet\n(browser)', 0.45, 2.1, 'start', 200, 64)
    g.n('apk', 'Android app\n(optional APK)', 0.45, 3.6, 'start', 200, 64)
    g.n('user', 'You: password, MFA methods,\nrecovery key', 0.45, 5.3, 'note', 210, 60)
    g.n('ui', 'Screens: Projects, Stock, Tools,\nBooks, Reports, More', 2.4, 0.6, 'step', 250, 60)
    g.n('logic', 'Costing: FIFO lots, tools,\nGST, invoices, reports', 2.4, 1.7, 'step', 250, 60)
    g.n('ocr', 'Receipt scanning\n(OCR on the device)', 2.4, 2.8, 'step', 250, 60)
    g.n('crypto', 'Encryption (Web Crypto)\nAES-256-GCM, PBKDF2, MFA', 2.4, 3.9, 'key', 250, 64)
    g.n('local', 'Device storage (encrypted)\nlocalStorage + IndexedDB', 2.4, 5.0, 'store', 250, 60)
    g.n('sync', 'Sync engine\n(merge + retry)', 3.4, 5.0, 'step', 170, 60)
    g.n('cf', 'https address\n(Cloudflare Tunnel or proxy)', 4.9, 0.6, 'server', 230, 60)
    g.n('addon', 'Build Ledger add-on\nserver.py (port 8099)', 4.9, 2.2, 'server', 230, 64)
    g.n('static', 'App files + bundled\nOCR / QR libraries', 5.65, 1.45, 'server', 190, 56)
    g.n('vaults', 'Encrypted vault per user\n/config/build_ledger/data', 4.9, 3.6, 'store', 230, 60)
    g.n('opts', 'Add-on options\n/data/options.json', 5.6, 3.0, 'note', 170, 56)
    g.n('backup', 'HA backups\n(include /config)', 4.9, 5.0, 'store', 200, 56)
    g.n('sup', 'HA Supervisor\nbuilds + updates', 5.85, 5.0, 'server', 180, 60)
    g.n('repo', 'build-ledger-addon\nsource, guides,\nCHANGELOG', 6.7, 3.0, 'server', 180, 76)
    for a, r in (('phone', 0.6), ('pc', 2.1), ('apk', 3.6)): g.e(a, 'cf', 'https' if a == 'phone' else '', via=[(1.15, r), (1.15, -0.3), (4.9, -0.3)])
    g.e('cf', 'addon'); g.e('addon', 'static', 'serves', via=[(5.65, 2.2)]); g.e('static', 'ui', 'loads the app', dashed=True, via=[(5.65, 1.0), (3.8, 1.0), (3.8, 0.6)])
    g.e('ui', 'logic'); g.e('logic', 'ocr'); g.e('ocr', 'crypto'); g.e('crypto', 'local', 'encrypted')
    g.e('crypto', 'sync', 'encrypted vault', via=[(3.4, 3.9)]); g.e('sync', 'addon', 'token + ciphertext', via=[(4.2, 5.0), (4.2, 2.2)])
    g.e('addon', 'vaults', 'atomic write'); g.e('opts', 'addon', dashed=True, via=[(5.25, 3.0)], sp=(-85, 0)); g.e('vaults', 'backup', dashed=True)
    g.e('repo', 'sup', 'update available', via=[(6.7, 5.0)]); g.e('sup', 'addon', 'build + restart', via=[(6.2, 5.0), (6.2, 2.45), (5.5, 2.45)])
    g.e('user', 'crypto', 'unlock', dashed=True, via=[(1.45, 5.3), (1.45, 3.9)])
    return g


def mfa():
    g = D('02-mfa-sign-in', 'Signing in with MFA (replaces the earlier 2FA)')
    g.lane('Sign in (every time)', 0, 0, 4.8, 7)
    g.lane('Set up methods (More > MFA)', 5.6, 0, 6.6, 7)
    g.n('open', 'Open the app', 0, 0, 'start', 170, 50)
    g.n('pw', 'Username + password\n(sync server shown read-only)', 0, 1, 'step', 210, 60)
    g.n('wait', 'Too many wrong tries?', 0, 2.1, 'decision', 180, 86)
    g.n('locked', 'Wait 30 s, doubling\n(max 1 hour)', 1, 2.1, 'bad', 180, 56)
    g.n('kdf', 'PBKDF2-SHA-256 600k:\npassword -> key-encryption key', 0, 3.2, 'key', 220, 64)
    g.n('unwrap', 'Unwrap data key,\ndecrypt vault (AES-GCM)', 0, 4.2, 'step', 200, 60)
    g.n('pwok', 'Decrypted?', 0, 5.2, 'decision', 150, 80)
    g.n('fail', 'Wrong username or\npassword (counted)', 1, 5.2, 'bad', 190, 60)
    g.n('mfaon', 'MFA on?', 0, 6.3, 'decision', 150, 80)
    g.n('choose', 'Choose a method\n(step 1 of 1, or 1 of 2)', 3.2, 6.3, 'step', 210, 60)
    g.n('pk', 'Passkey / security key\n(device prompt)', 2.2, 4.8, 'step', 200, 60)
    g.n('code', 'Authenticator app\n6-digit code', 3.2, 4.8, 'step', 180, 60)
    g.n('rec', 'Recovery code\n(single use)', 4.2, 4.8, 'step', 170, 60)
    g.n('pkv', 'Check signature with the\nsaved public key, site\nand counter', 2.2, 3.4, 'key', 200, 72)
    g.n('codev', 'Valid now (±30 s), not\nused before, not the\nsame method twice', 3.2, 3.4, 'key', 200, 72)
    g.n('recv', 'Matches a saved code\n(hash) -> code removed', 4.2, 3.4, 'key', 190, 64)
    g.n('more', 'Another method\nneeded?', 3.2, 1.9, 'decision', 180, 86)
    g.n('in', 'Unlocked: app opens,\nsync starts', 4.2, 0.3, 'ok', 200, 60)
    g.n('forgot', 'Forgot password? Recovery key\n-> new password, MFA off', 1.6, 0.3, 'note', 240, 56)
    g.n('addt', 'Add authenticator app:\nscan QR, confirm a code', 6.1, 0.4, 'step', 220, 60)
    g.n('addp', 'Add passkey / security key:\nthe device keeps the private\nkey, the app the public key', 6.1, 1.6, 'step', 230, 72)
    g.n('codes', 'First method: 8 recovery\ncodes, shown once', 6.1, 2.9, 'key', 220, 60)
    g.n('need', 'Sign-in needs: password +\n1 extra, or 2 different', 6.1, 4.1, 'step', 220, 60)
    g.n('lower', 'Remove a method, lower to 1,\nnew codes: confirm with a\ncurrent method first', 6.1, 5.3, 'note', 240, 72)
    g.n('migr', 'Upgrading: the 2FA app becomes\nMFA method 1; its recovery\ncodes keep working', 6.1, 6.6, 'note', 240, 72)
    g.e('open', 'pw'); g.e('pw', 'wait'); g.e('wait', 'locked', 'yes'); g.e('wait', 'kdf', 'no'); g.e('kdf', 'unwrap'); g.e('unwrap', 'pwok')
    g.e('pwok', 'fail', 'no'); g.e('fail', 'pw', 'try again', dashed=True, via=[(1.62, 5.2), (1.62, 1.0)]); g.e('pwok', 'mfaon', 'yes')
    g.e('mfaon', 'choose', 'yes'); g.e('mfaon', 'in', 'no', via=[(-0.45, 6.3), (-0.45, -0.45), (4.2, -0.45)])
    g.e('choose', 'pk', via=[(3.2, 5.7), (2.2, 5.7)]); g.e('choose', 'code'); g.e('choose', 'rec', via=[(3.2, 5.7), (4.2, 5.7)])
    g.e('pk', 'pkv'); g.e('code', 'codev'); g.e('rec', 'recv')
    g.e('pkv', 'more', 'valid', via=[(2.2, 1.9)]); g.e('codev', 'more', 'valid'); g.e('recv', 'in', 'valid: done')
    g.e('more', 'in', 'no', via=[(3.2, 0.3)]); g.e('more', 'choose', 'yes: use a different method', dashed=True, via=[(4.72, 1.9), (4.72, 6.85), (3.2, 6.85)])
    g.e('addt', 'codes', dashed=True, via=[(6.95, 0.4), (6.95, 2.9)]); g.e('addp', 'codes', dashed=True); g.e('codes', 'need')
    return g


def encryption():
    g = D('03-end-to-end-encryption', 'End-to-end encryption: keys, what is encrypted, what leaves the device')
    g.lane('Only you know', 0, 0, 0, 6)
    g.lane('In the browser while unlocked', 1, 0, 2, 6)
    g.lane('On the device', 3, 0, 3, 6)
    g.lane('On the server', 4.1, 0, 4.1, 6)
    g.n('pw', 'Password', 0, 0.5, 'key', 170, 50)
    g.n('rk', 'Recovery key\n(160-bit, shown once)', 0, 2.2, 'key', 190, 56)
    g.n('xp', 'Export password', 0, 5.4, 'key', 170, 50)
    g.n('kek', 'PBKDF2-SHA-256 600k\n+ random salt -> KEK', 1, 0.5, 'step', 200, 56)
    g.n('rkek', 'PBKDF2 100k\n+ salt -> recovery KEK', 1, 2.2, 'step', 200, 56)
    g.n('tok', 'PBKDF2 600k, salt =\n"buildledger-auth|user"\n-> sign-in token', 1, 3.6, 'step', 210, 70)
    g.n('xk', 'PBKDF2 600k -> export key', 1, 5.4, 'step', 210, 50)
    g.n('dek', 'Data key (DEK)\nrandom AES-256-GCM', 2, 1.35, 'key', 200, 64)
    g.n('enc', 'Encrypt / decrypt\nAES-256-GCM (Web Crypto)', 2, 2.9, 'step', 210, 60)
    g.n('data', 'Your data: projects, stock,\ntools, books, settings,\nMFA methods', 2, 4.4, 'note', 210, 72)
    g.n('vault', 'Vault: ciphertext of {db, auth}\n+ DEK wrapped by password\n+ DEK wrapped by recovery key', 3, 1.35, 'store', 240, 72)
    g.n('docs', 'Photos and documents\n(each encrypted with DEK)', 3, 3.1, 'store', 230, 60)
    g.n('blx', 'Encrypted backup (.blx)', 3, 5.4, 'store', 210, 50)
    g.n('srvv', 'Same encrypted vault\n(cannot be read here)', 4.1, 1.35, 'server', 200, 60)
    g.n('srvh', 'SHA-256 of sign-in token\n(not the password)', 4.1, 3.6, 'server', 200, 60)
    g.n('never', 'Never sent: password,\nrecovery key, DEK,\nphotos, plain data', 4.1, 5.2, 'note', 200, 72)
    g.e('pw', 'kek'); g.e('pw', 'tok', via=[(0.5, 0.5), (0.5, 3.6)]); g.e('rk', 'rkek'); g.e('xp', 'xk')
    g.e('kek', 'dek', 'unwraps'); g.e('rkek', 'dek', 'unwraps'); g.e('dek', 'enc'); g.e('data', 'enc', dashed=True)
    g.e('enc', 'vault', 'save'); g.e('enc', 'docs'); g.e('xk', 'blx', 'encrypts export')
    g.e('vault', 'srvv', 'sync'); g.e('tok', 'srvh', 'X-Auth header')
    return g


def dataflow():
    g = D('04-data-flow-and-sync', 'Data flow: saving, syncing between devices, moving or deleting the server copy')
    g.lane('Device A', 0, 0, 1.4, 7.2)
    g.lane('Server (add-on)', 2, 0, 2.6, 7.2)
    g.lane('Device B', 3.3, 0, 4.2, 7.2)
    g.n('edit', 'You change something\n(any tab)', 0, 0.3, 'start', 200, 56)
    g.n('stamp', 'save(): record marked changed\n(_u) or deleted (_del)', 0, 1.3, 'step', 230, 60)
    g.n('local', 'Encrypt + store locally\n(works offline)', 0, 2.4, 'store', 220, 56)
    g.n('sched', 'Sync after 4 s, every 30 s,\non return / back online', 1.1, 2.4, 'note', 210, 60)
    g.n('get', 'GET /api/vault\n(token)', 1.1, 3.6, 'step', 180, 56)
    g.n('merge', 'Decrypt server copy, merge:\nnewest change wins,\ndeletions remembered', 0, 4.8, 'step', 230, 72)
    g.n('put', 'PUT encrypted vault\nwith baseRev', 1.1, 6.0, 'step', 190, 56)
    g.n('rev', 'baseRev = current?', 2.2, 6.0, 'decision', 180, 86)
    g.n('store', 'Save atomically,\nrev + 1', 2.2, 4.6, 'store', 190, 56)
    g.n('conf', '409: someone synced first\n-> GET, merge, retry', 1.1, 7.1, 'bad', 220, 56)
    g.n('state', 'Vault state?', 2.2, 2.4, 'decision', 160, 80)
    g.n('notes', '"moved": follow the new URL\n(Change server > Move)\n410 "deleted": stop syncing,\nkeep the data on the device', 2.2, 0.75, 'note', 240, 86)
    g.n('bget', 'GET every 30 s\nand when opened', 3.75, 2.4, 'step', 200, 56)
    g.n('bmerge', 'rev changed -> decrypt,\nmerge, show the change', 3.75, 3.8, 'step', 220, 60)
    g.n('bedit', 'B edits too: same\nsave / merge / PUT path', 3.75, 5.2, 'step', 210, 60)
    g.n('ocr', 'Receipt photos are read on\nthe device, never uploaded', 3.75, 6.6, 'note', 220, 56)
    g.e('edit', 'stamp'); g.e('stamp', 'local'); g.e('local', 'sched', dashed=True); g.e('sched', 'get'); g.e('get', 'state', via=[(1.62, 3.6), (1.62, 2.4)])
    g.e('state', 'merge', 'normal', via=[(2.2, 4.07), (0, 4.07)]); g.e('state', 'notes', 'moved / deleted')
    g.e('merge', 'put', via=[(0, 6.0)]); g.e('put', 'rev'); g.e('rev', 'store', 'yes'); g.e('rev', 'conf', 'no', via=[(2.2, 7.1)])
    g.e('conf', 'get', dashed=True, via=[(0.55, 7.1), (0.55, 3.6)])
    g.e('store', 'bget', 'next poll', dashed=True, via=[(2.95, 4.6), (2.95, 2.4)]); g.e('bget', 'bmerge'); g.e('bmerge', 'bedit')
    return g


def tabs():
    g = D('05-tab-capabilities', 'What each tab does')
    cols = [('Projects', ['New / edit project\n(margin, status)', 'Use stock: search,\nFIFO or a chosen lot', 'Charge a different total\n(e.g. whole pack)',
                          'Edit or delete stock used', 'Use tool (+ accessories)', 'Add cost: labour, travel,\nvehicle, other', 'Invoice from project', 'Photos and documents']),
            ('Stock', ['Search stock', 'New item (lot, unit cost)', 'Edit item: name, unit,\nlow-stock alert', 'Edit lot: date, qty, total,\non hand (stocktake)',
                       'Add / remove lots', 'Merge duplicate items', 'Scan receipt -> review\n-> add to inventory', 'Low-stock highlight']),
            ('Tools', ['New tool: price,\nlifetime, unit', 'Lifetime suggestions', 'Accessories linked\nto a parent tool', 'Cost per use =\nprice / lifetime', 'Wear bar, past-life warning']),
            ('Books', ['Vendors (contact, ABN)', 'Customers', 'Purchases: GST mode,\nmaterial lines -> stock', 'Charges (freight)', 'Scan receipt',
                       'Invoices: GST, numbering,\npaid / unpaid, print / PDF', 'Scan business card /\nletterhead details', 'Documents']),
            ('Reports', ['Sales and invoices', 'GST summary', 'Customer summary /\ndetails', 'Purchases / vendor details', 'Project profit', 'Stock by lot / by item',
                         'Filters: dates, customer,\nvendor, status', 'Export CSV, print']),
            ('More', ['Business settings, invoice\nprefix, GST rate, currency', 'Server sync: status, sync now,\nchange server, turn off', 'MFA: authenticator apps,\npasskeys, recovery codes',
                      'Change password, recovery\nkey, auto-lock, lock now', 'Export (encrypted / plain),\nimport backup', 'Help: user guide,\nadministrator guide', 'Erase this device'])]
    for k, (t, items) in enumerate(cols):
        g.lane('', k, 0, k, len(items) + 0.4)
        g.n(f't{k}', t, k, 0.1, 'tab', 190, 44)
        prev = f't{k}'
        for i, it in enumerate(items):
            id = f't{k}_{i}'; g.n(id, it, k, i + 1.15, 'step', 205, 58); g.e(prev, id); prev = id
    return g


def connections():
    g = D('06-how-tabs-connect', 'How the tabs connect: from receipt to report')
    for k, t in enumerate(('Books', 'Stock', 'Projects', 'Tools', 'Reports', 'More')): g.lane(t, k, 0, k, 7.3)
    g.n('ven', 'Vendor', 0, 0.3, 'step', 170, 48)
    g.n('scan', 'Scan receipt\n(review + edit lines)', 0, 1.45, 'start', 200, 60)
    g.n('pur', 'Purchase\n(lines, GST)', 0, 2.6, 'step', 170, 56)
    g.n('lot', 'One stock lot per line\n(qty, cost before GST)', 1, 2.6, 'store', 200, 60)
    g.n('item', 'Stock item: edit item / lot;\nchanges flow to projects\nand purchase lines', 1, 4.0, 'step', 210, 72)
    g.n('use', 'Use stock on project\n(search, FIFO, charge)', 2, 2.6, 'step', 200, 60)
    g.n('tool', 'Tool / accessory', 3, 2.6, 'step', 180, 50)
    g.n('tuse', 'Use tool\n(hours x cost per hour)', 3, 4.0, 'step', 200, 56)
    g.n('cost', 'Project cost =\nstock + tools + other', 2, 4.0, 'ok', 200, 60)
    g.n('other', 'Add cost\n(labour, travel...)', 2, 5.3, 'step', 190, 56)
    g.n('cust', 'Customer', 0, 5.3, 'step', 170, 48)
    g.n('inv', 'Invoice (price, GST,\npaid / unpaid)', 0, 6.5, 'step', 190, 56)
    g.n('rsale', 'Sales + GST summary', 4, 5.8, 'server', 190, 50)
    g.n('rprof', 'Project profit', 4, 4.0, 'server', 180, 50)
    g.n('rstock', 'Stock by lot / item', 4, 2.6, 'server', 180, 50)
    g.n('rpur', 'Purchases + GST paid', 4, 1.2, 'server', 190, 50)
    g.n('docs', 'Photos / documents attach\nto projects, purchases,\ninvoices, vendors, customers', 5, 1.0, 'note', 220, 72)
    g.n('sync', 'Sync: all of this reaches\nyour other devices', 5, 3.0, 'note', 210, 60)
    g.n('set', 'Settings: invoice prefix,\nGST rate, business details\n(used on invoices)', 5, 5.2, 'note', 210, 72)
    g.e('scan', 'ven', 'new vendor', dashed=True); g.e('scan', 'pur', 'creates'); g.e('pur', 'lot'); g.e('lot', 'item'); g.e('lot', 'use')
    g.e('use', 'cost'); g.e('tool', 'tuse'); g.e('tuse', 'cost'); g.e('other', 'cost'); g.e('cust', 'inv')
    g.e('cost', 'inv', 'suggested price', via=[(1.55, 4.0), (1.55, 6.5)]); g.e('inv', 'rsale', via=[(0, 7.05), (4, 7.05)]); g.e('cost', 'rprof', via=[(2 + 60 / CW, 3.3), (4, 3.3)], sp=(60, -30))
    g.e('lot', 'rstock', dashed=True, via=[(1, 1.95), (4, 1.95)]); g.e('pur', 'rpur', dashed=True, via=[(-0.42, 2.6), (-0.42, -0.3), (4, -0.3)])
    return g


if __name__ == '__main__':
    for f in (architecture, mfa, encryption, dataflow, tabs, connections):
        g = f(); g.write(); print('wrote', g.name)
