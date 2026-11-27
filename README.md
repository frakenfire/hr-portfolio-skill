# HR Portfolio Skill

이직 준비하면서 Claude와 함께 만든 **24쪽 HR 포트폴리오의 디자인을 도식 단위로 쪼개 데이터로 그리게** 만든 Claude Code 스킬입니다.
내 경력과 성과를 넣으면 단계 수, 표 행 수, 전후 숫자, 조직 구성에 맞춰 도식이 그려진 PDF가 나옵니다.

![미리보기](docs/preview.png)

> 화면의 인물·회사·숫자는 모두 가상입니다. 예시 전체: [`examples/sample.pdf`](examples/sample.pdf) · 원본 24쪽 디자인: [`template/portfolio_template.pdf`](template/portfolio_template.pdf)

## 내용에 따라 도식이 바뀝니다
단계 3개면 박스 3개, 7개면 7개. 표가 9행이면 9행. 막대 길이는 숫자 비율대로. 스윔레인·배분 흐름도 주체와 그룹 수대로 그려집니다.

![개수 변화 시험](docs/adapt.png)

## 도식 21종
`timeline` 단계 타임라인 · `hub` 기관 목록+허브 · `chevrons` 화살표 체인 · `kpis` 성과 숫자판 · `stats` 숫자 상자 ·
`barcards` 전후 막대 카드 · `vbars` 전후 가로 막대 · `compare` 기존→개편 · `cycle` 운영 사이클 · `table` 표·●◐ 매트릭스 ·
`process` 가로 단계 · `cards` 칸 카드 · `org` 조직도 · `swimlane` 주체×단계 처리 흐름 · `list` 이름표 목록 ·
`alloc` 재원 배분 흐름(생키) · `quad` 2×2 매트릭스 · `checks` 체크 항목 · `stairs` 계단 그래프 · `career` 경력 카드 · `image` 스크린샷

필드와 조합 예는 [`references/components.md`](references/components.md)에 있습니다.

## 이렇게 씁니다
Claude Code에서 이 저장소를 `~/.claude/skills/hr-portfolio-skill/`에 받아 두고 이렇게 말하면 됩니다.

> 내 이력서랑 성과 자료로 HR 포트폴리오 만들어줘. 다 만들면 이력서 숫자랑도 맞춰줘.

Claude가 경험마다 페이지 기획표를 먼저 보여 주고, `deck.json`을 써서 PDF를 뽑은 뒤 페이지를 하나씩 검수합니다.

직접 돌릴 때:
```bash
python scripts/build.py examples/sample.json my.html     # 내용 -> HTML
python scripts/render.py my.html my.pdf --png             # PDF + 검수용 PNG
python scripts/numcheck.py my.html my_resume.txt          # 이력서와 숫자 대조
```
필요한 것: Python 3.8+, Chrome 또는 Chromium (PNG 검수는 `pip install pymupdf`).

`deck.json` 한 페이지는 이렇게 생겼습니다.
```json
{"chapter": "HR 운영", "meta": "B병원 · 2022.01 – 2023.03",
 "title": "조직 효율화를 통해 **인건비율 51%에서 42%로 개선**",
 "background": "사업 확장 후 인건비 부담 증가", "role": "조직 진단 기준 수립, 단계별 인력 조정",
 "rows": [
   {"cols": [{"type": "barcards", "title": "무엇이 얼마나 줄었나", "items": [
     {"title": "인건비율", "before": 51, "after": 42, "bl": "51%", "al": "42%", "delta": "−9%p"},
     {"title": "팀 수", "before": 51, "after": 41, "bl": "51개", "al": "41개", "delta": "−10개 팀"}]}]},
   {"cols": [{"type": "table", "title": "판단 기준", "head": ["기준", "내용"], "rows": [["유사성", "기능 중복도"], ["필수성", "인증 필수 기능"]]},
             {"type": "list", "title": "단계별 실행", "rows": [["진단", "데이터 분석"], ["통합", "51개 팀을 41개로"]]}]}]}
```

## 만들면서 남긴 규칙
- 제목은 성과나 핵심 업무, 배경은 문제만, 내 역할은 내가 한 일만
- "연결", "고도화", "선순환", "시너지" 같은 말은 무엇을, 얼마나, 어떻게로 바꿔 쓰기
- 숫자·기간은 포트폴리오, 이력서, 채용 사이트 세 곳에서 하나로 맞추기
- 페이지 아래가 비면 문장을 늘리지 말고 도식으로 채우기, 사진은 자르지 않기

---

**English summary** — A Claude Code skill that rebuilds a real 24-page, consulting-style HR portfolio (A4 landscape, Korean) as 21 data-driven diagram types. Describe your experience in `deck.json` and the step counts, table rows, bar lengths, org charts and swimlanes are drawn from your data. Includes a resume number cross-checker and a copywriting guide.

## License
MIT
