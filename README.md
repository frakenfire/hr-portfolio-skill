# HR Portfolio Skill

이직 준비하면서 Claude와 함께 만든 **24쪽 HR 포트폴리오**를 그대로 스킬로 만들었습니다.
컨설팅 덱 스타일의 도식과 레이아웃은 그대로 두고, 이름·회사·숫자만 가상으로 바꿔 템플릿으로 올렸습니다.
Claude Code에 넣고 "내 경력으로 포트폴리오 만들어줘"라고 하면 페이지를 골라 글자만 바꿔 같은 품질의 PDF를 만듭니다.

![미리보기](docs/preview.png)

> 화면의 인물·회사·숫자는 모두 가상입니다. 전체 24쪽은 [`template/portfolio_template.pdf`](template/portfolio_template.pdf)

## 들어 있는 것
| 파일 | 하는 일 |
|---|---|
| `template/portfolio_template.html` | 24쪽 템플릿. 표지, 프로필, 경영기획, 채용, 온보딩, 평가·보상, 조직문화, HR 운영, 대외활동, 마무리 |
| `references/page_catalog.md` | 쪽마다 어떤 도식인지, 어떤 경험에 맞는지 |
| `references/copy_rules.md` | AI 티 안 나게 쓰는 문구 규칙 (제목·배경·역할, 빼야 할 표현, 숫자) |
| `references/job_sites.md` | 포트폴리오에 맞춰 이력서·채용 사이트를 정리하는 순서 |
| `scripts/pagetext.py` | 페이지 고르기, 페이지별 글자 꺼내기·바꾸기 |
| `scripts/render.py` | HTML → PDF(+검수용 PNG) |
| `scripts/numcheck.py` | 포트폴리오와 이력서 문구의 숫자가 다른 곳 찾기 |
| `SKILL.md` | Claude Code 스킬 정의 |

## 도식 예
- 인건비 재원 배분 흐름(생키), 운영 사이클, 선순환 고리
- 직무급 페이밴드 표와 호봉 상승 곡선, 승진 포인트 계단 그래프
- G·L 이중 트랙 경력 경로, 개편 전·후 조직도
- 고충·징계 처리 스윔레인, AI 에이전트 입출력 구조
- 기존 → 개편 비교, 전후 막대, 성과 숫자판

## Claude Code에서 쓰기
이 저장소를 `~/.claude/skills/hr-portfolio-skill/`에 받아 두고 이렇게 말하면 됩니다.

> 내 이력서랑 성과 자료로 HR 포트폴리오 만들어줘. 다 만들면 이력서 숫자랑도 맞춰줘.

직접 돌릴 때:
```bash
python scripts/pagetext.py pick template/portfolio_template.html 1,2,4,11,13,24 my.html   # 쓸 페이지 고르기
python scripts/pagetext.py dump my.html texts.json                                     # 글자 꺼내기
python scripts/pagetext.py apply my.html edits.json my.html                            # 글자 바꾸기
python scripts/render.py my.html my.pdf --png                                          # PDF 만들기
python scripts/numcheck.py my.html resume.txt                                          # 숫자 대조
```
필요한 것: Python 3.8+, Chrome 또는 Chromium (PNG 검수는 `pip install pymupdf`).

## 만들면서 남긴 규칙
- 제목은 성과나 핵심 업무, 배경은 문제만, 내 역할은 내가 한 일만
- "연결", "고도화", "선순환", "시너지" 같은 말은 무엇을, 얼마나, 어떻게로 바꿔 쓰기
- 숫자·기간은 포트폴리오, 이력서, 채용 사이트 세 곳에서 하나로 맞추기
- 사진은 자르지 않고 크게, 페이지 아래가 비면 문장 대신 도식으로 채우기

---

**English summary** — A Claude Code skill built from a real 24-page, consulting-style HR portfolio (A4 landscape, Korean). The design is kept as-is and all names, companies and numbers are replaced with fictional data. Pick the pages that fit your experience, swap in your text, render to PDF, and cross-check the numbers against your resume.

## License
MIT
