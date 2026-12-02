# -*- coding: utf-8 -*-
"""렌더된 PDF의 페이지마다 '얼마나 알차게 찼는지'를 잰다.

    python scripts/qa.py my.pdf            # 표로 출력, 문제 페이지는 ! 표시
    python scripts/qa.py my.pdf --png out/ # 문제 구역을 빨갛게 칠한 PNG도 저장

잰 것 (본문 = 머리 구분선 아래 ~ 쪽번호 위)
- bottom  : 본문 맨 아래 빈 띠 비율. 10% 넘으면 아래가 비어 보임
- gap     : 본문 안 가장 큰 가로 빈 띠 비율. 9% 넘으면 행 사이가 뜸
- ink     : 본문에서 글·선·면이 차지한 비율. 실제 포트폴리오는 10~36%. 7% 밑이면 휑함, 40% 넘으면 빽빽함
- lcol/rcol: 왼쪽·오른쪽 절반 각각의 아래 빈 띠(한쪽만 짧은 열 찾기)
숫자는 판단 보조일 뿐이다. 마지막 판단은 PNG를 직접 보고 한다.
"""
import sys

for _s in (sys.stdout, sys.stderr):  # 윈도 파이프에서도 한글이 깨지지 않게
    try:
        _s.reconfigure(encoding='utf-8')
    except Exception:
        pass

import fitz  # pymupdf


def rows_ink(pix, x0, x1, y0, y1, thr=235):
    """각 가로줄에 흰색이 아닌 픽셀이 있는지."""
    w, n, s = pix.width, pix.n, pix.samples
    out = []
    for y in range(y0, y1):
        base = y * w * n
        ink = 0
        for x in range(x0, x1, 2):
            i = base + x * n
            if s[i] < thr or s[i + 1] < thr or s[i + 2] < thr:
                ink += 1
        out.append(ink)
    return out


def bands(flags):
    """연속된 빈 줄 구간들 (시작, 길이)."""
    res, start = [], None
    for i, f in enumerate(flags + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            res.append((start, i - start))
            start = None
    return res


def check(pdf, png_dir=None):
    doc = fitz.open(pdf)
    print('쪽  bottom   gap   ink  lcol  rcol  판단')
    bad = 0
    for pno, page in enumerate(doc):
        pix = page.get_pixmap(dpi=60)
        W, H = pix.width, pix.height
        # 머리 구분선: 위 35% 안에서 가로로 가장 긴 진한 줄
        best, by = 0, int(H * 0.25)
        for y in range(int(H * 0.12), int(H * 0.38)):
            row = rows_ink(pix, int(W * .05), int(W * .95), y, y + 1, 170)[0]
            if row > best:
                best, by = row, y
        if best < W * 0.3:  # 표지·마무리 같은 페이지는 건너뜀
            print('%2d   (표지·마무리, 건너뜀)' % (pno + 1))
            continue
        y0, y1 = by + 4, int(H * 0.925)  # 쪽번호 줄은 뺌
        x0, x1 = int(W * 0.05), int(W * 0.95)
        full = rows_ink(pix, x0, x1, y0, y1)
        empty = [v == 0 for v in full]
        h = float(y1 - y0)
        last = max((i for i, v in enumerate(full) if v), default=0)
        bottom = (len(full) - 1 - last) / h
        inner = [b for b in bands(empty[:last]) if b[0] > 3]
        gap = max((b[1] for b in inner), default=0) / h
        ink = sum(full) / float(len(full) * ((x1 - x0) / 2))
        mid = (x0 + x1) // 2
        lc = rows_ink(pix, x0, mid, y0, y1)
        rc = rows_ink(pix, mid, x1, y0, y1)
        lb = (len(lc) - 1 - max((i for i, v in enumerate(lc) if v), default=0)) / h
        rb = (len(rc) - 1 - max((i for i, v in enumerate(rc) if v), default=0)) / h
        notes = []
        if bottom > 0.10:
            notes.append('아래 빔')
        if gap > 0.09:
            notes.append('행 사이 뜸')
        if ink < 0.07:
            notes.append('휑함')
        if ink > 0.40:
            notes.append('빽빽함')
        if abs(lb - rb) > 0.12:
            notes.append('%s 열이 짧음' % ('왼쪽' if lb > rb else '오른쪽'))
        bad += bool(notes)
        print('%2d  %5.0f%% %5.0f%% %4.0f%% %4.0f%% %4.0f%%  %s%s' % (
            pno + 1, bottom * 100, gap * 100, ink * 100, lb * 100, rb * 100, '! ' if notes else 'ok ', ', '.join(notes)))
        if png_dir and notes:
            import os
            os.makedirs(png_dir, exist_ok=True)
            big = page.get_pixmap(dpi=90)
            sc = big.height / float(H)
            pg = fitz.open()
            p2 = pg.new_page(width=big.width, height=big.height)
            p2.insert_image(p2.rect, pixmap=big)
            red = (0.85, 0.15, 0.15)
            if bottom > 0.10:
                p2.draw_rect(fitz.Rect(x0 * sc, (y0 + last) * sc, x1 * sc, y1 * sc), color=red, fill=red, fill_opacity=0.15)
            for s0, ln in inner:
                if ln / h > 0.09:
                    p2.draw_rect(fitz.Rect(x0 * sc, (y0 + s0) * sc, x1 * sc, (y0 + s0 + ln) * sc), color=red, fill=red, fill_opacity=0.15)
            p2.get_pixmap(dpi=72).save(os.path.join(png_dir, 'qa_p%02d.png' % (pno + 1)))
    print('문제 페이지 %d개' % bad)
    return bad


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    png = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None
    check(sys.argv[1], png)
