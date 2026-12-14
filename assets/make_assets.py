#!/usr/bin/env python3
"""Generates the three animated SVG graphics of the README (standard library only), in a power grid style.
Run:  python3 make_assets.py   ->  banner.svg, hundred-rounds.svg, safe-parser.svg"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
MONO = "Consolas,'SFMono-Regular','Courier New',monospace"
SANS = "'Segoe UI','Helvetica Neue',Arial,sans-serif"
INK, YEL, CYA, RED, GRN, CARD, DIM, STEEL = '#eaf6ff', '#ffd23f', '#38e1ff', '#ff5470', '#6bff9e', '#0f1c2e', '#5d7a99', '#9db4cc'

STYLE = '''<style>
@keyframes pulse{0%,100%{opacity:.3}50%{opacity:1}}
@keyframes flow{to{stroke-dashoffset:-56}}
@keyframes wave{to{transform:translateX(-120px)}}
@keyframes fill{0%{opacity:0}100%{opacity:1}}
@keyframes arc{0%,100%{opacity:0}45%,55%{opacity:1}}
.pulse{animation:pulse 1.6s ease-in-out infinite}
.flow{stroke-dasharray:10 8;animation:flow 1.4s linear infinite}
.wave{animation:wave 3s linear infinite}
.arc{animation:arc 2.4s ease-in-out infinite}
</style>'''

def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def text(x, y, s, size=14, fill=INK, weight='normal', anchor='start', family=MONO, spacing=0):
    sp = ' letter-spacing="%s"' % spacing if spacing else ''
    return '<text x="%.1f" y="%.1f" font-family="%s" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s"%s>%s</text>' % (x, y, family, size, weight, fill, anchor, sp, esc(s))
def box(x, y, w, h, stroke=DIM, fill=CARD, r=10, sw=2, extra=''):
    return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%d" fill="%s" stroke="%s" stroke-width="%s"%s/>' % (x, y, w, h, r, fill, stroke, sw, extra)
def pill(x, y, w, h, label, fill, tc='#07111f', size=12):
    return '<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="%s"/>' % (x, y, w, h, h // 2, fill) + text(x + w / 2, y + h / 2 + size * 0.35, label, size, tc, 'bold', 'middle')
def defs():
    return ('<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#07111f"/><stop offset="1" stop-color="#0b2236"/></linearGradient>'
            '<pattern id="grid" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30 0H0V30" fill="none" stroke="#1b3550" stroke-width="1" opacity=".55"/></pattern>'
            '<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#ffd23f"/></marker>'
            '<filter id="blur"><feGaussianBlur stdDeviation="6"/></filter></defs>')
def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img">\n%s\n%s\n'
            '<rect width="%d" height="%d" rx="18" fill="url(#bg)"/><rect width="%d" height="%d" rx="18" fill="url(#grid)"/>\n%s\n</svg>\n') % (w, h, w, h, STYLE, defs(), w, h, w, h, body)
def arrow(x1, y1, x2, y2, col=YEL):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="3" class="flow" marker-end="url(#arr)"/>' % (x1, y1, x2, y2, col)

def pylon(x, y, s=1.0, col=STEEL):
    return ('<g transform="translate(%d,%d) scale(%.2f)" stroke="%s" stroke-width="3" fill="none" stroke-linejoin="round">'
            '<path d="M0,0 L-22,120 M0,0 L22,120 M-12,60 L12,60 M-17,92 L17,92 M-12,60 L17,92 M12,60 L-17,92"/>'
            '<path d="M-44,26 L44,26 M-34,50 L34,50"/></g>') % (x, y, s, col)

def banner():
    W, H = 1200, 440
    b = []
    # sine wave of the grid (50 Hz look), a long path that slides left
    pts = ' '.join('%d,%d' % (x, 330 + (30 if int(x / 30) % 2 == 0 else -30) * 0) for x in range(0, 1))
    path = 'M0,330 ' + ' '.join('Q%d,%d %d,330' % (x + 30, 330 + (-46 if (x // 60) % 2 == 0 else 46), x + 60) for x in range(0, 1560, 60))
    b.append('<g clip-path="url(#clipw)"><g class="wave"><path d="%s" fill="none" stroke="%s" stroke-width="3.5" opacity=".9"/></g></g>' % (path, CYA))
    b.append('<clipPath id="clipw"><rect x="0" y="270" width="1200" height="120"/></clipPath>')
    # pylons and power lines
    for i, x in enumerate((690, 860, 1030, 1160)):
        b.append(pylon(x, 90 + i * 6, 1.0, STEEL))
    b.append('<path d="M646,116 Q775,176 904,116 Q1030,176 1074,116" fill="none" stroke="%s" stroke-width="2.5" opacity=".8"/>' % STEEL)
    b.append('<path d="M646,142 Q775,202 904,142 Q1030,202 1074,142" fill="none" stroke="%s" stroke-width="2.5" opacity=".8"/>' % STEEL)
    b.append('<circle cx="775" cy="176" r="8" fill="%s" class="pulse"/>' % YEL)
    b.append('<circle cx="775" cy="176" r="22" fill="%s" opacity=".35" filter="url(#blur)" class="pulse"/>' % YEL)
    b.append('<path d="M760,150 L772,180 L762,180 L778,214" fill="none" stroke="%s" stroke-width="4" stroke-linejoin="round" class="arc"/>' % RED)
    b.append(text(58, 96, 'STROMNETZ', 70, YEL, '800', 'start', SANS, 4))
    b.append(text(58, 152, 'BALANCE', 70, CYA, '800', 'start', SANS, 4))
    b.append(text(60, 200, 'A load balancing terminal that asks for 100 sums in a row,', 18, '#c3d6e8', 'normal', 'start', SANS))
    b.append(text(60, 226, 'each with a timeout too short for a human.', 18, '#c3d6e8', 'normal', 'start', SANS))
    x = 60
    for lab, col, w in (('MISC', YEL, 70), ('100 POINTS', CYA, 124), ('SOCKET BOT', GRN, 124)):
        b.append(pill(x, 258, w, 30, lab, col)); x += w + 10
    b.append(text(60, 400, 'exploitcartel', 14, '#46627f', 'bold'))
    return svg(W, H, '\n'.join(b))

def hundred_rounds():
    W, H = 1100, 500
    b = [text(40, 52, 'ONE HUMAN, ONE MACHINE, 100 ROUNDS', 24, INK, '800', 'start', SANS, 3),
         text(40, 80, 'each round: read the line, calculate, answer before the timeout, or the grid is overloaded', 14.5, DIM, 'normal', 'start', SANS)]
    # two lanes of 100 cells (10 columns x 10 rows scaled to 50 per row x 2)
    def lane(y, label, col, cells, fail_at=None):
        o = [text(40, y - 12, label, 14.5, col, 'bold')]
        cw = 9.6
        for i in range(100):
            x = 40 + i * (cw + .4 if False else 10.0)
            if fail_at is not None and i >= fail_at:
                fill, op = '#16283d', 1
            else:
                fill, op = col, 1
            delay = i * 0.03 if fail_at is None else i * 0.5
            if fail_at is not None and i == fail_at:
                o.append('<rect x="%.1f" y="%d" width="9" height="32" rx="2" fill="%s" class="pulse"/>' % (x, y, RED))
            elif fail_at is not None and i > fail_at:
                o.append('<rect x="%.1f" y="%d" width="9" height="32" rx="2" fill="#16283d"/>' % (x, y))
            elif fail_at is not None:
                o.append('<rect x="%.1f" y="%d" width="9" height="32" rx="2" fill="%s" opacity=".55"/>' % (x, y, col))
            else:
                o.append('<rect x="%.1f" y="%d" width="9" height="32" rx="2" fill="%s"/>' % (x, y, col))
        return '\n'.join(o)
    b.append(lane(140, 'solve.py: 100 of 100 rounds in about 0.3 seconds on a local server', GRN, 100))
    b.append(lane(232, 'by hand: the first round times out (the timeout is 1.5 s in my local copy)', YEL, 100, 0))
    b.append(text(40, 300, 'round 1', 12, STEEL, 'bold')); b.append(text(1040, 300, 'round 100', 12, STEEL, 'bold', 'end'))
    b.append(box(40, 330, 480, 130, CYA, CARD, 12, 2.5))
    b.append(text(60, 360, 'what every round looks like', 14, CYA, 'bold'))
    b.append(text(60, 388, 'Round 99/100: (505 * 574) + 421 - 771 = ?', 14, INK, 'bold'))
    b.append(text(60, 414, '505 * 574 = 289870   + 421 = 290291   - 771 = 289520', 12.5, '#c3d6e8'))
    b.append(text(60, 440, 'answer sent: 289520', 14, GRN, 'bold'))
    b.append(box(560, 330, 500, 130, YEL, CARD, 12, 2.5))
    b.append(text(580, 360, 'the shape never changes', 14, YEL, 'bold'))
    b.append(text(580, 388, '( a * b ) + c - d  =  ?', 20, INK, 'bold'))
    b.append(text(580, 416, 'only integers, only + - * and one bracket', 12.5, '#c3d6e8'))
    b.append(text(580, 440, 'so a tiny parser is enough', 12.5, GRN, 'bold'))
    return svg(W, H, '\n'.join(b))

def safe_parser():
    W, H = 1100, 440
    b = [text(40, 52, 'EVAL IS NOT NEEDED', 24, INK, '800', 'start', SANS, 3),
         text(40, 80, 'the text comes from the server, so it is data: parse it, do not execute it', 14.5, DIM, 'normal', 'start', SANS)]
    # left: ast path, right: eval path
    b.append(box(40, 112, 500, 250, GRN, CARD, 14, 2.5))
    b.append(text(60, 144, 'solve.py: ast with an allow-list', 15, GRN, 'bold'))
    steps = [('ast.parse(expr, mode="eval")', STEEL), ('Constant int  ->  the number', STEEL), ('BinOp with Add, Sub or Mult  ->  recurse', STEEL), ('anything else  ->  ValueError', RED)]
    for i, (t, col) in enumerate(steps):
        y = 168 + i * 44
        b.append(box(60, y, 460, 34, col, '#0a1626', 8, 2)); b.append(text(76, y + 22, t, 13, INK, 'bold'))
    b.append(text(60, 352, 'a hostile line cannot run code', 13, GRN, 'bold'))
    b.append(box(560, 112, 500, 250, RED, CARD, 14, 2.5))
    b.append(text(580, 144, 'the shortcut: eval(expr)', 15, RED, 'bold'))
    b.append(text(580, 178, 'eval("(431 * 254) + 414 - 676")', 13, INK, 'bold'))
    b.append(text(580, 204, '-> works, and it is short', 12.5, '#c3d6e8'))
    b.append(text(580, 244, 'eval("__import__(\'os\').system(...)")', 13, INK, 'bold'))
    b.append(text(580, 270, '-> the server could run code on your machine', 12.5, RED, 'bold'))
    b.append(text(580, 352, 'a challenge server is not trusted', 13, RED, 'bold'))
    b.append('<path d="M290,362 L290,398" stroke="%s" stroke-width="3" class="flow"/>' % GRN)
    b.append(text(540, 410, 'same answers, none of the risk', 16, GRN, 'bold', 'middle'))
    return svg(W, H, '\n'.join(b))

if __name__ == '__main__':
    for n, f in (('banner.svg', banner), ('hundred-rounds.svg', hundred_rounds), ('safe-parser.svg', safe_parser)):
        open(os.path.join(HERE, n), 'w', encoding='utf-8').write(f()); print('wrote', n)
