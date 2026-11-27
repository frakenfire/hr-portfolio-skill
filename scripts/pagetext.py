# -*- coding: utf-8 -*-
"""템플릿의 글자를 페이지 단위로 꺼내고 바꾼다. 디자인(도식 좌표·CSS)은 건드리지 않는다.

  python scripts/pagetext.py dump  template/portfolio_template.html texts.json
  python scripts/pagetext.py apply template/portfolio_template.html edits.json my.html
  python scripts/pagetext.py pick  my.html 1,2,4,11,24 my_short.html

dump : {"1": ["글자", ...], "2": [...]}  페이지별 글자 목록(중복 제거)
apply: {"4": [["옛 글자", "새 글자"], ...]}  해당 페이지 안의 글자 칸(>옛<)만 바꿈. 못 찾은 것은 MISS로 알려 줌
pick : 남길 페이지 번호만 골라 새 파일로 저장(쪽 번호는 직접 고칠 것)
"""
import json, re, sys

SEC = re.compile(r'<section\b.*?</section>', re.S)


def load(p):
    return open(p, encoding='utf-8').read()


def save(p, s):
    open(p, 'w', encoding='utf-8').write(s)


def texts(sec):
    return list(dict.fromkeys(x.strip() for x in re.findall(r'>([^<>]+)<', sec) if x.strip()))


def main(cmd, src, *rest):
    s = load(src)
    secs = SEC.findall(s)
    if cmd == 'dump':
        save(rest[0], json.dumps({str(i + 1): texts(x) for i, x in enumerate(secs)}, ensure_ascii=False, indent=1))
        print('%d pages -> %s' % (len(secs), rest[0]))
    elif cmd == 'apply':
        edits, miss = json.load(open(rest[0], encoding='utf-8')), 0
        for k, pairs in edits.items():
            i = int(k) - 1
            sec = secs[i]
            for old, new in pairs:
                pat = re.compile(r'>(\s*)%s(\s*)<' % re.escape(old))
                if not pat.search(sec):
                    print('MISS p%s: %s' % (k, old))
                    miss += 1
                    continue
                sec = pat.sub(lambda m: '>' + m.group(1) + new + m.group(2) + '<', sec)
            s = s.replace(secs[i], sec, 1)
            secs[i] = sec
        save(rest[1], s)
        print('saved', rest[1], '(miss %d)' % miss)
    elif cmd == 'pick':
        keep = [int(x) for x in rest[0].split(',')]
        head, tail = s[:s.index(secs[0])], s[s.index(secs[-1]) + len(secs[-1]):]
        save(rest[1], head + '\n'.join(secs[i - 1] for i in keep) + tail)
        print('kept', keep)


if __name__ == '__main__':
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
