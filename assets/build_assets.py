"""Draws the profile page: one line through eight projects, one card per project, and the research question.
Run: python3 assets/build_assets.py"""
import re, sys
from kit import *
# accent for shapes and text-safe accent, per project and mode
P = {  # key: (shape colour, text on light, text on dark)
    'ibn': ('#5E5CE6', '#4B49C8', '#A3A1FF'), 'llm': ('#A94BDB', '#8A35C2', '#D9A0F7'), 'finance': ('#6E6CF0', '#4F4DD0', '#ABA9FF'), 'monitor': ('#0A84FF', '#0060C7', '#6CB6FF'),
    'moneyflows': ('#FF375F', '#D30036', '#FF7F98'), 'placement': ('#1FA3B8', '#0F6F82', '#5FD0E2'), 'scheduler': ('#F08C00', '#A34F00', '#FFB340'), 'backup': ('#27AE4D', '#157A35', '#4CDB74')}
def acc(k, c): return P[k][1 if c['mode'] == 'light' else 2]
def tint(k, c, t=.1): return mix(c['panel'], P[k][0], t if c['mode'] == 'light' else t * 1.7)

# ---- hero: one line -----------------------------------------------------------------
STAR = 'H45Q41 -40 6 -44Q41 -48 45 -88Q49 -48 84 -44Q49 -40 45 0H'
LINE = [  # key, width, path from (0,0) to (width,0), extra strokes, label
    ('ibn', 112, 'C10 0 8 -12 8 -24V-72Q8 -88 24 -88H88Q104 -88 104 -72V-40Q104 -24 88 -24H58L38 0H112', 'M32 -66H80M32 -47H62', 'requests'),
    ('llm', 90, STAR + '90', '', 'models'),
    ('finance', 96, 'H10V-22Q10 -28 16 -28H28V-50Q28 -56 34 -56H46V-82Q46 -88 52 -88H76Q82 -88 82 -82V0H96', '', 'money'),
    ('monitor', 108, 'H16L25 -14L34 0H46L58 -88L73 17L82 0H108', '', 'outages'),
    ('moneyflows', 84, 'H6Q14 0 14 -10V-78Q14 -90 26 -90H58Q70 -90 70 -78V-10Q70 0 78 0H84', 'M26 -66C34 -66 35 -60 42 -60S50 -66 58 -66M26 -47C34 -47 35 -41 42 -41S50 -47 58 -47M26 -28C34 -28 35 -22 42 -22S50 -28 58 -28', 'markets'),
    ('placement', 104, 'H10V-50L52 -90L94 -50V0H104', 'M40 -34A17 17 0 0 1 64 -34M31 -44A30 30 0 0 1 73 -44', 'signal'),
    ('scheduler', 96, 'H48A44 44 0 1 0 47.900 0H96', 'M48 -66V-44L62 -34', 'turns'),
    ('backup', 96, 'H78A14 14 0 0 0 78 -28H24A14 14 0 0 1 24 -56H72A14 14 0 0 0 72 -84H40', '', 'backups')]
def shift(d, x, y, k):
    """Absolute path commands moved to (x, y) and scaled by k."""
    out = ''
    for cmd, args in re.findall(r'([MLHVCSQA])([^A-Z]*)', d):
        n = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', args)]
        if cmd == 'H': n = [x + v * k for v in n]
        elif cmd == 'V': n = [y + v * k for v in n]
        elif cmd == 'A': n = [n[0] * k, n[1] * k, n[2], n[3], n[4], x + n[5] * k, y + n[6] * k]
        else: n = [(x if i % 2 == 0 else y) + v * k for i, v in enumerate(n)]
        out += cmd + ' '.join(f'{v:.4g}' if cmd == 'A' and i in (2, 3, 4) else f'{v:.1f}' for i, v in enumerate(n))
    return out
def run(items, x, y, k, gap):
    """Lay motifs on a baseline. Returns pieces (key, path), extras, labels and the end point."""
    pcs, ex, lab = [], [], []
    for i, (key, w, d, e, t) in enumerate(items):
        if i: pcs += [(items[i - 1][0], f'M{x:.1f} {y:.1f}H{x + gap / 2:.1f}'), (key, f'M{x + gap / 2:.1f} {y:.1f}H{x + gap:.1f}')]; x += gap   # neighbours meet halfway
        pcs.append((key, f'M{x:.1f} {y:.1f}' + shift(d, x, y, k)))
        if e: ex.append((key, shift(e, x, y, k)))
        lab.append((x + w * k / 2, t)); x += w * k
    return pcs, ex, lab, x
def cord(pcs, ex, c, sw, dur):
    """The line as a soft round cord: colour, then a thin light along its upper edge. A mask draws it once."""
    full = ''.join(p if i == 0 else re.sub(r'^M[\d.\- ]+', '', p) for i, (_, p) in enumerate(pcs)); idle = mix(c['card'], c['ink'], .34)
    col = lambda k: P[k][0] if k else idle
    body = ''.join(f'<path d="{p}" stroke="{col(k)}"/>' for k, p in pcs if not k) + ''.join(f'<path d="{p}" stroke="{col(k)}"/>' for k, p in pcs if k)
    lit = ''.join(f'<path d="{p}"/>' for _, p in pcs)
    defs = f'<mask id="draw" maskUnits="userSpaceOnUse" x="0" y="0" width="960" height="700"><path class="draw" pathLength="1" d="{full}" fill="none" stroke="#fff" stroke-width="{sw * 2.2:g}" stroke-linecap="round" stroke-linejoin="round"/></mask>'
    s = f'<g fill="none" stroke-linecap="round" stroke-linejoin="round" mask="url(#draw)"><g stroke-width="{sw}" filter="url(#lift)">{body}</g><g stroke="#FFFFFF" stroke-opacity=".38" stroke-width="{sw * .22:g}" transform="translate({-sw * .1:g} {-sw * .24:g})">{lit}</g></g>'
    s += f'<g class="late" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="{sw * .55:g}">' + ''.join(f'<path d="{p}" stroke="{P[k][0]}"/>' for k, p in ex) + '</g>'
    style = f'.draw{{stroke-dasharray:1;animation:w {dur}s cubic-bezier(.45,.05,.25,1) .2s backwards}}.late{{animation:o .8s ease-out {dur * .8:.1f}s backwards}}@keyframes w{{from{{stroke-dashoffset:1}}}}@keyframes o{{from{{opacity:0}}}}@media (prefers-reduced-motion:reduce){{.draw,.late{{animation:none}}}}'
    return s, defs, style
HT = ('Yousef Rafique', 'I build network automation and AI tools. One continuous line draws eight projects: a speech bubble for requests, a spark for models, bars for money, a pulse for outages, a phone for markets, a house for signal, a clock for turns and stacked layers for backups.')
def hero(c):
    pcs, ex, lab, x = run(LINE, 40, 372, 1, 12); pcs.insert(0, (None, 'M-20 372H40')); s, defs, st = cord(pcs, ex, c, 10, 3.4)
    b = text(48, 124, 'Yousef Rafique', 88, c['ink'], 700, ls=-3.2) + text(52, 176, 'I build network automation and AI tools.', 27, c['sub'], ls=-.3)
    svg('hero', 960, 450, c, b + s + ''.join(text(u, 416, t, 16, c['sub'], 500, 'middle') for u, t in lab), *HT, defs, st)
    k, y1, y2 = .72, 262, 420; A, B = LINE[:4], LINE[4:]
    p1, e1, l1, x1 = run(A, 24, y1, k, 14); p2, e2, l2, x2 = run(B, 38, y2, k, 16); m = 312
    p1 += [(None, f'M{x1:.1f} {y1}H352Q368 {y1} 368 {y1 + 16}V{m - 16}Q368 {m} 352 {m}H36Q20 {m} 20 {m + 16}V{y2 - 14}Q20 {y2} 34 {y2}H38')]
    s, defs, st = cord([(None, f'M-10 {y1}H24')] + p1 + p2, e1 + e2, c, 8, 3.8)
    b = text(22, 68, 'Yousef Rafique', 47, c['ink'], 700, ls=-1.6) + lines(24, 106, ['I build network automation', 'and AI tools.'], 20, c['sub'], 1.35)
    svg('hero-phone', 390, 474, c, b + s + ''.join(text(u, y1 + 28, t, 14, c['sub'], 500, 'middle') for u, t in l1) + ''.join(text(u, y2 + 30, t, 14, c['sub'], 500, 'middle') for u, t in l2), *HT, defs, st)

# ---- cards: a picture, a name, one line, the technologies ------------------------------
CARD = {
    'ibn': ('Intent-Based Networking', ['Plain-English requests become router', 'config, or a refusal that says why.'], 'Python, Pydantic, YANG'),
    'llm': ('Local LLM Control Panel', ['Gives a model on your own Mac tools,', 'document search and a chat panel.'], 'MLX, Streamlit, LangChain, Chroma'),
    'finance': ('Personal Finance Assistant', ['Bank statements in one private ledger,', 'checked to the cent.'], 'Python, FastAPI, SQLite, Next.js'),
    'monitor': ('Internet Stability Monitor', ['Records every outage it sees, and says', 'which side of your router broke.'], 'Python, Docker, Prometheus, Grafana'),
    'moneyflows': ('MoneyFlows', ['My iPhone and iPad app that estimates', 'where money moved. This is its site.'], 'On the App Store. Site: HTML and CSS'),
    'placement': ('4G Router Placement Analyzer', ['Scores each spot in a home, so the', 'router goes in the best one.'], 'Bash, Python, pandas'),
    'scheduler': ('CPU Scheduler Simulator', ['Shows what longer turns cost when', '10,000 processes share one CPU.'], 'C++, Python'),
    'backup': ('Raspberry Pi Time Machine', ['One spare drive, one private backup', 'share for every Mac in the house.'], 'Bash, Samba, Avahi, systemd')}
W0, H0 = 376, 176     # the picture area
def box(x, y, w, h, r, c, fill=None, stroke=None, lift=True): return rect(x, y, w, h, r, fill or c['panel'], stroke or c['line'], 1, 'filter="url(#lift)"' if lift else '')
def pic_ibn(c, k, a):
    f = P[k][0]; on = '#4B49C8'; s = rect(22, 34, 146, 86, 18, on, extra='filter="url(#lift)"') + f'<path d="M44 112v30l30 -26z" fill="{on}"/>' + lines(40, 66, ['Service 800', 'on PE1, PE2'], 16, '#FFFFFF', 1.55, w=600)
    for i, n in enumerate(('PE1', 'PE2')): s += arrow([(168, 77), (196, 77), (196, 50 + i * 70), (222, 50 + i * 70)], c, f, 2.5) + box(226, 22 + i * 70, 128, 58, 12, c) + text(240, 46 + i * 70, n, 14, a, 700) + text(240, 67 + i * 70, 'service-id 800', 13, c['ink'], mono=True, ls=-.4)
    return s
def pic_llm(c, k, a):
    f = '#8A35C2'; s = ''
    for i, (x, y) in enumerate(((222, 24), (262, 18), (302, 30), (286, 66), (322, 78), (234, 62))): s += box(x, y, 34, 42, 7, c, stroke=f if i == 5 else None) + f'<path d="M{x + 8} {y + 13}h18M{x + 8} {y + 21}h18M{x + 8} {y + 29}h11" stroke="{f if i == 5 else c["arrow"]}" stroke-width="2.500" stroke-linecap="round"/>'
    s += arrow([(188, 48), (208, 48), (208, 83), (230, 83)], c, P[k][0], 2.5) + box(20, 26, 168, 44, 22, c) + text(104, 53, 'default API port?', 16, c['ink'], 500, 'middle')
    return s + rect(154, 122, 200, 38, 19, f, extra='filter="url(#lift)"') + text(254, 147, 'The port is 7007', 16, '#FFFFFF', 600, 'middle') + arrow([(251, 104), (251, 119)], c, P[k][0], 2.5)
def pic_finance(c, k, a):
    rows = [('Opening', '398.35'), ('Purchases', '+338.12'), ('Payment', '−398.35'), ('Closing', '338.12')]; s = box(24, 16, 186, 144, 14, c)
    for i, (n, v) in enumerate(rows): s += text(40, 44 + i * 31, n, 15, c['ink'], 700 if i in (0, 3) else 400) + text(194, 44 + i * 31, v, 15, c['ink'], 700 if i in (0, 3) else 400, 'end')
    s += text(298, 156, 'Sample data', 13, c['sub'], a='middle')
    s += f'<path d="M40 117H194" stroke="{c["line"]}" stroke-width="1.5"/>' + arrow([(210, 88), (238, 88)], c, P[k][0], 2.5)
    return s + box(242, 48, 112, 80, 14, c) + text(298, 74, 'Difference', 14, c['sub'], a='middle') + text(298, 105, '0.00', 26, a, 700, 'middle') + f'<path d="M264 114H332M264 119H332" stroke="{a}" stroke-width="2"/>'
def pic_monitor(c, k, a):
    f = P[k][0]; red = '#E5484D'; s = box(20, 40, 146, 88, 14, c) + box(210, 40, 146, 88, 14, c)
    s += f'<path d="M36 86H56L62 70L69 98L74 86H96L102 70L109 98L114 86H262L270 52L280 110L286 86H302" fill="none" stroke="{f}" stroke-width="3.500" stroke-linecap="round" stroke-linejoin="round"/><path d="M312 86H342" stroke="{c["arrow"]}" stroke-width="3" stroke-dasharray="1 8" stroke-linecap="round"/>'
    s += f'<path d="M172 70L166 28M204 70L210 28" stroke="{c["arrow"]}" stroke-width="5" stroke-linecap="round"/>' + rect(154, 68, 68, 36, 12, mix(c['panel'], c['ink'], .07), c['line'], 1, 'filter="url(#lift)"') + f'<circle cx="172" cy="86" r="5" fill="{f}"/><circle cx="204" cy="86" r="5" fill="{red}"/>'
    s += f'<circle cx="304" cy="86" r="11" fill="{red}"/><path d="M300 82l8 8M308 82l-8 8" stroke="#fff" stroke-width="2.500" stroke-linecap="round"/>'
    return s + text(93, 152, 'your network', 15, c['sub'], 500, 'middle') + text(283, 152, 'your provider', 15, c['ink'], 600, 'middle')
def pic_moneyflows(c, k, a):
    G = ('#6BD3A4', '#39A36B', '#0B7A52'); s = ''
    for i, g in enumerate(G): y = 66 + i * 26; s += f'<path d="M-10 {y - 24}C70 {y - 24} 90 {y + 16} 188 {y + 16}S306 {y - 24} 386 {y - 24}" fill="none" stroke="{g}" stroke-width="11" stroke-linecap="round"/>'
    s += rect(142, 12, 92, 190, 20, '#0B0B0C', '#3F3F44', 1.5, 'filter="url(#lift)"') + rect(147, 17, 82, 184, 15, c['panel'])
    s += '<g clip-path="url(#scr)">' + ''.join(f'<path d="M-10 {66 + i * 26 - 24}C70 {66 + i * 26 - 24} 90 {66 + i * 26 + 16} 188 {66 + i * 26 + 16}S306 {66 + i * 26 - 24} 386 {66 + i * 26 - 24}" fill="none" stroke="{g}" stroke-width="11"/>' for i, g in enumerate(G)) + '</g>'
    return s + text(188, 46, 'Today', 16, c['ink'], 700, 'middle')
def pic_placement(c, k, a):
    from iso import Iso, GRADS
    I = Iso(176, 56, .92); s = ''; dk = c['mode'] == 'dark'
    for x, y, w, d, v, t in ((0, 0, 66, 72, 56, .35), (70, 0, 72, 72, 85, 1), (70, 76, 72, 46, 53, .3)):
        col = mix('#C6EBF1', '#2FB3C8', t); s += I.slab(x, y, 0, w, d, v * .62, 4, col, mix(col, '#0F6F82', .35), mix(col, '#0F6F82', .55), mix(col, '#FFFFFF', .5)); X, Y = I.p(x + w / 2, y + d / 2, v * .62); s += text(X, Y + 7, str(v), 20, '#08333C', 700, 'middle')
    return f'<g transform="translate(0 -6)">{s}</g>' + text(290, 33, 'best spot', 15, c['ink'], 600) + arrow([(284, 28), (262, 28), (262, 46)], c, a, 2)
def pic_scheduler(c, k, a):
    f = ('#B85C00', '#E07B00', '#FF9F0A', '#FFBE55', '#FFDDA0'); s = ''; x0, U = 64, 1.17; b = BURSTS
    seq = [i for i, _ in SLICE1]
    for row, (q, n) in enumerate((('1', '156 turns'), ('50', '5 turns'))):
        y = 24 + row * 74; s += text(46, y + 28, q, 18, c['ink'], 700, 'end') + rect(x0, y, 250 * U, 42, 6, mix(c['panel'], c['ink'], .05))
        if row == 0: s += ''.join(rect(x0 + i * U, y, U + .15, 42, 0, f[p]) for i, p in enumerate(seq))
        else: s += ''.join(rect(x0 + i * 50 * U + .8, y, 50 * U - 1.6, 42, 5, tint(k, c, .16), f[1]) + rect(x0 + i * 50 * U + .8, y, max(4, v * U - 1.6), 42, 5, f[i]) for i, v in enumerate(b))
        s += text(x0, y + 60, n, 14, c['sub'], 500)
    return s
def pic_backup(c, k, a):
    from iso import Iso
    I = Iso(146, 60, .62); dk = c['mode'] == 'dark'; d = ('#4A4A50', '#2E2E32', '#232326', '#6A6A70') if dk else ('#FBFBFD', '#D8D8DE', '#BDBDC5', '#FFFFFF'); s = I.slab(0, 0, 0, 262, 100, 26, 18, *d)
    for i, n in enumerate((9, 7, 5)):
        z = 26
        for j in range(n): t = j / (n - 1); h = 9 - 6.5 * t; col = mix('#0E5A27', '#9BF0B2', t); s += I.slab(14 + i * 82, 16, z, 68, 68, h, 11, mix(col, '#FFFFFF', .14), mix(col, '#000000', .2), mix(col, '#000000', .38), mix(col, '#FFFFFF', .4)); z += h + 3
    return s
BURSTS, SLICE1 = [], []
def card(key, c):
    from iso import GRADS
    GRADS.clear(); t, sub, tech = CARD[key]; a = acc(key, c); pic = globals()['pic_' + key](c, key, a); icon = re.search(r'<svg[^>]*viewBox="0 0 (\d+) \d+"[^>]*>(.*)</svg>', (OUT / f'icons/{key}.svg').read_text(), re.S)
    ic = re.sub(r'<title.*?</title>', '', icon[2]).replace('id="tile"', 'id="ti"').replace('#tile', '#ti').replace('id="g"', 'id="ti"').replace('url(#g)', 'url(#ti)')
    b = f'<rect x=".5" y=".5" width="399" height="333" rx="22" fill="{c["card"]}" stroke="{c["line"]}"/><g clip-path="url(#frame)">' + rect(12, 12, W0, H0, 0, tint(key, c)) + f'<g transform="translate(12 12)">{pic}</g></g>'
    b += f'<g transform="translate(22 204) scale({30 / int(icon[1]):.5f})">{ic}</g>' + text(62, 226, t, 20, c['ink'], 700, ls=-.4) + lines(22, 260, sub, 16.5, c['sub'], 1.36) + text(22, 314, tech, 15, a, 600)
    svg('card-' + key, 400, 334, c, b, t, ' '.join(sub) + ' ' + tech + '.', f'<clipPath id="frame"><rect x="12" y="12" width="{W0}" height="{H0}" rx="14"/></clipPath><clipPath id="scr"><rect x="147" y="17" width="82" height="184" rx="15"/></clipPath>' + ''.join(GRADS.values()), card=False)

# ---- research: where should the service run? ---------------------------------------------
RT = ('Where should a service run?', 'Devices connect to edge sites, and edge sites to a cloud. Of all the places that could host the service, one edge site and one route are chosen.')
def research(c):
    a = acc('ibn', c); red = c['line']
    def curve(p, q, v): (x, y), (u, w) = p, q; return f'M{x} {y}C{x} {(y + w) / 2} {u} {(y + w) / 2} {u} {w}' if v else f'M{x} {y}C{(x + u) / 2} {y} {(x + u) / 2} {w} {u} {w}'
    def net(dev, edge, cloud, v):
        s = ''.join(f'<path d="{curve(d, edge[e], v)}" fill="none" stroke="{c["arrow"]}" stroke-opacity=".55" stroke-width="1.8"/>' for i, d in enumerate(dev) for e in (i - 1, i) if 0 <= e < len(edge)) + ''.join(f'<path d="{curve(e, cloud, v)}" fill="none" stroke="{c["arrow"]}" stroke-opacity=".55" stroke-width="1.8"/>' for e in edge)
        s += f'<path d="{curve(dev[3], edge[2], v)}{curve(edge[2], cloud, v)}" fill="none" stroke="{a}" stroke-width="4.5" stroke-linecap="round"/>'
        s += ''.join(f'<circle cx="{x}" cy="{y}" r="10" fill="{a if i == 3 else c["panel"]}" stroke="{a if i == 3 else c["arrow"]}" stroke-width="2"/>' for i, (x, y) in enumerate(dev))
        for i, (x, y) in enumerate(edge): s += rect(x - 23, y - 23, 46, 46, 13, a if i == 2 else c['panel'], a if i == 2 else c['line'], 1.5, 'filter="url(#lift)"') + rect(x - 8, y - 8, 16, 16, 5, c['panel'] if i == 2 else mix(c['panel'], c['ink'], .16))
        x, y = cloud; return s + rect(x - 40, y - 32, 80, 64, 20, c['panel'], c['line'], 1.5, 'filter="url(#lift)"') + f'<path d="M{x - 15} {y + 11}h29a10 10 0 0 0 1 -20a14 14 0 0 0 -26 -4a12 12 0 0 0 -4 24z" fill="none" stroke="{c["ink"]}" stroke-width="2.4" stroke-linejoin="round"/>'
    b = lines(48, 122, ['Where should', 'a service run?'], 40, c['ink'], 1.12, w=700) + lines(48, 208, ['Many edge sites and a cloud', 'could all host it. My PhD', 'was about choosing.'], 19, c['sub'], 1.42)
    b += net([(470, y) for y in (62, 118, 174, 230, 286)], [(660, y) for y in (90, 146, 202, 258)], (850, 174), False) + ''.join(text(x, 342, t, 16, c['sub'], 500, 'middle') for x, t in ((470, 'Devices'), (660, 'Edge sites'), (850, 'Cloud')))
    svg('research', 960, 374, c, b, *RT)
    b = lines(24, 58, ['Where should', 'a service run?'], 34, c['ink'], 1.12, w=700) + lines(24, 130, ['Many edge sites and a cloud could', 'all host it. My PhD was about choosing.'], 17, c['sub'], 1.42)
    b += net([(x, 440) for x in (110, 170, 230, 290, 350)], [(x, 326) for x in (140, 200, 260, 320)], (230, 212), True) + ''.join(text(22, y, t, 15, c['sub'], 500) for y, t in ((217, 'Cloud'), (331, 'Edge'), (445, 'Devices')))
    svg('research-phone', 390, 480, c, b, *RT)
if __name__ == '__main__':
    import json
    d = json.loads((OUT / 'scheduler-sample.json').read_text()); BURSTS += d['bursts']; SLICE1 += [(p, 1) for p in d['slice_1']]
    for c in T.values():
        hero(c); research(c)
        for k in CARD: card(k, c)
