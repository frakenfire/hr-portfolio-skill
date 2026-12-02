# -*- coding: utf-8 -*-
"""
HTML 포트폴리오 → PDF → 검수용 PNG.

사용법:
    python render.py input.html [output.pdf] [--png] [--dpi 150]

핵심:
  - 사용자 Chrome이 켜져 있으면 기본 프로필이 잠겨 --print-to-pdf가 조용히 no-op 된다.
    그래서 항상 임시 --user-data-dir(격리 프로필)로 렌더한다.
  - --virtual-time-budget 으로 Pretendard 웹폰트 로드를 기다린다(폰트 폴백 방지).
  - --png 를 주면 pymupdf(fitz)로 전 페이지를 PNG로 떨궈 레이아웃 검수에 쓴다.

의존성: Chrome/Chromium, (PNG 검수 시) pymupdf  →  pip install pymupdf
"""
import os, sys, shutil, tempfile, subprocess, argparse

for _s in (sys.stdout, sys.stderr):  # 윈도 파이프에서도 한글이 깨지지 않게
    try:
        _s.reconfigure(encoding='utf-8')
    except Exception:
        pass

def find_chrome():
    cands = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        shutil.which("chrome"), shutil.which("google-chrome"),
        shutil.which("chromium"), shutil.which("chromium-browser"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for c in cands:
        if c and os.path.exists(c):
            return c
    raise SystemExit("Chrome/Chromium 실행 파일을 찾지 못했습니다. 경로를 직접 지정하세요.")

def render(html, pdf, dpi=150, make_png=False):
    html = os.path.abspath(html)
    pdf = os.path.abspath(pdf)
    chrome = find_chrome()
    profile = tempfile.mkdtemp(prefix="cr_render_")
    url = "file:///" + html.replace("\\", "/")
    try:
        subprocess.run([
            chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-first-run",
            "--user-data-dir=" + profile, "--virtual-time-budget=12000",
            "--no-pdf-header-footer", "--print-to-pdf=" + pdf, url,
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    if not os.path.exists(pdf):
        raise SystemExit("PDF가 생성되지 않았습니다. 다른 Chrome 창을 닫고 다시 시도하세요.")
    print("PDF:", pdf)
    if make_png:
        import fitz
        outdir = os.path.splitext(pdf)[0] + "_png"
        os.makedirs(outdir, exist_ok=True)
        doc = fitz.open(pdf)
        for i in range(doc.page_count):
            doc[i].get_pixmap(dpi=dpi).save(os.path.join(outdir, "p%02d.png" % i))
        print("PNG:", outdir, "(%d pages)" % doc.page_count)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("pdf", nargs="?")
    ap.add_argument("--png", action="store_true", help="검수용 PNG도 생성")
    ap.add_argument("--dpi", type=int, default=150)
    a = ap.parse_args()
    out = a.pdf or (os.path.splitext(a.html)[0] + ".pdf")
    render(a.html, out, dpi=a.dpi, make_png=a.png)
