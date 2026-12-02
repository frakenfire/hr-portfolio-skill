# HR Portfolio Skill

이직 준비하면서 Claude와 함께 만든 24쪽 HR 포트폴리오를 바탕으로, **컨설팅 덱 수준의 포트폴리오를 설계하는 방법**을 담은 Claude Code 스킬입니다.
도식을 골라 끼우는 템플릿이 아니라, 페이지마다 주장 하나를 정하고 내용의 모양에 맞게 빈틈없이 배치하도록 판단 기준과 도구를 줍니다.

![미리보기](docs/preview.png)

> 화면의 인물·회사·숫자는 모두 가상입니다. 예시: [`examples/sample.pdf`](examples/sample.pdf) · 원본 디자인 24쪽: [`docs/ref/`](docs/ref)

## 어떻게 일하나
1. **내용에서 출발**: 회사·기간·규모, 프로젝트마다 문제·판단·한 일·전후 숫자·증빙 화면을 먼저 받습니다.
2. **기획과 검토**: 페이지마다 주장, 증거, 5초 안에 보일 것을 정하고 ASCII 와이어프레임으로 배치를 먼저 보여 줍니다. 다른 사람 포트폴리오에 그대로 붙여도 될 만큼 일반적인 배치면 다시 짭니다.
3. **제작**: 페이지 머리와 격자는 스크립트가 맞추고, 본문은 내용의 모양(단계, 전후, 배분, 구조, 경로)에 맞게 그립니다. 자주 쓰는 모양은 헬퍼 28종이 있고, 맞지 않으면 SVG로 직접 그립니다.
4. **레이아웃 점검(두 번째 패스)**: 가장 흔한 실수인 '휑함·아래 빔·블록 늘려 채움'을 잡습니다. `build.py`는 빈 곳을 블록을 키워 가리지 않고 그대로 두고 경고하고(아래 빔, 짧은 열, 상자 속 빔, 글자 눌림, 넘침), `qa.py`는 렌더한 PDF에서 빈 띠와 밀도를 잽니다. 경고 0건이 될 때까지 증거 패널을 더하거나 열·행을 다시 짠 뒤, PNG를 직접 봅니다.
5. **마무리**: AI 말투를 걷어내는 문구 점검, 이력서·채용 사이트와 숫자 대조.

## 들어 있는 것
| 파일 | 내용 |
|---|---|
| `SKILL.md` | 역할, 원칙, 작업 순서 (Claude가 처음 읽는 파일) |
| `references/design.md` | 한 장 = 주장 하나, 정보 모양별 시각화, 그리드·위계, 알차게 채우는 순서, AI 티 목록, 실제 페이지 해부 |
| `references/planning.md` | 받을 자료, 기획표·와이어프레임 양식, 경험·직무별 시작점(HR 외 마케팅·영업·PM·재무·운영) |
| `references/components.md` | 도식 헬퍼 28종 필드, 높이 규칙, 직접 그리기(`raw`) |
| `references/copy_rules.md` | 제목·배경·역할 쓰는 법, 빼야 할 표현 |
| `references/job_sites.md` | 포트폴리오에 맞춰 이력서·채용 사이트 정리 |
| `scripts/build.py` | deck.json → HTML (머리·격자·도식, 넘침·눌림 경고) |
| `scripts/render.py` | HTML → PDF + 검수용 PNG |
| `scripts/qa.py` | 페이지별 빈 곳·밀도 측정, 문제 구역 표시 |
| `scripts/numcheck.py` | 포트폴리오와 이력서 숫자 대조 |
| `docs/ref/` | 원본 24쪽 화면(가상 데이터), 목표 품질 |

## 써 보기
Claude Code에서 이 저장소를 `~/.claude/skills/hr-portfolio-skill/`에 받아 두고:

> 내 이력서랑 성과 자료로 포트폴리오 만들어줘. 다 만들면 이력서 숫자랑도 맞춰줘.

직접 돌릴 때:
```bash
python scripts/build.py examples/sample.json my.html
python scripts/render.py my.html my.pdf --png
python scripts/qa.py my.pdf --png qa/
python scripts/numcheck.py my.html my_resume.txt
```
필요한 것: Python 3.8+, Chrome 또는 Chromium, `pip install pymupdf`.

## qa.py 예시
```
쪽  bottom   gap   ink  lcol  rcol  판단
 8      1%    12%   16%    1%    1%  ! 행 사이 뜸
12     12%    12%   18%   12%   12%  ! 아래 빔, 행 사이 뜸
16      1%     3%   18%    2%    1%  ok
```
기준은 실제 24쪽 포트폴리오로 맞췄습니다(23쪽 통과).

## 참고한 것
스킬 구조는 Anthropic 공개 스킬(frontend-design, canvas-design, pptx, skill-creator)의 방식을 따랐습니다. 역할과 판단 기준을 먼저 쓰고, 기획 → 검토 → 제작 → 자기 비평 순서로 일하며, 자세한 내용은 참고 파일로 나눴습니다.

---

**English summary** — A Claude Code skill for designing consulting-grade A4 landscape career portfolios (Korean). It starts from content (one claim per page, evidence, what must be seen in 5 seconds), plans layouts with ASCII wireframes, builds pages with 28 optional diagram helpers or custom SVG, then measures each rendered page for empty bands and density before a visual self-critique. Includes a resume number cross-checker.

## License
MIT
