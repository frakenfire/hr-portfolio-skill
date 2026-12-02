# -*- coding: utf-8 -*-
"""이력서·자소서·채용사이트 문구와 포트폴리오의 숫자가 서로 맞는지 대조한다.

    python scripts/numcheck.py examples/sample.html resume.txt [more.txt ...]

첫 파일(포트폴리오 html·json·txt)에 없는 숫자가 나머지 파일에 있으면 '포트폴리오에 없음'으로,
반대도 '이력서에 없음'으로 보여 준다. 연도·날짜·번호 매김은 뺀다.
"""
import re, sys

for _s in (sys.stdout, sys.stderr):  # 윈도 파이프에서도 한글이 깨지지 않게
    try:
        _s.reconfigure(encoding='utf-8')
    except Exception:
        pass

UNIT = r'(?:%p|%|억 원|만 원|억|만|명|개|건|점|주|년|배|시간|일|원|팀|곳)'
NUM = re.compile(r'\d[\d,.]*\s?' + UNIT)


def text_of(path):
    s = open(path, encoding='utf-8').read()
    if path.endswith('.html'):
        s = re.sub(r'<style.*?</style>', ' ', s, flags=re.S)
        s = re.sub(r'<[^>]+>', ' ', s)
    return s


def nums(s):
    out = set()
    for m in NUM.findall(s):
        n = m.replace(' ', '')
        if re.fullmatch(r'(19|20)\d\d년', n):  # 연도
            continue
        out.add(n)
    return out


def main(deck, others):
    d = nums(text_of(deck))
    r = set().union(*(nums(text_of(p)) for p in others))
    only_r, only_d = sorted(r - d), sorted(d - r)
    print('포트폴리오에 없음 (%d): %s' % (len(only_r), ', '.join(only_r) or '-'))
    print('이력서에 없음   (%d): %s' % (len(only_d), ', '.join(only_d) or '-'))
    return 1 if only_r else 0


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2:]))
