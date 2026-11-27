# -*- coding: utf-8 -*-
"""deck.json -> 포트폴리오 HTML. 도식은 데이터로 그린다(개수·숫자가 바뀌면 박스·막대·행이 따라 바뀜).

    python scripts/build.py deck.json out.html

페이지 머리·CSS는 실제 포트폴리오와 같다(assets/head.html). 본문은 1044x570 SVG 한 장에
rows/cols 격자로 패널을 배치하고, 패널마다 도식(type)을 하나 그린다. 도식 목록은 DRAW 참고.
"""
import html, json, math, os, re, sys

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
            while sz > 7.5 and tw(t, sz) > maxw:
                sz -= 0.3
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
    """칸 카드: items [{title, lines[], tag}], phase=true 면 머리가 파란 화살표"""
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
        gap = min(30, max(6, (y + h - yy - 10) / max(len(ls), 1) - 14)) if not d.get('phase') else 6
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
        s.text(xx + cw - 14, yy + rh / 2 + vs * 0.36, v, vs, 800, ACC, 'end', maxw=cw * 0.5)
        s.text(xx + 14, yy + rh / 2 - 4, a, 11, 800, INK, maxw=cw * 0.48)
        s.text(xx + 14, yy + rh / 2 + 14, b, 9.2, 600, BODY, maxw=cw * 0.48)


def d_image(s, x, y, w, h, d):
    """스크린샷·사진: src(없으면 빈 자리), caption"""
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


DRAW = {k[2:]: v for k, v in globals().items() if k.startswith('d_')}


# ---------------------------------------------------------------- panels & pages
def panel(s, x, y, w, h, p):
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
    'cards': lambda w, d: 56 + max(len(i.get('lines', [])) for i in d['items']) * 22,
    'org': lambda w, d: 150 + max(len(c.get('items', [])) for c in d['children']) * 18,
    'swimlane': lambda w, d: 34 + _n(d, 'actors') * 44,
    'list': lambda w, d: _n(d, 'rows') * 32,
    'stats': lambda w, d: math.ceil(_n(d, 'items') / d.get('cols', 1)) * 74,
    'image': lambda w, d: 130,
    'alloc': lambda w, d: 250,
    'quad': lambda w, d: 220,
    'checks': lambda w, d: math.ceil(_n(d, 'items') / d.get('cols', 2)) * 54,
    'stairs': lambda w, d: 190,
    'career': lambda w, d: 150,
    'banner': lambda w, d: 34,
    'hub': lambda w, d: _n(d, 'items') * 52,
}
FLEX = {'image', 'alloc', 'swimlane', 'barcards', 'quad', 'stairs', 'hub'}
STRETCH = {'table', 'compare', 'list', 'checks', 'cards', 'stats', 'kpis', 'vbars', 'timeline'}


def tier(p):
    return 2 if p['type'] in FLEX else 1 if p['type'] in STRETCH else 0


def title_h(p):
    if not p.get('title'):
        return 0
    return 42 if p.get('title_style') in ('dark', 'blue') else 34


def pnat(p, w):
    return title_h(p) + NAT[p['type']](w, p)


def body_svg(pg, no=0):
    """행 높이 = 각 열의 기본 높이 중 최대. 남는 높이는 늘어날 수 있는 도식이 있는 행에 h 비율로 나눠 줌."""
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
            cinfo.append((cw, stack, nats, sum(nats) + rg * (len(stack) - 1), max(tier(p) for p in stack)))
        plan.append((r, cinfo, max(ci[3] for ci in cinfo), max(ci[4] for ci in cinfo)))
    need = sum(pl[2] for pl in plan) + rg * (len(plan) - 1)
    left = H - need
    hs = [pl[2] for pl in plan]
    if left < 0:
        print('warn: page %d 내용이 %dpx 넘침 -> 줄여서 그림. 블록을 줄이세요' % (no, -left), file=sys.stderr)
        k = (H - rg * (len(plan) - 1)) / float(sum(hs))
        hs = [v * k for v in hs]
    else:
        best = max(pl[3] for pl in plan)
        if best == 2 or len(plan) == 1:
            tg = [i for i, pl in enumerate(plan) if pl[3] == best]
            wsum = sum(plan[i][0].get('h', 1) for i in tg)
            for i in tg:
                hs[i] += left * plan[i][0].get('h', 1) / wsum
        else:  # 늘어날 도식이 없으면 행 사이를 조금(최대 30) 벌리고 나머지는 표·목록 행에
            ge = min(30, left / (len(plan) - 1))
            rgap += ge
            rem = left - ge * (len(plan) - 1)
            tg = [i for i, pl in enumerate(plan) if pl[3] == 1]
            if tg:
                for i in tg:
                    hs[i] += rem / len(tg)
            else:
                rgap += rem / (len(plan) - 1)
    y = 0
    for (r, cinfo, _, _), rh in zip(plan, hs):
        x = 0
        for cw, stack, nats, cn, _ in cinfo:
            extra = max(0, rh - cn) if cn <= rh else 0
            ratio = 1.0 if cn <= rh else rh / cn
            tb = max(tier(p) for p in stack)
            fl = [i for i, p in enumerate(stack) if tier(p) == tb] if tb else []
            sy = y
            for i, p in enumerate(stack):
                ph = nats[i] * ratio + (extra / len(fl) if i in fl else 0)
                panel(s, x, sy, cw, ph, p)
                sy += ph + rg
            x += cw + cg
        y += rh + rgap
    return '<svg viewBox="0 0 %d %d" style="width:100%%;height:auto;display:block">%s</svg>' % (W, H, ''.join(s.o))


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
               html.escape(pg.get('background', '')), html.escape(pg.get('role', '')), body_svg(pg, no), no))


def build(deck):
    head = open(os.path.join(HERE, '..', 'assets', 'head.html'), encoding='utf-8').read()
    head = head.replace('{TITLE}', html.escape('%s | HR Portfolio' % deck['name']))
    return head + '\n'.join(page(p, deck, i + 1) for i, p in enumerate(deck['pages'])) + '\n</body></html>'


if __name__ == '__main__':
    deck = json.load(open(sys.argv[1], encoding='utf-8'))
    open(sys.argv[2], 'w', encoding='utf-8').write(build(deck))
    print('HTML:', sys.argv[2], '(%d pages)' % len(deck['pages']))
