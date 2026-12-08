# -*- coding: utf-8 -*-
"""deck.json -> 포트폴리오 HTML. 도식은 데이터로 그린다(개수·숫자가 바뀌면 박스·막대·행이 따라 바뀜).

    python scripts/build.py deck.json out.html

페이지 머리·CSS는 실제 포트폴리오와 같다(assets/head.html). 본문은 1044x570 SVG 한 장에
rows/cols 격자로 패널을 배치하고, 패널마다 도식(type)을 하나 그린다. 도식 목록은 DRAW 참고.
"""
import html, json, math, os, re, sys

for _s in (sys.stdout, sys.stderr):  # 윈도 파이프에서도 한글이 깨지지 않게
    try:
        _s.reconfigure(encoding='utf-8')
    except Exception:
        pass

ACC, A2, INK, GR, BODY = '#1e40af', '#9bb6df', '#16202c', '#8a93a0', '#48515e'
SOFT, TINT, LINE, PALE = '#dfe7f5', '#f6f8fb', '#c9cdd4', '#e9eef6'
W, H = 1044, 570
HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- text
def tw(t, s):
    """대략적인 글자 폭(Pretendard)."""
    t = re.sub(r'\*\*', '', str(t))
    n = 0.0
    for ch in t:
        if ch == ' ':
            n += 0.27
        elif ord(ch) > 0x2E80:
            n += 0.93
        elif ch in '.,:;!|·()[]\'"':
            n += 0.33
        elif ch.isupper() or ch in '%@#&MW':
            n += 0.66
        else:
            n += 0.56
    return n * s


def esc(t):
    t = html.escape(str(t), quote=False)
    return re.sub(r'\*\*(.+?)\*\*', r'<tspan fill="%s" font-weight="800">\1</tspan>' % ACC, t)


def wrap(t, maxw, s):
    words, lines, cur = str(t).split(' '), [], ''
    for wd in words:
        cand = (cur + ' ' + wd).strip()
        if tw(cand, s) <= maxw or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = wd
        while tw(cur, s) > maxw and len(cur) > 1:  # 한 단어가 너무 길면 자름
            k = len(cur)
            while k > 1 and tw(cur[:k], s) > maxw:
                k -= 1
            lines.append(cur[:k])
            cur = cur[k:]
    if cur:
        lines.append(cur)
    return lines


SQUEEZED = []  # 칸이 좁아 글자가 많이 줄어든 곳(페이지마다 경고)


class Svg:
    def __init__(s):
        s.o = []

    def add(s, x):
        s.o.append(x)

    def rect(s, x, y, w, h, fill='#fff', stroke=None, sw=1, rx=0, dash=None, op=None):
        st = ' stroke="%s" stroke-width="%s"' % (stroke, sw) if stroke else ''
        st += ' stroke-dasharray="%s"' % dash if dash else ''
        st += ' fill-opacity="%s"' % op if op is not None else ''
        s.add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s"%s/>' % (x, y, max(w, 0), max(h, 0), rx, fill, st))

    def line(s, x1, y1, x2, y2, c=LINE, sw=1, dash=None):
        d = ' stroke-dasharray="%s"' % dash if dash else ''
        s.add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s/>' % (x1, y1, x2, y2, c, sw, d))

    def circle(s, cx, cy, r, fill, stroke=None, sw=2):
        st = ' stroke="%s" stroke-width="%s"' % (stroke, sw) if stroke else ''
        s.add('<circle cx="%.1f" cy="%.1f" r="%s" fill="%s"%s/>' % (cx, cy, r, fill, st))

    def poly(s, pts, fill):
        s.add('<polygon points="%s" fill="%s"/>' % (' '.join('%.1f,%.1f' % p for p in pts), fill))

    def text(s, x, y, t, sz=11, w=700, c=INK, a='start', maxw=None):
        if maxw:  # 한 줄에 안 들어가면 글자를 줄임
            sz0 = sz
            while sz > 7.5 and tw(t, sz) > maxw:
                sz -= 0.3
            if sz < sz0 * 0.8 or tw(t, sz) > maxw * 1.05:
                SQUEEZED.append(str(t)[:24])
        s.add('<text x="%.1f" y="%.1f" text-anchor="%s" font-size="%.1f" font-weight="%s" fill="%s">%s</text>' % (x, y, a, sz, w, c, esc(t)))

    def para(s, x, y, t, maxw, sz=10, w=600, c=BODY, a='start', lines=2, lh=1.38):
        """줄바꿈 글. 줄 수가 넘치면 글자를 줄인다. 쓴 높이를 돌려줌."""
        while True:
            ls = wrap(t, maxw, sz)
            if len(ls) <= lines or sz <= 7.6:
                break
            sz -= 0.3
        for i, l in enumerate(ls[:lines]):
            s.text(x, y + i * sz * lh, l, sz, w, c, a)
        return len(ls[:lines]) * sz * lh

    def arrow(s, x1, y1, x2, y2, c=A2, sw=1.8):
        s.line(x1, y1, x2, y2, c, sw)
        ang = math.atan2(y2 - y1, x2 - x1)
        p = [(x2, y2), (x2 - 8 * math.cos(ang - .45), y2 - 8 * math.sin(ang - .45)), (x2 - 8 * math.cos(ang + .45), y2 - 8 * math.sin(ang + .45))]
        s.poly(p, c)


def vcenter_lines(s, cx, cy, t, maxw, sz, w, c, lines=2):
    """가운데 정렬 여러 줄."""
    ls = wrap(t, maxw, sz)
    while len(ls) > lines and sz > 7.6:
        sz -= 0.3
        ls = wrap(t, maxw, sz)
    ls = ls[:lines]
    y0 = cy - (len(ls) - 1) * sz * 1.3 / 2 + sz * 0.35
    for i, l in enumerate(ls):
        s.text(cx, y0 + i * sz * 1.3, l, sz, w, c, 'middle')


# ---------------------------------------------------------------- diagrams
# 모든 도식: f(svg, x, y, w, h, d)  d = 패널 데이터(dict)

def d_timeline(s, x, y, w, h, d):
    """세로 단계 타임라인: items [{title, when, desc, tag}]"""
    it = d['items']
    n = len(it)
    g = 8
    rh = min(74, (h - g * (n - 1)) / n)
    cx = x + 22
    s.line(cx, y + rh / 2, cx, y + (n - 1) * (rh + g) + rh / 2, '#c9d3e3', 2)
    x0, w0 = x + 46, w - 46
    nw = min(150, w0 * 0.24)
    tg = min(140, w0 * 0.27) if any(i.get('tag') for i in it) else 0
    for k, i in enumerate(it):
        yy = y + k * (rh + g)
        s.circle(cx, yy + rh / 2, min(15, rh / 2 - 2), ACC)
        s.text(cx, yy + rh / 2 + 4, '%02d' % (k + 1), 10.5, 800, '#fff', 'middle')
        s.rect(x0, yy, w0, rh, '#fff', LINE)
        if i.get('when'):
            s.text(x0 + 14, yy + rh / 2 - 3, i['title'], 12.5, 800, INK, maxw=nw - 20)
            s.text(x0 + 14, yy + rh / 2 + 14, i['when'], 9.6, 700, GR, maxw=nw - 20)
        else:
            s.text(x0 + 14, yy + rh / 2 + 4.5, i['title'], 12.5, 800, INK, maxw=nw - 20)
        s.line(x0 + nw, yy + 10, x0 + nw, yy + rh - 10, '#e3e6ea')
        dw = w0 - nw - tg - 28
        ls = wrap(i.get('desc', ''), dw, 10.4)
        s.para(x0 + nw + 14, yy + rh / 2 + 4 - (min(len(ls), 2) - 1) * 7, i.get('desc', ''), dw, 10.4, 600, INK, lines=2)
        if tg:
            s.rect(x0 + w0 - tg - 10, yy + 9, tg, rh - 18, PALE)
            vcenter_lines(s, x0 + w0 - tg / 2 - 10, yy + rh / 2, i.get('tag', ''), tg - 12, 10.4, 800, ACC)


def d_kpis(s, x, y, w, h, d):
    """성과 숫자판: items [[값, 이름]], cols, board '진한 머리 제목'"""
    it = d['items']
    cols = d.get('cols', min(3, len(it)))
    rows = math.ceil(len(it) / cols)
    s.rect(x, y, w, h, '#fff', INK, 1.4)
    top = y
    if d.get('board'):
        s.rect(x, y, w, 26, INK)
        s.text(x + w / 2, y + 18, d['board'], 11.5, 800, '#fff', 'middle')
        top = y + 26
    cw, ch = w / cols, (y + h - top) / rows
    for k, (v, l) in enumerate(it):
        r, c = divmod(k, cols)
        cx, yy = x + c * cw + cw / 2, top + r * ch
        if c:
            s.line(x + c * cw, yy + 8, x + c * cw, yy + ch - 8, '#e3e6ea')
        if r:
            s.line(x + c * cw + 8, yy, x + (c + 1) * cw - 8, yy, '#e3e6ea')
        vs = min(22, ch * 0.34)
        s.text(cx, yy + ch / 2 + vs * 0.2, v, vs, 800, ACC, 'middle', maxw=cw - 14)
        s.text(cx, yy + ch / 2 + vs * 0.2 + 17, l, 9.8, 700, BODY, 'middle', maxw=cw - 10)


def d_chevrons(s, x, y, w, h, d):
    """화살표 연결 체인: items [[이름, 설명]]"""
    it = d['items']
    n = len(it)
    hh = min(h, 64)
    cw = w / n
    for k, (a, b) in enumerate(it):
        xx = x + k * cw
        pts = [(xx, y), (xx + cw - 14, y), (xx + cw, y + hh / 2), (xx + cw - 14, y + hh), (xx, y + hh), (xx if k == 0 else xx + 14, y + hh / 2)]
        s.poly(pts, SOFT)
        s.text(xx + cw / 2 + 4, y + hh / 2 - 2, a, 12.5, 800, ACC, 'middle', maxw=cw - 30)
        s.text(xx + cw / 2 + 4, y + hh / 2 + 16, b, 10, 700, INK, 'middle', maxw=cw - 30)


def d_barcards(s, x, y, w, h, d):
    """전후 막대 카드: items [{title, before, after, bl, al, delta, note}], labels [전, 후]"""
    it = d['items']
    n = len(it)
    g = 14
    cw = (w - g * (n - 1)) / n
    lb = d.get('labels', ['개편 전', '개편 후'])
    for k, i in enumerate(it):
        xx = x + k * (cw + g)
        s.rect(xx, y, cw, h, '#fff', '#dde1e8', 1, 10)
        s.text(xx + 14, y + 24, i['title'], 11.5, 800, INK, maxw=cw * 0.5)
        s.text(xx + cw - 14, y + 26, i.get('delta', ''), 16, 800, ACC, 'end', maxw=cw * 0.45)
        note = i.get('note')
        base = y + h - (64 if note else 30)
        top = y + 58
        mx = max(i['before'], i['after']) or 1
        bw = min(40, cw * 0.18)
        for j, (v, lab, col) in enumerate([(i['before'], i.get('bl', ''), '#c9cdd4'), (i['after'], i.get('al', ''), ACC)]):
            bx = xx + cw * (0.33 if j == 0 else 0.62) - bw / 2
            bh = max(4, (base - top) * v / mx)
            s.rect(bx, base - bh, bw, bh, col)
            if j == 0:
                s.text(bx + bw / 2, base - bh - 6, lab, 9.6, 700, GR, 'middle')
            else:
                s.text(bx + bw / 2, base - bh + 15, lab, 9.6, 800, '#fff', 'middle') if bh > 22 else s.text(bx + bw / 2, base - bh - 6, lab, 9.6, 800, ACC, 'middle')
            s.text(bx + bw / 2, base + 15, lb[j], 9.2, 700 if j == 0 else 800, GR if j == 0 else ACC, 'middle')
        s.line(xx + 16, base, xx + cw - 16, base, '#c9cdd4')
        if note:
            s.rect(xx + 10, y + h - 38, cw - 20, 28, TINT, rx=4)
            s.text(xx + cw / 2, y + h - 20, note, 9.4, 700, INK, 'middle', maxw=cw - 30)


def d_vbars(s, x, y, w, h, d):
    """전후 막대(카드 없이 칸 안): items [{title, before, after, bl, al, delta}] 세로로 쌓음"""
    it = d['items']
    n = len(it)
    g = 10
    rh = (h - g * (n - 1)) / n
    for k, i in enumerate(it):
        yy = y + k * (rh + g)
        s.rect(x, yy, w, rh, TINT)
        s.text(x + 12, yy + 22, i['title'], 11.5, 800, INK, maxw=w * 0.55)
        s.text(x + w - 12, yy + 24, i.get('delta', ''), 15, 800, ACC, 'end')
        mx = max(i['before'], i['after']) or 1
        bwmax = w - 60
        for j, (v, lab, col) in enumerate([(i['before'], i.get('bl', ''), '#c9cdd4'), (i['after'], i.get('al', ''), ACC)]):
            by = yy + rh * (0.48 if j == 0 else 0.72)
            s.text(x + 12, by + 4, '전' if j == 0 else '후', 9.4, 700, GR)
            bl = max(10, bwmax * v / mx)
            s.rect(x + 34, by - 7, bl, 13, col)
            s.text(x + 40 + bl, by + 4, lab, 9.6, 800, ACC if j else GR)


def d_compare(s, x, y, w, h, d):
    """기존 -> 개편 후: rows [[항목, 기존, 개편]], heads"""
    rows = d['rows']
    hd = d.get('heads', ['기존', '개편 후'])
    n = len(rows)
    bw = (w - 34) / 2.3
    ax = x + bw + 8
    s.text(x + bw / 2, y + 12, hd[0], 10, 700, GR, 'middle')
    s.text(x + w - (w - bw - 34) / 2, y + 12, hd[1], 10, 800, INK, 'middle')
    top = y + 26
    rh = min(66, (y + h - top) / n)
    for k, (lab, a, b) in enumerate(rows):
        yy = top + k * rh
        s.text(x, yy + 10, lab, 9.4, 600, GR)
        bh = rh - 22
        s.rect(x, yy + 16, bw, bh, TINT, '#d5dae2')
        vcenter_lines(s, x + bw / 2, yy + 16 + bh / 2, a, bw - 14, 10.2, 600, INK)
        s.poly([(ax + 4, yy + 16 + bh / 2 - 7), (ax + 16, yy + 16 + bh / 2), (ax + 4, yy + 16 + bh / 2 + 7)], A2)
        bx = ax + 26
        s.rect(bx, yy + 16, x + w - bx, bh, '#fff', ACC, 1.4)
        vcenter_lines(s, bx + (x + w - bx) / 2, yy + 16 + bh / 2, b, x + w - bx - 14, 10.4, 800, ACC)


def d_cycle(s, x, y, w, h, d):
    """운영 사이클: items [[시점, 이름, 설명]], on [인덱스], band '문구', range [i, j], result '성과 문구'"""
    it = d['items']
    n = len(it)
    x0, x1 = x + 30, x + w - 30
    step = (x1 - x0) / max(n - 1, 1)
    ly = y + (34 if d.get('band') else 16)
    s.line(x0, ly, x1, ly, '#c9d3e3', 4)
    on = set(d.get('on', []))
    if d.get('range'):
        i, j = d['range']
        s.line(x0 + i * step, ly, x0 + j * step, ly, ACC, 4)
        if d.get('band'):
            s.text(x0 + (i + j) / 2 * step, ly - 14, d['band'], 9.8, 800, ACC, 'middle')
    for k, (a, b, c) in enumerate(it):
        cx = x0 + k * step
        s.circle(cx, ly, 8, ACC if k in on else '#fff', ACC if k in on else A2, 2.4)
        s.text(cx, ly + 34, a, 10, 800, ACC, 'middle', maxw=step - 6)
        s.text(cx, ly + 53, b, 12, 800, INK, 'middle', maxw=step - 6)
        s.text(cx, ly + 71, c, 9.6, 600, BODY, 'middle', maxw=step - 4)
    if d.get('result'):
        ry = y + h - 24
        s.rect(x, ry, w, 24, '#eef2f8')
        s.text(x + 12, ry + 16, d.get('result_label', '성과'), 10.5, 800, ACC)
        s.text(x + 50, ry + 16, d['result'], 10.5, 700, INK, maxw=w - 60)


def _sym(s, cx, cy, v):
    if v == '●':
        s.circle(cx, cy, 6.5, ACC)
    elif v == '◐':
        s.circle(cx, cy, 6.5, '#fff', ACC, 1.6)
        s.add('<path d="M%.1f %.1f A6.5 6.5 0 0 1 %.1f %.1f Z" fill="%s"/>' % (cx, cy - 6.5, cx, cy + 6.5, ACC))
    elif v == '○':
        s.circle(cx, cy, 6.5, '#fff', ACC, 1.6)
    elif v in ('-', '–'):
        s.text(cx, cy + 4, '–', 11, 600, GR, 'middle')
    else:
        return False
    return True


def d_table(s, x, y, w, h, d):
    """표: head [..], rows [[..]], widths [비율], align ['l','c','r'], em [강조 열]"""
    head, rows = d['head'], d['rows']
    nc = len(head)
    ws = d.get('widths') or [2] + [1] * (nc - 1)
    tot = float(sum(ws))
    cws = [w * v / tot for v in ws]
    al = d.get('align') or ['l'] + ['c'] * (nc - 1)
    em = set(d.get('em', []))
    hh = 26
    rh = min(46, (h - hh) / max(len(rows), 1))
    s.rect(x, y, w, hh, INK)
    cx = x
    for j, t in enumerate(head):
        a = {'l': 'start', 'c': 'middle', 'r': 'end'}[al[j]]
        tx = cx + (10 if al[j] == 'l' else cws[j] / 2 if al[j] == 'c' else cws[j] - 10)
        s.text(tx, y + 17, t, 10, 700, '#fff', a, maxw=cws[j] - 12)
        cx += cws[j]
    for r, row in enumerate(rows):
        yy = y + hh + r * rh
        if r % 2:
            s.rect(x, yy, w, rh, TINT)
        s.line(x, yy + rh, x + w, yy + rh, '#e3e6ea')
        cx = x
        for j, v in enumerate(row):
            cy = yy + rh / 2
            if not _sym(s, cx + cws[j] / 2, cy, v):
                a = {'l': 'start', 'c': 'middle', 'r': 'end'}[al[j]]
                tx = cx + (10 if al[j] == 'l' else cws[j] / 2 if al[j] == 'c' else cws[j] - 10)
                strong = j == 0 or j in em
                s.text(tx, cy + 4, v, 10.6 if j in em else 10.2, 800 if strong else 600, ACC if j in em else INK, a, maxw=cws[j] - 14)
            cx += cws[j]


def d_process(s, x, y, w, h, d):
    """가로 단계 상자: items [[제목, 설명]]"""
    it = d['items']
    n = len(it)
    g = 18
    bw = (w - g * (n - 1)) / n
    bh = min(h, 60)
    for k, (a, b) in enumerate(it):
        xx = x + k * (bw + g)
        s.rect(xx, y, bw, bh, '#fff', ACC, 1.4)
        s.rect(xx, y, 30, bh, ACC)
        s.text(xx + 15, y + bh / 2 + 4, '%02d' % (k + 1), 10.5, 800, '#fff', 'middle')
        s.text(xx + 40, y + bh / 2 - 3, a, 11.5, 800, INK, maxw=bw - 48)
        s.text(xx + 40, y + bh / 2 + 14, b, 9.4, 600, BODY, maxw=bw - 48)
        if k < n - 1:
            s.poly([(xx + bw + 4, y + bh / 2 - 6), (xx + bw + 13, y + bh / 2), (xx + bw + 4, y + bh / 2 + 6)], INK)


def d_cards(s, x, y, w, h, d):
    """칸 카드: items [{title, lines[], tag, foot [값, 이름]}], phase=true 면 머리가 파란 화살표. foot은 카드 아래 결과 숫자"""
    it = d['items']
    n = len(it)
    g = 12
    cw = (w - g * (n - 1)) / n
    for k, i in enumerate(it):
        xx = x + k * (cw + g)
        if d.get('phase'):
            pts = [(xx, y), (xx + cw - 6, y), (xx + cw + 8, y + 15), (xx + cw - 6, y + 30), (xx, y + 30)]
            s.poly(pts, ACC)
            s.text(xx + 12, y + 20, i['title'], 11.5, 800, '#fff', maxw=cw - 24)
            yy = y + 52
        else:
            s.rect(xx, y, cw, h, TINT, rx=6)
            s.text(xx + 14, y + 26, i['title'], 12, 800, INK, maxw=cw - 28)
            if i.get('tag'):
                s.text(xx + cw - 12, y + 26, i['tag'], 9.2, 800, ACC, 'end')
            yy = y + 50
        ls = i.get('lines', [])
        bot = y + h - (54 if i.get('foot') else 0)
        gap = min(48, max(6, (bot - yy - 10) / max(len(ls), 1) - 14)) if not d.get('phase') else 6
        if i.get('foot'):
            fv, fl = i['foot']
            s.line(xx + 14, bot, xx + cw - 14, bot, '#d5dae2')
            s.text(xx + 14, bot + 34, fv, 20, 800, ACC, maxw=cw * 0.5)
            s.text(xx + cw - 14, bot + 32, fl, 9.6, 700, BODY, 'end', maxw=cw * 0.45)
        if d.get('phase'):  # 단계 카드: 항목마다 상자, 칸 높이를 고르게 나눠 채움
            yy = y + 40
            bh = min(58, (y + h - yy - 6 * (len(ls) - 1)) / max(len(ls), 1))
            for l in ls:
                name, _, desc = l.partition(': ')
                s.rect(xx, yy, cw, bh, TINT, '#e3e6ea')
                if desc:
                    s.text(xx + 12, yy + bh / 2 - 3, name, 10.6, 800, INK, maxw=cw - 20)
                    s.text(xx + 12, yy + bh / 2 + 13, desc, 9.4, 600, BODY, maxw=cw - 20)
                else:
                    vcenter_lines(s, xx + cw / 2, yy + bh / 2, l, cw - 20, 10, 700, INK)
                yy += bh + 6
            continue
        for l in ls:
            used = s.para(xx + 14, yy, '- ' + l, cw - 26, 10, 600, INK, lines=2)
            yy += used + gap


def d_org(s, x, y, w, h, d):
    """조직도: root '이름', children [{name, sub, items[], hl}]"""
    ch = d['children']
    n = len(ch)
    rw = min(200, w * 0.4)
    s.rect(x + w / 2 - rw / 2, y, rw, 36, d.get('root_fill', INK))
    s.text(x + w / 2, y + 23, d['root'], 12.5, 800, '#fff', 'middle', maxw=rw - 16)
    g = 14
    cw = (w - g * (n - 1)) / n
    mi = max(len(c.get('items', [])) for c in ch)
    by = y + min(120, max(76, (h - 50 - mi * 18) * 0.45))
    s.line(x + w / 2, y + 36, x + w / 2, by - 20, '#5d6672', 1.4)
    if n > 1:
        s.line(x + cw / 2, by - 20, x + w - cw / 2, by - 20, '#5d6672', 1.4)
    for k, c in enumerate(ch):
        xx = x + k * (cw + g)
        s.line(xx + cw / 2, by - 20, xx + cw / 2, by, '#5d6672', 1.4)
        hl = c.get('hl')
        s.rect(xx, by, cw, 50, SOFT if hl else '#eef1f6', ACC if hl else None, 1.6)
        s.text(xx + cw / 2, by + 22, c['name'], 12.5, 800, ACC if hl else INK, 'middle', maxw=cw - 12)
        s.text(xx + cw / 2, by + 39, c.get('sub', ''), 9.4, 600, BODY, 'middle', maxw=cw - 12)
        yy = by + 70
        for l in c.get('items', []):
            if yy > y + h - 8:
                break
            s.text(xx + 6, yy, '- ' + l, 9.8, 600, INK, maxw=cw - 10)
            yy += 18


def d_swimlane(s, x, y, w, h, d):
    """주체 x 단계: actors [..], steps [[이름, 설명]], items [{a, s, title, sub}] 순서대로 화살표"""
    ac, st, it = d['actors'], d['steps'], d['items']
    lw = 96
    cw = (w - lw) / len(st)
    hh = 34
    rh = (h - hh) / len(ac)
    s.rect(x, y, lw, hh, INK)
    s.text(x + lw / 2, y + 21, d.get('corner', '주체'), 10.5, 800, '#fff', 'middle')
    for j, (a, b) in enumerate(st):
        xx = x + lw + j * cw
        s.rect(xx + 1, y, cw - 1, hh, ACC)
        s.text(xx + cw / 2, y + 15, a, 10.5, 800, '#fff', 'middle', maxw=cw - 8)
        s.text(xx + cw / 2, y + 28, b, 8.8, 600, '#dbe4f5', 'middle', maxw=cw - 8)
    for r, a in enumerate(ac):
        yy = y + hh + r * rh
        s.rect(x, yy + 1, lw, rh - 1, SOFT)
        s.text(x + lw / 2, yy + rh / 2 + 4, a, 10.5, 800, ACC, 'middle', maxw=lw - 8)
        if r % 2 == 0:
            s.rect(x + lw, yy + 1, w - lw, rh - 1, TINT)
    boxes = []
    bw, bh = min(cw * 0.86, 150), min(rh * 0.7, 38)
    for i in it:
        cx = x + lw + i['s'] * cw + cw / 2
        cy = y + hh + i['a'] * rh + rh / 2
        s.rect(cx - bw / 2, cy - bh / 2, bw, bh, '#fff', ACC, 1.2, 3)
        s.text(cx, cy - 1, i['title'], 10.2, 800, INK, 'middle', maxw=bw - 10)
        s.text(cx, cy + 12, i.get('sub', ''), 8.6, 600, BODY, 'middle', maxw=bw - 10)
        boxes.append((cx, cy))
    for (ax, ay), (bx, by) in zip(boxes, boxes[1:]):
        if abs(ax - bx) < 1:
            s.arrow(ax, ay + (bh / 2 if by > ay else -bh / 2), bx, by - (bh / 2 if by > ay else -bh / 2) - (2 if by > ay else -2), INK, 1.2)
        else:
            mx = (ax + bw / 2 + bx - bw / 2) / 2
            s.add('<polyline points="%.1f,%.1f %.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="%s" stroke-width="1.2"/>'
                  % (ax + bw / 2, ay, mx, ay, mx, by, bx - bw / 2 - 3, by, INK))
            s.poly([(bx - bw / 2 - 1, by), (bx - bw / 2 - 8, by - 4), (bx - bw / 2 - 8, by + 4)], INK)


def d_list(s, x, y, w, h, d):
    """이름표 목록: rows [[이름표, 내용]]"""
    rows = d['rows']
    n = len(rows)
    rh = min(46, h / n)
    cw = d.get('chip', 88)
    for k, (a, b) in enumerate(rows):
        yy = y + k * rh
        s.rect(x, yy + 3, cw, rh - 6, SOFT)
        s.text(x + cw / 2, yy + rh / 2 + 4, a, 10, 800, ACC, 'middle', maxw=cw - 8)
        s.rect(x + cw + 6, yy + 3, w - cw - 6, rh - 6, '#fff', '#e3e6ea')
        s.text(x + cw + 18, yy + rh / 2 + 4, b, 10.2, 600, INK, maxw=w - cw - 30)


def d_stats(s, x, y, w, h, d):
    """숫자 상자: items [[이름, 설명, 값]], cols"""
    it = d['items']
    cols = d.get('cols', 1)
    rows = math.ceil(len(it) / cols)
    g = 12
    cw, rh = (w - g * (cols - 1)) / cols, (h - g * (rows - 1)) / rows
    for k, (a, b, v) in enumerate(it):
        r, c = divmod(k, cols)
        xx, yy = x + c * (cw + g), y + r * (rh + g)
        s.rect(xx, yy, cw, rh, '#fff', ACC, 1.4, 8)
        vs = min(26, rh * 0.42)
        if cw < 230 and rh >= 70:  # 좁은 상자는 위 이름, 아래 값
            s.text(xx + 12, yy + 22, a, 10.6, 800, INK, maxw=cw - 20)
            s.text(xx + 12, yy + 37, b, 9, 600, BODY, maxw=cw - 20)
            s.text(xx + cw - 12, yy + rh - 12, v, min(vs, 22), 800, ACC, 'end', maxw=cw - 20)
            continue
        s.text(xx + cw - 14, yy + rh / 2 + vs * 0.36, v, vs, 800, ACC, 'end', maxw=cw * 0.5)
        s.text(xx + 14, yy + rh / 2 - 4, a, 11, 800, INK, maxw=cw * 0.48)
        s.text(xx + 14, yy + rh / 2 + 14, b, 9.2, 600, BODY, maxw=cw * 0.48)


def d_image(s, x, y, w, h, d):
    """스크린샷·사진: src(없으면 빈 자리), caption, ratio(가로/세로, 주면 그 비율로 높이를 잡음)"""
    ch = 18 if d.get('caption') else 0
    if d.get('src'):
        s.add('<image href="%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f" preserveAspectRatio="xMidYMid meet"/>' % (html.escape(d['src']), x, y, w, h - ch))
        s.rect(x, y, w, h - ch, 'none', '#dde1e8')
    else:
        s.rect(x, y, w, h - ch, '#eef1f6', '#c9d1dd', 1, dash='5 4')
        s.text(x + w / 2, y + (h - ch) / 2 + 4, d.get('placeholder', '스크린샷·사진 자리'), 11, 700, GR, 'middle')
    if ch:
        s.text(x, y + h - 4, d['caption'], 9.4, 600, GR, maxw=w)


def d_alloc(s, x, y, w, h, d):
    """배분 흐름(생키): source {name, sub}, groups [{name, sub, w}], outs [{name, sub, w}], links [[g, o, 값]], cols [머리 3개]"""
    gs, os_ = d['groups'], d['outs']
    top = y + (24 if d.get('cols') else 0)
    if d.get('cols'):
        for t, xx in zip(d['cols'], (x, x + w * 0.30, x + w * 0.68)):
            s.text(xx, y + 10, t, 9.6, 800, ACC)
    hh = y + h - top
    sw = w * 0.17
    s.rect(x, top, sw, hh, INK)
    vcenter_lines(s, x + sw / 2, top + hh / 2 - 12, d['source']['name'], sw - 12, 12.5, 800, '#fff')
    vcenter_lines(s, x + sw / 2, top + hh / 2 + 16, d['source'].get('sub', ''), sw - 10, 9, 600, '#c8ced8')

    def stack(items, gap):
        tot = sum(i['w'] for i in items)
        avail = hh - gap * (len(items) - 1)
        out, yy = [], top
        for i in items:
            hgt = avail * i['w'] / tot
            out.append((yy, hgt))
            yy += hgt + gap
        return out
    gx, ox = x + w * 0.30, x + w * 0.68
    gpos, opos = stack(gs, 6), stack(os_, 14)
    s.add('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s" fill-opacity="0.18"/>' % (x + sw, top, gx, top, gx, top + hh, x + sw, top + hh, ACC))
    links = d.get('links') or [[gi, min(gi, len(os_) - 1), gs[gi]['w']] for gi in range(len(gs))]
    gout = [p[0] for p in gpos]
    oin = [p[0] for p in opos]
    gtot = [sum(l[2] for l in links if l[0] == gi) or 1 for gi in range(len(gs))]
    otot = [sum(l[2] for l in links if l[1] == oi) or 1 for oi in range(len(os_))]
    for gi, oi, v in links:
        ga = gpos[gi][1] * v / gtot[gi]
        ob = opos[oi][1] * v / otot[oi]
        y1, y2 = gout[gi], oin[oi]
        mx = (gx + 12 + ox) / 2
        s.add('<path d="M%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f L%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f Z" fill="%s" fill-opacity="%s"/>'
              % (gx + 12, y1, mx, y1, mx, y2, ox, y2, ox, y2 + ob, mx, y2 + ob, mx, y1 + ga, gx + 12, y1 + ga, ACC, 0.10 + 0.12 * (oi == 0)))
        gout[gi] += ga
        oin[oi] += ob
    for k, (g, (yy, hg)) in enumerate(zip(gs, gpos)):
        s.rect(gx, yy, 12, hg, ACC if k == 0 else '#5b7fc7' if k == 1 else A2)
        s.text(gx + 20, yy + 16, g['name'], 10.6, 800, INK, maxw=w * 0.2)
        s.text(gx + 20, yy + 30, g.get('sub', ''), 9, 600, ACC if k == 0 else BODY, maxw=w * 0.2)
    for k, (o, (yy, hg)) in enumerate(zip(os_, opos)):
        s.rect(ox, yy, 12, hg, ACC if k == 0 else '#5b7fc7' if k == 1 else A2)
        s.text(ox + 20, yy + hg / 2 - 2, o['name'], 11, 800, INK, maxw=x + w - ox - 22)
        s.text(ox + 20, yy + hg / 2 + 13, o.get('sub', ''), 9, 600, BODY, maxw=x + w - ox - 22)


def d_quad(s, x, y, w, h, d):
    """2x2: cells [[제목, 설명]] 순서 왼위·오위·왼아래·오아래, hl 강조 칸 번호, x, y 축 이름"""
    ax = 26
    s.arrow(x + ax, y + h - 20, x + w, y + h - 20, INK, 1.4)
    s.arrow(x + ax, y + h - 20, x + ax, y, INK, 1.4)
    s.add('<text x="%.1f" y="%.1f" font-size="9.6" font-weight="700" fill="%s" text-anchor="middle" transform="rotate(-90 %.1f %.1f)">%s</text>'
          % (x + 12, y + (h - 20) / 2, INK, x + 12, y + (h - 20) / 2, esc(d.get('y', ''))))
    s.text(x + ax + (w - ax) / 2, y + h - 2, d.get('x', ''), 9.6, 700, INK, 'middle')
    cw, ch = (w - ax - 14) / 2, (h - 34) / 2
    hl = d.get('hl', 1)
    for k, (a, b) in enumerate(d['cells']):
        r, c = divmod(k, 2)
        xx, yy = x + ax + 8 + c * cw, y + 4 + r * ch
        on = k == hl
        s.rect(xx, yy, cw - 4, ch - 4, ACC if on else ('#eef2f8' if k in (0, 3) else TINT))
        s.text(xx + cw / 2 - 2, yy + ch / 2 - 10, a, 12.5, 800, '#fff' if on else (ACC if k == 0 else INK), 'middle', maxw=cw - 16)
        vcenter_lines(s, xx + cw / 2 - 2, yy + ch / 2 + 14, b, cw - 20, 9.4, 600, '#dbe4f5' if on else BODY)


def d_checks(s, x, y, w, h, d):
    """체크 항목: items [[제목, 설명]], cols"""
    it = d['items']
    cols = d.get('cols', 2)
    rows = math.ceil(len(it) / cols)
    g = 10
    cw, rh = (w - g * (cols - 1)) / cols, (h - g * (rows - 1)) / rows
    for k, (a, b) in enumerate(it):
        r, c = divmod(k, cols)
        xx, yy = x + c * (cw + g), y + r * (rh + g)
        s.rect(xx, yy, cw, rh, '#fff', '#dde1e8')
        s.circle(xx + 20, yy + rh / 2, 9, ACC)
        s.add('<path d="M%.1f %.1f l3.5 3.5 l6 -7" fill="none" stroke="#fff" stroke-width="2"/>' % (xx + 15.5, yy + rh / 2))
        s.text(xx + 38, yy + rh / 2 - 2, a, 11, 800, INK, maxw=cw - 46)
        s.text(xx + 38, yy + rh / 2 + 14, b, 9.2, 600, BODY, maxw=cw - 46)


def d_stairs(s, x, y, w, h, d):
    """계단 그래프: items [[이름, 설명]] 낮은 것부터, steps [계단 사이 문구]"""
    it = d['items']
    n = len(it)
    cw = w / n
    for k, (a, b) in enumerate(it):
        hh = h * (0.25 + 0.75 * (k + 1) / n) - 20
        xx, yy = x + k * cw, y + h - hh
        s.rect(xx + 2, yy, cw - 4, hh, PALE if k < n - 1 else SOFT)
        s.line(xx + 2, yy, xx + cw - 2, yy, ACC, 2.4)
        s.text(xx + 14, yy + 26, a, 15, 800, ACC)
        s.text(xx + 14, yy + 44, b, 9.4, 600, BODY, maxw=cw - 20)
        if k < n - 1 and d.get('steps'):
            s.text(xx + cw / 2 + 10, yy - 26, d['steps'][min(k, len(d['steps']) - 1)], 9.4, 800, ACC, 'middle')
            s.add('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="1.6"/>' % (xx + cw * 0.5, yy - 4, xx + cw * 0.85, yy - 40, xx + cw * 1.05, yy - (h / n * 0.75) + 2, ACC))


def d_career(s, x, y, w, h, d):
    """경력 카드: items [{period, name, role, l1, l2}], on 강조 번호"""
    it = d['items']
    n = len(it)
    g = 10
    cw = (w - g * (n - 1)) / n
    on = d.get('on', 0)
    s.line(x, y + 10, x + w, y + 10, '#c9d3e3', 2)
    for k, i in enumerate(it):
        xx = x + k * (cw + g)
        s.circle(xx + cw / 2, y + 10, 7, ACC if k == on else '#fff', ACC, 2)
        top = y + 28
        s.rect(xx, top, cw, h - 28, '#fff', '#dde1e8')
        s.rect(xx, top, cw, 24, ACC if k == on else SOFT)
        s.text(xx + 12, top + 16, i['period'], 9.8, 800, '#fff' if k == on else ACC, maxw=cw - 20)
        s.text(xx + 12, top + 50, i['name'], 13, 800, INK, maxw=cw * 0.55)
        s.text(xx + cw - 12, top + 50, i.get('role', ''), 9.4, 800, ACC, 'end', maxw=cw * 0.42)
        s.line(xx + 12, top + 62, xx + cw - 12, top + 62, '#e3e6ea')
        s.text(xx + 12, top + 82, i.get('l1', ''), 10, 700, INK, maxw=cw - 24)
        s.text(xx + 12, top + 100, i.get('l2', ''), 9.4, 600, BODY, maxw=cw - 24)


def d_banner(s, x, y, w, h, d):
    """한 줄 띠: label, text, dark(기본) 또는 light"""
    dark = d.get('style', 'dark') == 'dark'
    s.rect(x, y, w, h, INK if dark else '#eef2f8')
    s.text(x + 14, y + h / 2 + 4, d.get('label', ''), 11, 800, A2 if dark else ACC)
    lx = x + 24 + tw(d.get('label', ''), 11)
    s.text(lx, y + h / 2 + 4, d['text'], 11, 800, '#fff' if dark else INK, maxw=x + w - lx - 12)


def d_hub(s, x, y, w, h, d):
    """목록 -> 세로 허브: items [[이름표, 이름, 설명]], hub '세로 글씨'"""
    it = d['items']
    n = len(it)
    g = 8
    rh = (h - g * (n - 1)) / n
    hw = 54
    lw = w - hw - 26
    for k, (tag, name, desc) in enumerate(it):
        yy = y + k * (rh + g)
        s.rect(x, yy, lw, rh, '#fff', LINE)
        s.rect(x, yy, 58, rh, SOFT)
        s.text(x + 29, yy + rh / 2 + 4, tag, 11.5, 800, ACC, 'middle', maxw=52)
        s.text(x + 72, yy + rh / 2 - 3, name, 12.5, 800, INK, maxw=lw - 80)
        s.text(x + 72, yy + rh / 2 + 15, desc, 10, 600, BODY, maxw=lw - 80)
        s.line(x + lw, yy + rh / 2, x + lw + 26, yy + rh / 2, A2, 1.6)
    hx = x + lw + 26
    s.rect(hx, y, hw, h, INK, rx=hw / 2)
    chars = [c for c in d.get('hub', '') if c != ' ']
    step = min(22, (h - 40) / max(len(chars), 1))
    y0 = y + h / 2 - (len(chars) - 1) * step / 2
    for k, ch in enumerate(chars):
        s.text(hx + hw / 2, y0 + k * step + 4, ch, 13, 800, '#fff', 'middle')


RED, ORG = '#c2410c', '#e0912f'


def d_bsc(s, x, y, w, h, d):
    """BSC 전략맵: rows [{name, goals[], metric{name, before, after, bl, al, delta}, tasks[]}] 위가 재무, heads [4개]"""
    rows = d['rows']
    n = len(rows)
    hd = d.get('heads', ['관점', '전략 체계도', '성과 지표 · 개선 전 → 후', '전략 목표 · 실행 과제'])
    c0, c1, c2 = 70, w * 0.34, w * 0.27
    c3 = w - c0 - c1 - c2 - 18
    xs = [x, x + c0 + 6, x + c0 + c1 + 12, x + c0 + c1 + c2 + 18]
    ws = [c0, c1, c2, c3]
    for k in range(4):
        s.rect(xs[k], y, ws[k], 26, INK)
        s.text(xs[k] + ws[k] / 2, y + 17, hd[k], 10, 700, '#fff', 'middle', maxw=ws[k] - 8)
    top = y + 32
    rh = (y + h - top - 6 * (n - 1)) / n
    centers = []
    for k, r in enumerate(rows):
        yy = top + k * (rh + 6)
        s.rect(xs[0], yy, c0, rh, SOFT)
        vcenter_lines(s, xs[0] + c0 / 2, yy + rh / 2, r['name'], c0 - 10, 11, 800, ACC)
        s.rect(xs[1], yy, c1, rh, TINT)
        gs = r.get('goals', [])
        gw = min(150, (c1 - 30) / max(len(gs), 1) - 10)
        bh = min(30, rh * 0.42)
        row_c = []
        for j, g in enumerate(gs):
            gx = xs[1] + c1 / 2 + (j - (len(gs) - 1) / 2) * (gw + 16)
            hl = k == 0
            s.rect(gx - gw / 2, yy + rh / 2 - bh / 2, gw, bh, '#fff' if not hl else '#fff', ACC if hl else INK, 1.4 if hl else 1)
            s.text(gx, yy + rh / 2 + 4, g, 10.4, 800, ACC if hl else INK, 'middle', maxw=gw - 8)
            row_c.append((gx, yy + rh / 2 - bh / 2, yy + rh / 2 + bh / 2))
        centers.append(row_c)
        m = r.get('metric')
        if m:
            s.rect(xs[2], yy, c2, rh, '#fff', '#e3e6ea')
            s.text(xs[2] + 10, yy + 18, m['name'], 10.4, 800, INK, maxw=c2 * 0.6)
            s.text(xs[2] + c2 - 10, yy + 19, m.get('delta', ''), 12.5, 800, ACC, 'end')
            mx = max(m['before'], m['after']) or 1
            bw = c2 - 80
            for j, (v, lab, col) in enumerate([(m['before'], m.get('bl', ''), '#c9cdd4'), (m['after'], m.get('al', ''), ACC)]):
                by = yy + rh * (0.52 if j == 0 else 0.76)
                s.text(xs[2] + 10, by + 4, '전' if j == 0 else '후', 9, 700, GR)
                L = max(8, bw * v / mx)
                s.rect(xs[2] + 26, by - 6, L, 11, col)
                s.text(xs[2] + 32 + L, by + 4, lab, 9.4, 800, ACC if j else GR)
        ts = r.get('tasks', [])
        if ts:
            s.rect(xs[3], yy, c3, rh, '#fff', '#e3e6ea')
            s.rect(xs[3], yy, c3, 22, PALE)
            s.text(xs[3] + 10, yy + 15, ts[0], 10, 800, ACC, maxw=c3 - 16)
            for j, t in enumerate(ts[1:]):
                s.text(xs[3] + 12, yy + 38 + j * 16, '· ' + t, 9.4, 600, INK, maxw=c3 - 20)
    for k in range(n - 1):  # 아래 행 -> 위 행 화살표
        for (gx, gt, gb) in centers[k + 1]:
            tx = centers[k][0][0] if len(centers[k]) == 1 else min(centers[k], key=lambda c: abs(c[0] - gx))[0]
            s.arrow(gx, gt, tx, centers[k][0][2] + 2, A2, 1.4)
    if d.get('footer'):
        pass


def d_system(s, x, y, w, h, d):
    """시스템 구조도: actor {name, lines[]}, hub '이름', top [{tool, title, lines[]}], bottom [{tool, title, lines[]}], result {title, value, sub}"""
    ml = max([len(i.get('lines', [])) for i in d['top'] + d['bottom']] + [2])
    rh0 = min(h * 0.44, 96 + ml * 17)
    y, h = y + (h - (2 * rh0 + 70)) / 2, 2 * rh0 + 70
    aw = w * 0.24
    s.rect(x, y + 10, aw - 16, min(h * 0.46, 44 + len(d['actor'].get('lines', [])) * 18), PALE, rx=10)
    s.text(x + 14, y + 34, d['actor']['name'], 11, 800, ACC)
    for j, l in enumerate(d['actor'].get('lines', [])):
        s.text(x + 14, y + 56 + j * 18, '- ' + l, 9.6, 600, INK, maxw=aw - 40)
    hy = y + h * 0.5 - 13
    s.rect(x + aw * 0.2, hy, aw * 0.6, 26, ACC)
    s.text(x + aw / 2, hy + 17, d.get('hub', '시스템'), 10.4, 800, '#fff', 'middle', maxw=aw * 0.6 - 10)
    mx0 = x + aw + 10
    mw = x + w - mx0
    mid = y + h * 0.5
    s.line(x + aw * 0.8, hy + 13, mx0 - 10, hy + 13, '#5d6672', 1.2)
    s.line(mx0 - 10, y + h * 0.42, mx0 - 10, y + h * 0.62, '#5d6672', 1.2)

    def row(items, ry, rh, res=None):
        n = len(items) + (1 if res else 0)
        g = 14
        cw = (mw - g * (n - 1)) / n
        for j, it in enumerate(items):
            cx = mx0 + j * (cw + g)
            s.rect(cx, ry, cw, 24, ACC, rx=12)
            s.text(cx + cw / 2, ry + 16, it.get('tool', ''), 10, 800, '#fff', 'middle', maxw=cw - 16)
            s.rect(cx, ry + 30, cw, rh - 30, TINT, rx=6)
            s.text(cx + 12, ry + 52, it['title'], 11, 800, INK, maxw=cw - 20)
            for k2, l in enumerate(it.get('lines', [])):
                s.text(cx + 12, ry + 72 + k2 * 17, '- ' + l, 9.4, 600, BODY, maxw=cw - 20)
            s.line(cx + cw / 2, ry + rh, cx + cw / 2, mid, '#5d6672', 1) if ry < mid else s.line(cx + cw / 2, ry, cx + cw / 2, mid, '#5d6672', 1)
        if res:
            cx = mx0 + len(items) * (cw + g)
            s.rect(cx, ry, cw, 24, INK, rx=12)
            s.text(cx + cw / 2, ry + 16, res.get('tag', '성과'), 10, 800, '#fff', 'middle')
            s.rect(cx, ry + 30, cw, rh - 30, '#fff', ACC, 1.6, 6)
            s.text(cx + 12, ry + 52, res['title'], 11, 800, INK, maxw=cw - 20)
            s.text(cx + 12, ry + rh - 18, res['value'], min(30, (rh - 60) * 0.6), 800, ACC, maxw=cw * 0.6)
            s.text(cx + cw - 12, ry + rh - 20, res.get('sub', ''), 9.4, 700, ACC, 'end', maxw=cw * 0.38)
            s.line(cx + cw / 2, ry, cx + cw / 2, mid, '#5d6672', 1)
    rh = h * 0.44
    row(d['top'], y, rh)
    row(d['bottom'], y + h - rh, rh, d.get('result'))
    s.line(mx0 - 10, mid, x + w - 10, mid, '#5d6672', 1)


def _dm_h(r):
    if r['kind'] == 'chips':
        return 14 + max(len(c) if isinstance(c, list) else 1 for c in r['cells']) * 24
    return {'text': 40, 'score': 54, 'find': 48, 'fix': 58}.get(r['kind'], 44)


def d_dmatrix(s, x, y, w, h, d):
    """단계 x 점검 매트릭스: stages [[이름, 설명]], rows [{label, kind: chips|text|score|find|fix, cells[]}], bar '흐름 띠 문구'"""
    st, rows = d['stages'], d['rows']
    lw = 80
    n = len(st)
    cw = (w - lw) / n
    hh = 40
    for j, (a, b) in enumerate(st):
        xx = x + lw + j * cw
        last = j == n - 1
        pts = [(xx, y), (xx + cw - 10, y), (xx + cw, y + hh / 2), (xx + cw - 10, y + hh), (xx, y + hh), (xx + (10 if j else 0), y + hh / 2)]
        s.poly(pts, ACC if last else SOFT)
        s.text(xx + cw / 2, y + 17, a, 11, 800, '#fff' if last else INK, 'middle', maxw=cw - 20)
        s.text(xx + cw / 2, y + 31, b, 8.8, 600, '#dbe4f5' if last else BODY, 'middle', maxw=cw - 20)
    yy = y + hh + 8
    if d.get('bar'):
        s.rect(x, yy, lw - 4, 22, TINT)
        s.text(x + lw / 2 - 2, yy + 15, '전체 흐름', 9.6, 800, INK, 'middle')
        s.poly([(x + lw, yy), (x + w - 14, yy), (x + w, yy + 11), (x + w - 14, yy + 22), (x + lw, yy + 22)], INK)
        s.text(x + lw + (w - lw) / 2, yy + 15, d['bar'], 9.8, 800, '#fff', 'middle')
        yy += 30
    tot = sum(_dm_h(r) for r in rows)
    avail = y + h - yy - 6 * (len(rows) - 1)
    for r in rows:
        rh = avail * _dm_h(r) / tot
        s.rect(x, yy, lw - 4, rh, TINT)
        vcenter_lines(s, x + lw / 2 - 2, yy + rh / 2, r['label'], lw - 12, 9.8, 800, INK)
        for j, c in enumerate(r['cells']):
            cx = x + lw + j * cw + 3
            cwi = cw - 6
            k = r['kind']
            if k == 'chips':
                s.rect(cx, yy, cwi, rh, '#fff', ACC, 1.2)
                items = c if isinstance(c, list) else [c]
                ch = min(20, (rh - 8) / len(items) - 4)
                for q, t in enumerate(items):
                    cy = yy + 6 + q * (ch + 4)
                    s.rect(cx + 8, cy, cwi - 16, ch, PALE, rx=ch / 2)
                    s.text(cx + cwi / 2, cy + ch / 2 + 3.5, t, 9, 800, ACC, 'middle', maxw=cwi - 24)
            elif k == 'text':
                s.rect(cx, yy, cwi, rh, '#fff', '#e3e6ea')
                vcenter_lines(s, cx + cwi / 2, yy + rh / 2, c, cwi - 12, 9.6, 700, INK)
            elif k == 'score':
                s.rect(cx, yy, cwi, rh, '#fff', '#e3e6ea')
                if isinstance(c, (int, float)):
                    col = ACC if c >= 70 else ORG if c >= 60 else RED
                    s.text(cx + cwi / 2, yy + rh / 2, str(c), 14, 800, col, 'middle')
                    s.rect(cx + 12, yy + rh / 2 + 8, cwi - 24, 5, '#e3e6ea')
                    s.rect(cx + 12, yy + rh / 2 + 8, (cwi - 24) * min(c, 100) / 100, 5, col)
                else:
                    s.text(cx + cwi / 2, yy + rh / 2 + 4, c, 9, 600, GR, 'middle', maxw=cwi - 10)
            elif k == 'find':
                s.rect(cx, yy, cwi, rh, '#fff', '#e3e6ea')
                s.text(cx + cwi / 2, yy + rh / 2 - 6, '발견', 8.8, 600, GR, 'middle')
                s.text(cx + cwi / 2, yy + rh / 2 + 10, c, 9.6, 800, RED, 'middle', maxw=cwi - 10)
            elif k == 'fix':
                s.rect(cx, yy, cwi, rh, PALE)
                s.text(cx + cwi / 2, yy + 18, '보완', 9, 800, ACC, 'middle')
                vcenter_lines(s, cx + cwi / 2, yy + rh / 2 + 8, c, cwi - 14, 9.8, 800, INK)
        yy += rh + 6


def d_curve(s, x, y, w, h, d):
    """곡선 그래프: series [{name, values[], dash, strong}], levels [[값, 이름]], ymax, xlabel, ylabel"""
    px, py = x + 34, y + 6
    pw, ph = w * 0.72 - 34, h - 30
    s.arrow(px, py + ph, px + pw + 10, py + ph, INK, 1.2)
    s.arrow(px, py + ph, px, py - 2, INK, 1.2)
    ymax = d.get('ymax') or max(max(sr['values']) for sr in d['series'])
    Y = lambda v: py + ph - ph * v / ymax
    for v, lab in d.get('levels', []):
        s.line(px, Y(v), px + pw, Y(v), '#c9cdd4', 1, '4 3')
        s.text(px + 6, Y(v) - 4, lab, 9.2, 600, GR)
    if d.get('xlabel'):
        s.text(px + pw, py + ph + 18, d['xlabel'], 9.2, 600, GR, 'end')
    if d.get('ylabel'):
        s.add('<text x="%.1f" y="%.1f" font-size="9.2" font-weight="600" fill="%s" text-anchor="middle" transform="rotate(-90 %.1f %.1f)">%s</text>'
              % (x + 12, py + ph / 2, GR, x + 12, py + ph / 2, esc(d['ylabel'])))
    cols = [ACC, '#5b7fc7', '#8a93a0']
    for k, sr in enumerate(d['series']):
        vs = sr['values']
        pts = [(px + pw * i / (len(vs) - 1), Y(v)) for i, v in enumerate(vs)]
        path = 'M%.1f %.1f' % pts[0]
        for i in range(1, len(pts)):  # 부드러운 곡선(catmull-rom)
            p0 = pts[max(i - 2, 0)]
            p1, p2 = pts[i - 1], pts[i]
            p3 = pts[min(i + 1, len(pts) - 1)]
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            path += ' C%.1f %.1f %.1f %.1f %.1f %.1f' % (c1 + c2 + p2)
        col = cols[min(k, 2)]
        s.add('<path d="%s" fill="none" stroke="%s" stroke-width="%s"%s/>' % (path, col, 2.6 if k == 0 else 2, ' stroke-dasharray="6 4"' if sr.get('dash') else ''))
        s.text(pts[-1][0] + 8, pts[-1][1] + 4, sr['name'], 10, 800, col, maxw=x + w - pts[-1][0] - 10)


def d_vtrack(s, x, y, w, h, d):
    """이중 트랙(V자): base '공통 출발', left {title, nodes[], cards[[등급, 제목, 설명]]}, right {...}, cross '교차 문구'"""
    L, R = d['left'], d['right']
    cw = w * 0.3 if (L.get('cards') or R.get('cards')) else 0
    vx0, vw = x + cw + 10, w - 2 * cw - 20

    def card(side, cx, col):
        if not side.get('cards'):
            return
        s.rect(cx, y, cw, 26, INK)
        s.text(cx + 12, y + 17, side['title'], 10.6, 800, '#fff', maxw=cw - 20)
        n = len(side['cards'])
        rh = (h - 30) / n
        for k, (g, t, sub) in enumerate(side['cards']):
            yy = y + 30 + k * rh
            s.rect(cx, yy, cw, rh - 4, TINT if k % 2 else '#fff', '#e3e6ea')
            s.text(cx + 36, yy + rh / 2 + 5, g, 15, 800, ACC, 'middle', maxw=60)
            s.text(cx + 76, yy + rh / 2 - 4, t, 11.5, 800, INK, maxw=cw - 86)
            s.text(cx + 76, yy + rh / 2 + 15, sub, 10, 600, BODY, maxw=cw - 86)
    card(L, x, ACC)
    card(R, x + w - cw, ACC)
    cx = vx0 + vw / 2
    by = y + h - 40
    s.rect(cx - 64, by, 128, 28, INK)
    s.text(cx, by + 18, d.get('base', '공통 기본'), 10.4, 800, '#fff', 'middle', maxw=120)
    for side, sg in ((L, -1), (R, 1)):
        nd = side['nodes']
        n = len(nd)
        tops = []
        for k, lab in enumerate(nd):
            t = (k + 1) / n
            nx = cx + sg * vw * 0.44 * t
            ny = by - 14 - (by - 14 - y - 22) * t
            tops.append((nx, ny, lab))
        prev = (cx, by - 6)
        for nx, ny, lab in tops:
            s.line(prev[0], prev[1], nx, ny, ACC, 2)
            prev = (nx, ny)
        for nx, ny, lab in tops:
            s.circle(nx, ny, 12, '#fff', ACC, 2)
            s.text(nx, ny + 4, lab, 9.4, 800, ACC, 'middle')
        hx = min(max(cx + sg * vw * 0.40, vx0 + 40), vx0 + vw - 40)
        s.text(hx, y + 6, side.get('head', side['title']), 9.6, 800, INK, 'middle', maxw=vw * 0.4)
    if d.get('cross'):
        s.text(cx, y + h * 0.38, d['cross'], 9.4, 800, INK, 'middle', maxw=vw * 0.6)
        s.add('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="1.4" stroke-dasharray="4 3"/>'
              % (cx - vw * 0.2, y + h * 0.5, cx, y + h * 0.4, cx + vw * 0.2, y + h * 0.5, INK))


def d_agent(s, x, y, w, h, d):
    """입력 -> 처리 -> 출력: inputs [[이름, 설명]], agent {name, modules [[이름, 설명]]}, outputs [[이름, 설명]]"""
    cw = w * 0.27
    ax, aw = x + cw + 50, w - 2 * cw - 100

    def col(items, cx, side):
        n = len(items)
        g = 12
        rh = (h - g * (n - 1)) / n
        tot = n * rh + (n - 1) * g
        y0 = y + (h - tot) / 2
        mids = []
        for k, (a, b) in enumerate(items):
            yy = y0 + k * (rh + g)
            s.rect(cx, yy, cw, rh, TINT if side == 'in' else '#fff', None if side == 'in' else '#dde1e8', 1, 4)
            s.text(cx + 14, yy + rh / 2 - 3, a, 11, 800, INK, maxw=cw - 24)
            s.text(cx + 14, yy + rh / 2 + 13, b, 9.2, 600, BODY, maxw=cw - 24)
            mids.append(yy + rh / 2)
        return mids
    im = col(d['inputs'], x, 'in')
    om = col(d['outputs'], x + w - cw, 'out')
    bx = x + cw + 25
    for m in im:
        s.circle(x + cw, m, 3, INK)
        s.line(x + cw, m, bx, m, INK, 1)
    s.line(bx, im[0], bx, im[-1], INK, 1)
    a = d['agent']
    mods = a.get('modules', [])
    mh = min(76, (h - 52) / max(len(mods), 1) - 8)
    ah = h
    ay = y + (h - ah) / 2
    s.arrow(bx, ay + ah / 2, ax - 2, ay + ah / 2, ACC, 1.6)
    s.rect(ax, ay, aw, ah, '#fff', ACC, 2, 10)
    s.rect(ax, ay, aw, 32, ACC, rx=10)
    s.rect(ax, ay + 20, aw, 12, ACC)
    s.text(ax + aw / 2, ay + 21, a['name'], 11.5, 800, '#fff', 'middle', maxw=aw - 16)
    for k, (n1, n2) in enumerate(mods):
        my = ay + 32 + (ah - 32 - len(mods) * (mh + 8)) / 2 + k * (mh + 8)
        s.rect(ax + 14, my, aw - 28, mh, INK, rx=4)
        s.text(ax + 26, my + mh / 2 - 3, n1, 10.6, 800, A2, maxw=aw - 50)
        s.text(ax + 26, my + mh / 2 + 14, n2, 9.6, 600, '#fff', maxw=aw - 50)
    ox = x + w - cw - 25
    s.arrow(ax + aw, ay + ah / 2, ox, ay + ah / 2, ACC, 1.6)
    s.line(ox, om[0], ox, om[-1], INK, 1)
    for m in om:
        s.arrow(ox, m, x + w - cw - 2, m, INK, 1)


def d_raw(s, x, y, w, h, d):
    """직접 그린 SVG: svg '<g>..</g>' (vw x vh 좌표계로 그림), vw, vh. 패널 칸에 비율 유지로 맞춤"""
    s.add('<svg x="%.1f" y="%.1f" width="%.1f" height="%.1f" viewBox="0 0 %s %s" preserveAspectRatio="%s" overflow="visible">%s</svg>'
          % (x, y, w, h, d.get('vw', 600), d.get('vh', 300), d.get('align', 'xMidYMin meet'), d['svg']))


DRAW = {k[2:]: v for k, v in globals().items() if k.startswith('d_')}


# ---------------------------------------------------------------- panels & pages
def _n(d, k):
    return len(d.get(k, []))


# 도식별 기본 높이(글자가 편하게 들어가는 높이). FLEX 도식은 남는 높이를 받아 커짐
NAT = {
    'timeline': lambda w, d: _n(d, 'items') * 58,
    'kpis': lambda w, d: (26 if d.get('board') else 0) + math.ceil(_n(d, 'items') / d.get('cols', 3)) * 62,
    'chevrons': lambda w, d: 64,
    'barcards': lambda w, d: 210,
    'vbars': lambda w, d: _n(d, 'items') * 72,
    'compare': lambda w, d: 26 + _n(d, 'rows') * 50,
    'cycle': lambda w, d: (34 if d.get('band') else 16) + 82 + (34 if d.get('result') else 0),
    'table': lambda w, d: 26 + _n(d, 'rows') * 29,
    'process': lambda w, d: 60,
    'cards': lambda w, d: (40 + max(len(i.get('lines', [])) for i in d['items']) * 42) if d.get('phase') else 56 + max(len(i.get('lines', [])) for i in d['items']) * 22,
    'org': lambda w, d: 150 + max(len(c.get('items', [])) for c in d['children']) * 18,
    'swimlane': lambda w, d: 34 + _n(d, 'actors') * 44,
    'list': lambda w, d: _n(d, 'rows') * 32,
    'stats': lambda w, d: math.ceil(_n(d, 'items') / d.get('cols', 1)) * 80,
    'image': lambda w, d: (w / float(d['ratio']) + (18 if d.get('caption') else 0)) if d.get('ratio') else 130,
    'alloc': lambda w, d: 250,
    'quad': lambda w, d: 220,
    'checks': lambda w, d: math.ceil(_n(d, 'items') / d.get('cols', 2)) * 54,
    'stairs': lambda w, d: 190,
    'career': lambda w, d: 150,
    'banner': lambda w, d: 34,
    'hub': lambda w, d: _n(d, 'items') * 52,
    'bsc': lambda w, d: 32 + _n(d, 'rows') * 96,
    'system': lambda w, d: 2 * (96 + max([len(i.get('lines', [])) for i in d['top'] + d['bottom']] + [2]) * 17) + 70,
    'dmatrix': lambda w, d: 48 + (30 if d.get('bar') else 0) + sum(_dm_h(r) + 6 for r in d['rows']),
    'curve': lambda w, d: 170,
    'vtrack': lambda w, d: 230,
    'raw': lambda w, d: w * d.get('vh', 300) / float(d.get('vw', 600)),
    'agent': lambda w, d: max(_n(d, 'inputs'), _n(d, 'outputs'), len(d['agent'].get('modules', [])) + 2) * 58,
}
FLEX = {'image', 'alloc', 'swimlane', 'barcards', 'quad', 'stairs', 'hub', 'bsc', 'curve', 'vtrack', 'agent'}
STRETCH = {'table', 'compare', 'list', 'checks', 'cards', 'stats', 'kpis', 'vbars', 'timeline', 'system', 'dmatrix'}


def tier(p):
    return 2 if p['type'] in FLEX else 1 if p['type'] in STRETCH else 0


def title_h(p):
    if not p.get('title'):
        return 0
    return 42 if p.get('title_style') in ('dark', 'blue') else 34


def pnat(p, w):
    return title_h(p) + NAT[p['type']](w, p)


def body_svg(pg, no=0):
    """행 높이 = 각 열의 기본 높이 중 최대.
    남는 높이는 숨기지 않는다: 늘어나도 되는 도식만 한도 안에서 키우고(FLEX 2.2배, STRETCH 1.3배),
    행 간격은 최대 +24까지만 벌린다. 그래도 남으면 아래에 그대로 비워 두고 경고한다.
    (블록을 억지로 키워 빈 곳을 가리는 것이 가장 흔한 실수라서 엔진이 대신 해 주지 않는다)"""
    if pg.get('svg'):  # 본문 전체를 직접 그린 페이지(1044x570 좌표)
        return '<svg viewBox="0 0 %d %d" style="width:100%%;height:auto;display:block">%s</svg>' % (W, H, pg['svg'])
    s = Svg()
    rows = pg['rows']
    rg, cg = 18, 26
    rgap = rg
    plan = []
    for r in rows:
        cols = r['cols']
        tot_w = sum(c.get('w', 1) for c in cols)
        aw = W - cg * (len(cols) - 1)
        cinfo = []
        for c in cols:
            cw = aw * c.get('w', 1) / tot_w
            stack = c.get('stack') or [c]
            nats = [pnat(p, cw) for p in stack]
            cn = sum(nats) + rg * (len(stack) - 1)
            caps = {t: sum(n * (CAP[t] - 1) for n, p in zip(nats, stack) if tier(p) >= t) for t in (2, 1)}
            cinfo.append((cw, stack, nats, cn, caps))
        rn = max(ci[3] for ci in cinfo)
        plan.append((r, cinfo, rn))
    need = sum(pl[2] for pl in plan) + rg * (len(plan) - 1)
    left = H - need
    hs = [pl[2] for pl in plan]
    if left < 0:
        WARN.append('내용이 %dpx 넘침 -> 줄여서 그림. 패널을 빼거나 페이지를 나누세요' % -left)
        k = (H - rg * (len(plan) - 1)) / float(sum(hs))
        hs = [v * k for v in hs]
        left = 0
    # 행은 '모든 열이 채울 수 있는 만큼'만 커진다. 한 열만 늘어날 수 있으면 옆 열이 비므로 키우지 않는다.
    rcap = [max(0, min(ci[3] + ci[4][1] for ci in pl[1]) - hs[i]) for i, pl in enumerate(plan)]
    for flex_first in (True, False):
        while left > 1:
            idx = [i for i, pl in enumerate(plan) if rcap[i] > 1 and (not flex_first or any(ci[4][2] for ci in pl[1]))]
            if not idx:
                break
            wsum = sum(plan[i][0].get('h', 1) for i in idx)
            give = {i: min(rcap[i], left * plan[i][0].get('h', 1) / wsum) for i in idx}
            for i, g in give.items():
                hs[i] += g
                rcap[i] -= g
            left -= sum(give.values())
    if left > 1 and len(plan) > 1:
        ge = min(24, left / (len(plan) - 1))
        rgap += ge
        left -= ge * (len(plan) - 1)
    if left > H * 0.06:
        WARN.append('아래 %dpx(%d%%) 빔 -> 증거(화면·표·숫자)나 패널을 더하거나 행을 다시 짜세요. 블록을 키워 채우지 마세요' % (left, left * 100 / H))
    y = 0
    for ri, ((r, cinfo, _), rh) in enumerate(zip(plan, hs)):
        x = 0
        for ci, (cw, stack, nats, cn, caps) in enumerate(cinfo):
            ratio = 1.0 if cn <= rh else rh / cn
            extra = max(0, rh - cn)
            grow = [0.0] * len(stack)
            for t in (2, 1):
                room = [nats[i] * (CAP[t] - 1) - grow[i] if tier(p) >= t else 0 for i, p in enumerate(stack)]
                tot = sum(room)
                if tot > 0 and extra > 0:
                    g = min(extra, tot)
                    for i in range(len(stack)):
                        grow[i] += g * room[i] / tot
                    extra -= g
            if extra > 40:
                WARN.append('%d행 %d열 아래 %dpx 빔 (옆 열보다 짧음) -> 이 열에 패널을 쌓거나 열 비율을 바꾸세요' % (ri + 1, ci + 1, extra))
            sy = y
            for i, p in enumerate(stack):
                ph = nats[i] * ratio + grow[i]
                panel(s, x, sy, cw, ph, p)
                sy += ph + rg
            x += cw + cg
        y += rh + rgap
    return '<svg viewBox="0 0 %d %d" style="width:100%%;height:auto;display:block">%s</svg>' % (W, H, ''.join(s.o))


CAP = {2: 2.2, 1: 1.3}
GRAPHIC = {'barcards', 'stairs', 'curve', 'alloc', 'image', 'raw', 'quad', 'swimlane'}  # 빈 공간이 그래프의 일부인 도식
WARN = []
_RECT = re.compile(r'<rect x="([\d.\-]+)" y="([\d.\-]+)" width="([\d.]+)" height="([\d.]+)" rx="[^"]*" fill="([^"]+)"([^>]*)/>')
_TEXT = re.compile(r'<text x="([\d.\-]+)" y="([\d.\-]+)" [^>]*font-size="([\d.]+)"')
_BAR = {ACC, '#c9cdd4', '#5b7fc7', A2, INK, 'none'}


def inflated(frag):
    """상자 안 글자 사이에 큰 빈 줄이 있으면 '내용보다 크게 늘어난 블록'."""
    rects = [(float(a), float(b), float(c), float(d), f, rest) for a, b, c, d, f, rest in _RECT.findall(frag)]
    texts = [(float(a), float(b), float(c)) for a, b, c in _TEXT.findall(frag)]
    bad = 0
    for x, y, w, h, fill, rest in rects:
        if h < 80 or w < 60 or 'dasharray' in rest or (fill in _BAR and 'stroke' not in rest):
            continue
        ins = sorted((ty - sz, ty + 3) for tx, ty, sz in texts if x <= tx <= x + w and y <= ty <= y + h + 2)
        if not ins:
            continue
        edges, gaps = y + 4, []
        for a, b in ins:
            gaps.append(a - edges)
            edges = max(edges, b)
        gaps.append(y + h - 4 - edges)
        if max(gaps) > max(70, 0.45 * h):
            bad += 1
    return bad


def panel(s, x, y, w, h, p):
    start = len(s.o)
    t = p.get('title')
    st = p.get('title_style', 'line')
    if t:
        if st in ('dark', 'blue'):
            s.rect(x, y, w if not p.get('title_w') else w * p['title_w'], 30, INK if st == 'dark' else ACC)
            s.text(x + 14, y + 20, t, 12, 800, '#fff', maxw=w - 28)
            if p.get('note'):
                s.text(x + (w * p['title_w'] if p.get('title_w') else w) + 16, y + 20, p['note'], 10.6, 700, ACC)
            y, h = y + 42, h - 42
        else:
            s.text(x, y + 13, t, 12.5, 800, INK, maxw=w * 0.6)
            if p.get('note'):
                s.text(x + w, y + 13, p['note'], 9.4, 600, GR, 'end', maxw=w * 0.4)
            s.line(x, y + 22, x + w, y + 22, INK, 1.2)
            y, h = y + 34, h - 34
    DRAW[p['type']](s, x, y, w, h, p)
    n = 0 if p['type'] in GRAPHIC else inflated(''.join(s.o[start:]))
    if n:
        WARN.append('블록이 내용보다 크게 늘어남 %d곳 [%s] -> 내용을 더하거나 그 칸을 줄이고 다른 패널을 두세요' % (n, p.get('title') or p['type']))


def page_body(pg, no):
    del WARN[:]
    del SQUEEZED[:]
    out = body_svg(pg, no)
    if SQUEEZED:
        WARN.append('칸이 좁아 글자가 눌림 %d곳: %s -> 문구를 줄이거나 그 도식에 더 넓은 칸을 주세요' % (len(SQUEEZED), ' / '.join(SQUEEZED[:3])))
    for w in WARN:
        print('warn: page %d %s' % (no, w), file=sys.stderr)
    REPORT.extend((no, w) for w in WARN)
    return out


REPORT = []


def rich(t):
    t = html.escape(str(t))
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)


def page(pg, deck, no):
    kind = pg.get('kind', 'page')
    if kind in ('cover', 'closing'):
        role = pg.get('kicker', 'HR BUSINESS PARTNER' if kind == 'cover' else 'THANK YOU')
        title = rich(pg['title']).replace('\n', '<br>').replace('<b>', '<b style="color:var(--accent);font-weight:800">')
        desc = rich(pg.get('desc', '')).replace('\n', '<br>')
        kw = ' &nbsp;<span style="color:#c9cdd4">|</span>&nbsp; '.join(html.escape(c) for c in deck['chapters'][1:]) if kind == 'cover' else html.escape(deck.get('footer', ''))
        return ('<section class="page cover"><div class="cover-in"><div class="cv-top"><span>%s</span><span>%s</span></div>'
                '<div class="cv-mid"><div class="role">%s</div><h1 style="color:#1b2430">%s</h1><div class="line"></div><p>%s</p></div>'
                '<div class="cv-bot"><div class="cv-keywords" style="color:#6b7480">%s</div><div class="cv-name" style="color:#1b2430">'
                '<b>%s</b><div class="nm">%s <span>%s</span></div></div></div></div></section>'
                % (html.escape(deck.get('label', 'HR Business Partner · Portfolio')), html.escape(str(deck.get('year', ''))), html.escape(role),
                   title, desc, kw, html.escape(deck.get('position', 'HR Business Partner')), html.escape(deck['name']), html.escape(deck.get('name_en', ''))))
    chs = deck['chapters']
    tabs = ''.join('<span class="%s">%s%s</span>' % ('on' if c == pg['chapter'] else '', '<i>%02d</i>' % i if i else '', html.escape(c)) for i, c in enumerate(chs))
    i = chs.index(pg['chapter'])
    num = '<b>%02d</b>' % i if i else ''
    return ('<section class="page"><div class="v6-tabs">%s</div><div class="v6-ch">%s<span>%s</span><em>%s</em></div>'
            '<h1 class="v6-t">%s</h1><div class="v6-lead"><span><b>배경</b>%s</span><span><b>내 역할</b>%s</span></div>'
            '<div class="v8-body" style="grid-template-columns:1fr"><div class="v8-col">%s</div></div>'
            '<div class="v6-ft"><span></span><span class="no">%d</span></div></section>'
            % (tabs, num, html.escape(pg['chapter']), html.escape(pg.get('meta', '')).replace(' · ', '&nbsp;·&nbsp;'), rich(pg['title']),
               html.escape(pg.get('background', '')), html.escape(pg.get('role', '')), page_body(pg, no), no))


def variety(deck):
    """같은 도표·같은 배치를 되풀이하는지 본다. 내용마다 모양이 다르면 페이지도 달라야 한다."""
    sig, main = {}, []
    for no, pg in enumerate(deck['pages'], 1):
        if pg.get('kind', 'page') != 'page':
            continue
        if pg.get('svg'):
            main.append((no, 'svg'))
            continue
        rows = [[p['type'] for c in r['cols'] for p in (c.get('stack') or [c])] for r in pg['rows']]
        key = ' / '.join('+'.join(r) for r in rows)
        sig.setdefault(key, []).append(no)
        main.append((no, rows[0][0]))
    out = []
    for key, nos in sig.items():
        if len(nos) > 1:
            out.append('page %s 배치가 똑같음 (%s) -> 내용의 모양이 정말 같은지 보고, 아니면 형태를 바꾸세요' % (', '.join(map(str, nos)), key))
    for (a, t1), (b, t2) in zip(main, main[1:]):
        if t1 == t2 and t1 not in ('svg', 'raw'):
            out.append('page %d·%d 큰 도식이 연달아 같음 (%s) -> 둘 중 하나를 다른 형태로' % (a, b, t1))
    cnt = {}
    for _, t in main:
        cnt[t] = cnt.get(t, 0) + 1
    for t, n in cnt.items():
        if n >= 3 and n > len(main) / 3.0 and t not in ('svg', 'raw'):
            out.append('큰 도식 %s가 %d쪽에서 반복 -> 같은 도표를 계속 쓰지 말고 내용 모양에 맞게 바꾸세요' % (t, n))
    for w in out:
        print('warn: deck ' + w, file=sys.stderr)
    REPORT.extend((0, w) for w in out)


def build(deck):
    head = open(os.path.join(HERE, '..', 'assets', 'head.html'), encoding='utf-8').read()
    head = head.replace('{TITLE}', html.escape('%s | HR Portfolio' % deck['name']))
    out = head + '\n'.join(page(p, deck, i + 1) for i, p in enumerate(deck['pages'])) + '\n</body></html>'
    variety(deck)
    return out


if __name__ == '__main__':
    deck = json.load(open(sys.argv[1], encoding='utf-8'))
    open(sys.argv[2], 'w', encoding='utf-8').write(build(deck))
    print('HTML:', sys.argv[2], '(%d pages)' % len(deck['pages']))
    print('레이아웃 경고 %d건 (0건이 될 때까지 고치기)' % len(REPORT))
