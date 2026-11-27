# -*- coding: utf-8 -*-
"""deck.json -> 컨설팅 스타일 A4 가로 포트폴리오 HTML.

    python scripts/build.py examples/sample.json out.html

페이지 종류: cover / page / closing.  page 본문은 columns(열) 안에 block(블록)을 쌓는다.
블록 종류: steps, compare, kpis, table, cycle, bars, flow, image, note, list
"""
import html, json, sys

E = html.escape


def rich(t):
    """'**강조**' -> <b>강조</b> (나머지는 escape)."""
    parts = E(str(t)).split('**')
    return ''.join('<b>%s</b>' % p if i % 2 else p for i, p in enumerate(parts))


CSS = r"""
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css');
@page{size:297mm 210mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
:root{--acc:#1e40af;--acc2:#9bb6df;--ink:#16202c;--body:#48515e;--gray:#8a93a0;--hair:#dde1e8;--tint:#f6f8fb;--soft:#e9eef6}
body{font-family:Pretendard,'Apple SD Gothic Neo','Malgun Gothic',sans-serif;color:var(--ink);word-break:keep-all;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:297mm;height:210mm;padding:11mm 16mm 9mm;display:flex;flex-direction:column;overflow:hidden;page-break-after:always;position:relative}
.tabs{display:flex;border-bottom:1px solid var(--hair);flex-shrink:0}
.tabs span{flex:1;font-size:8.4pt;font-weight:700;color:#a3a9b2;padding-bottom:1.6mm;border-bottom:2px solid transparent;margin-bottom:-1px;white-space:nowrap}
.tabs span.on{color:var(--acc);border-color:var(--acc);font-weight:800}
.ch{display:flex;align-items:baseline;gap:2.6mm;margin-top:3.6mm}
.ch b{font-size:15pt;color:var(--acc)}.ch span{font-size:13pt;font-weight:800;color:var(--acc)}
.ch em{font-style:normal;font-size:8.4pt;font-weight:700;color:#6b7480;margin-left:2mm}
h2{margin-top:1.6mm;font-size:18pt;line-height:1.4;font-weight:700;letter-spacing:-.035em}
h2 b{color:var(--acc);font-weight:800}
.lead{margin-top:2.4mm;display:flex;gap:9mm;font-size:9.2pt;line-height:1.55;color:#3f4854;padding-bottom:3.6mm;border-bottom:1.2px solid var(--ink)}
.lead span{display:flex;gap:2.4mm}.lead b{color:var(--ink);white-space:nowrap}
.body{flex:1;min-height:0;display:grid;gap:7mm;margin-top:5mm}
.col{display:flex;flex-direction:column;gap:4.5mm;min-height:0}
.blk{display:flex;flex-direction:column;min-height:0}
.blk.grow{flex:1}
.bt{font-size:10pt;font-weight:800;padding-bottom:1.8mm;border-bottom:1.2px solid var(--ink);margin-bottom:2.6mm}
.bt.dark{background:var(--ink);color:#fff;border:0;padding:1.8mm 3mm}
.foot{position:absolute;right:16mm;bottom:5mm;font-size:7pt;font-weight:700;color:#6b7480}
/* steps */
.st{display:flex;flex-direction:column;gap:2mm}
.st .r{display:grid;grid-template-columns:8mm 30mm 1fr 34mm;align-items:center;gap:3mm;border:1px solid var(--hair);padding:2.2mm 3mm}
.st .n{width:7mm;height:7mm;border-radius:50%;background:var(--acc);color:#fff;font-size:8pt;font-weight:800;display:flex;align-items:center;justify-content:center}
.st .t{font-size:9.6pt;font-weight:800}.st .t small{display:block;font-size:7.4pt;color:var(--gray);font-weight:600;margin-top:.6mm}
.st .d{font-size:8.2pt;color:var(--body);border-left:1px solid var(--hair);padding-left:3mm}
.st .g{background:var(--soft);color:var(--acc);font-size:8pt;font-weight:800;text-align:center;padding:2mm 1mm}
/* compare */
.cp .h,.cp .r{display:grid;grid-template-columns:1fr 6mm 1fr;align-items:center;gap:2mm}
.cp .h{font-size:7.8pt;color:var(--gray);font-weight:700;text-align:center;margin-bottom:1mm}
.cp .k{font-size:7.4pt;color:var(--gray);margin:1.6mm 0 .8mm}
.cp .a{border:1px solid var(--hair);background:var(--tint);font-size:8.2pt;text-align:center;padding:2mm}
.cp .z{border:1.4px solid var(--acc);font-size:8.4pt;font-weight:800;color:var(--acc);text-align:center;padding:2mm}
.cp .ar{color:var(--acc2);text-align:center;font-size:9pt}
/* kpis */
.kp{display:grid;border:1.4px solid var(--ink)}
.kp div{text-align:center;padding:3mm 1mm;border-right:1px solid var(--hair);border-bottom:1px solid var(--hair)}
.kp b{display:block;font-size:15pt;color:var(--acc);letter-spacing:-.02em}
.kp span{font-size:7.6pt;color:var(--body)}
/* table */
table{width:100%;border-collapse:collapse;font-size:8.2pt}
th{background:var(--ink);color:#fff;font-weight:700;padding:2.2mm 2.4mm;text-align:left}
td{padding:2.2mm 2.4mm;border-bottom:1px solid var(--hair)}
tr:nth-child(even) td{background:var(--tint)}
td.c,th.c{text-align:center}td.v{text-align:right;color:var(--acc);font-weight:800}
.dot{color:var(--acc);font-size:10pt}
/* cycle */
.cy{display:flex;justify-content:space-between;position:relative;padding-top:2mm}
.cy:before{content:'';position:absolute;left:4%;right:4%;top:4.6mm;height:1.2mm;background:#c9d3e3}
.cy div{flex:1;text-align:center;position:relative}
.cy i{display:block;width:5mm;height:5mm;border-radius:50%;margin:0 auto 2mm;background:#fff;border:2px solid var(--acc2)}
.cy i.on{background:var(--acc);border-color:var(--acc)}
.cy em{font-style:normal;display:block;font-size:7.6pt;font-weight:800;color:var(--acc)}
.cy b{display:block;font-size:9pt;margin:.6mm 0}.cy span{font-size:7.2pt;color:var(--body)}
/* bars */
.br .r{display:grid;grid-template-columns:30mm 1fr 18mm;align-items:center;gap:2.5mm;margin-bottom:2.6mm}
.br .l{font-size:8.2pt;font-weight:700}.br .l small{display:block;font-size:7pt;color:var(--gray);font-weight:600}
.br .tr{display:flex;flex-direction:column;gap:.8mm}
.br .bf,.br .af{height:4mm;font-size:6.8pt;font-weight:800;display:flex;align-items:center;padding-left:1.6mm;white-space:nowrap}
.br .bf{background:#dfe5ee;color:var(--body)}.br .af{background:var(--acc);color:#fff}
.br .dl{font-size:10pt;font-weight:800;color:var(--acc);text-align:right}
/* flow */
.fl{display:flex;gap:1.2mm}
.fl div{flex:1;background:var(--soft);text-align:center;padding:3mm 2mm;clip-path:polygon(0 0,92% 0,100% 50%,92% 100%,0 100%,8% 50%)}
.fl div:first-child{clip-path:polygon(0 0,92% 0,100% 50%,92% 100%,0 100%)}
.fl b{display:block;font-size:9pt;color:var(--acc)}.fl span{font-size:7.4pt;color:var(--body)}
/* image */
.im{flex:1;min-height:30mm;border:1px solid var(--hair);background:var(--tint);display:flex;align-items:center;justify-content:center;overflow:hidden}
.im img{width:100%;height:100%;object-fit:contain}
.im p{font-size:8pt;color:var(--gray)}
.cap{font-size:7.2pt;color:var(--gray);margin-top:1.2mm}
/* note / list */
.nt{background:var(--ink);color:#fff;font-size:9pt;font-weight:700;padding:2.6mm 3.4mm}
.nt i{font-style:normal;color:#9bb6df;margin-right:3mm}
.nt b{color:#9bb6df}
.ls{display:flex;flex-direction:column;gap:1.6mm}
.ls div{border:1px solid var(--hair);padding:2.2mm 3mm;font-size:8.4pt}
.ls div b{display:block;font-size:9.2pt;margin-bottom:.6mm}
.ls div span{color:var(--body)}
/* grow:true block fills the rest of its column */
.blk.grow>.im{flex:1}
.st,.ls{display:flex;flex-direction:column}
/* cover / closing */
.cover{justify-content:center;padding:0 24mm}
.cover .kk{font-size:10pt;font-weight:800;color:var(--acc);letter-spacing:.12em}
.cover h1{font-size:30pt;line-height:1.35;font-weight:700;letter-spacing:-.04em;margin:5mm 0 6mm}
.cover h1 b{color:var(--acc);font-weight:800}
.cover p{font-size:10.5pt;line-height:1.75;color:var(--body);max-width:180mm}
.cover .nm{margin-top:14mm;font-size:12pt;font-weight:800}
.cover .nm span{font-weight:600;color:var(--gray);font-size:9pt;margin-left:3mm}
.cover .ln{position:absolute;left:24mm;right:24mm;bottom:22mm;border-top:1.2px solid var(--ink)}
"""


def blk_steps(b):
    rows = ''.join('<div class="r"><div class="n">%02d</div><div class="t">%s<small>%s</small></div><div class="d">%s</div><div class="g">%s</div></div>'
                   % (i + 1, E(s['title']), E(s.get('period', '')), rich(s.get('desc', '')), rich(s.get('tag', '')))
                   for i, s in enumerate(b['items']))
    return '<div class="st">%s</div>' % rows


def blk_compare(b):
    h = '<div class="h"><span>%s</span><span></span><span>%s</span></div>' % (E(b.get('before', '기존')), E(b.get('after', '개편 후')))
    rows = ''.join('<div class="k">%s</div><div class="r"><div class="a">%s</div><div class="ar">▶</div><div class="z">%s</div></div>'
                   % (E(r[0]), rich(r[1]), rich(r[2])) for r in b['rows'])
    return '<div class="cp">%s%s</div>' % (h, rows)


def blk_kpis(b):
    n = b.get('cols', 3)
    cells = ''.join('<div><b>%s</b><span>%s</span></div>' % (E(v), E(l)) for v, l in b['items'])
    return '<div class="kp" style="grid-template-columns:repeat(%d,1fr)">%s</div>' % (n, cells)


def blk_table(b):
    def cell(v, tag, j):
        sym = {'●': '<span class="dot">●</span>', '◐': '<span class="dot">◐</span>', '-': '–'}
        cls = ' class="c"' if j > 0 and b.get('center') else (' class="v"' if j > 0 and b.get('value') else '')
        return '<%s%s>%s</%s>' % (tag, cls, sym.get(v, rich(v)), tag)
    head = '<tr>%s</tr>' % ''.join(cell(h, 'th', j) for j, h in enumerate(b['head']))
    body = ''.join('<tr>%s</tr>' % ''.join(cell(v, 'td', j) for j, v in enumerate(r)) for r in b['rows'])
    return '<table>%s%s</table>' % (head, body)


def blk_cycle(b):
    on = set(b.get('on', []))
    return '<div class="cy">%s</div>' % ''.join(
        '<div><i class="%s"></i><em>%s</em><b>%s</b><span>%s</span></div>' % ('on' if i in on else '', E(m), E(t), E(d))
        for i, (m, t, d) in enumerate(b['items']))


def blk_bars(b):
    out = []
    for r in b['rows']:  # label, sub, before_value, after_value, before_text, after_text, delta
        lab, sub, bv, av, bt, at, dl = r
        mx = max(bv, av) or 1
        out.append('<div class="r"><div class="l">%s<small>%s</small></div><div class="tr"><div class="bf" style="width:%.0f%%">%s</div>'
                   '<div class="af" style="width:%.0f%%">%s</div></div><div class="dl">%s</div></div>'
                   % (E(lab), E(sub), max(bv / mx * 100, 18), E(bt), max(av / mx * 100, 18), E(at), E(dl)))
    return '<div class="br">%s</div>' % ''.join(out)


def blk_flow(b):
    return '<div class="fl">%s</div>' % ''.join('<div><b>%s</b><span>%s</span></div>' % (E(t), E(d)) for t, d in b['items'])


def blk_image(b):
    inner = '<img src="%s">' % E(b['src']) if b.get('src') else '<p>%s</p>' % E(b.get('placeholder', '스크린샷 자리'))
    cap = '<div class="cap">%s</div>' % E(b['caption']) if b.get('caption') else ''
    return '<div class="im">%s</div>%s' % (inner, cap)


def blk_note(b):
    return '<div class="nt"><i>%s</i>%s</div>' % (E(b.get('label', '성과')), rich(b['text']))


def blk_list(b):
    return '<div class="ls">%s</div>' % ''.join('<div><b>%s</b><span>%s</span></div>' % (E(t), rich(d)) for t, d in b['items'])


BLOCKS = {k[4:]: v for k, v in globals().items() if k.startswith('blk_')}


def block(b):
    title = ''
    if b.get('title'):
        title = '<div class="bt%s">%s</div>' % (' dark' if b.get('dark') else '', E(b['title']))
    return '<div class="blk%s">%s%s</div>' % (' grow' if b.get('grow') else '', title, BLOCKS[b['type']](b))


def page(p, deck, no):
    if p['kind'] == 'cover':
        return ('<section class="page cover"><div class="kk">%s</div><h1>%s</h1><p>%s</p><div class="nm">%s<span>%s</span></div><div class="ln"></div></section>'
                % (E(p.get('kicker', 'PORTFOLIO')), rich(p['title']).replace('\n', '<br>'), rich(p.get('desc', '')),
                   E(deck['name']), E(p.get('sub', ''))))
    if p['kind'] == 'closing':
        return ('<section class="page cover"><div class="kk">%s</div><h1>%s</h1><p>%s</p><div class="ln"></div></section>'
                % (E(p.get('kicker', 'THANK YOU')), rich(p['title']).replace('\n', '<br>'), rich(p.get('desc', '')).replace('\n', '<br>')))
    chs = deck['chapters']
    tabs = ''.join('<span class="%s">%s</span>' % ('on' if c == p['chapter'] else '', E(c)) for c in chs)
    num = chs.index(p['chapter'])
    numtxt = '<b>%02d</b>' % num if num else ''
    cols = p['columns']
    widths = p.get('widths', ' '.join(['1fr'] * len(cols)))
    body = ''.join('<div class="col">%s</div>' % ''.join(block(b) for b in c) for c in cols)
    return ('<section class="page"><div class="tabs">%s</div><div class="ch">%s<span>%s</span><em>%s</em></div>'
            '<h2>%s</h2><div class="lead"><span><b>배경</b>%s</span><span><b>내 역할</b>%s</span></div>'
            '<div class="body" style="grid-template-columns:%s">%s</div><div class="foot">%d</div></section>'
            % (tabs, numtxt, E(p['chapter']), E(p.get('meta', '')), rich(p['title']), E(p.get('background', '')),
               E(p.get('role', '')), widths, body, no))


def build(deck):
    pages = ''.join(page(p, deck, i + 1) for i, p in enumerate(deck['pages']))
    return '<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>%s</body></html>' % (
        E(deck['name']), CSS, pages)


if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    deck = json.load(open(src, encoding='utf-8'))
    open(out, 'w', encoding='utf-8').write(build(deck))
    print('HTML:', out, '(%d pages)' % len(deck['pages']))
