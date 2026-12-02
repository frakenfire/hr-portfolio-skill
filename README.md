# HR Portfolio Skill

**이력서와 자기소개서를 주면, 컨설팅 덱 수준의 포트폴리오로 구체화해 주는 Claude Code 스킬입니다.**

이직 준비하면서 Claude와 함께 24쪽 HR 포트폴리오를 만들었고, 그 과정을 그대로 스킬로 옮겼습니다.
이력서 문장을 옮겨 적는 템플릿이 아닙니다. 경험마다 무엇이 문제였고 무엇을 판단해 어떻게 바꿨는지 구체화하고, 내용의 모양에 맞는 도식을 매번 새로 고릅니다. 그리고 실제 포트폴리오 수준이 나올 때까지 스스로 재고 고칩니다.

![미리보기](docs/preview.png)

> 화면의 인물·회사·숫자는 모두 가상입니다. 입력 예시 [`examples/resume_sample.md`](examples/resume_sample.md) → 결과 [`examples/sample.pdf`](examples/sample.pdf) · 원본 디자인 24쪽 [`docs/ref/`](docs/ref)

## 어떻게 일하나
1. **이력서를 구체화**:
   - 경험 목록을 뽑고, 문장을 문제·판단·한 일·결과로 쪼갭니다.
   - 빠진 숫자와 구조(규모, 개선 전 값, 단계, 관여한 주체, 증빙 화면)는 경험별로 묶어 한 번에 묻습니다.
   - 없는 숫자는 지어내지 않습니다.
2. **기획과 검토**:
   - 페이지마다 주장, 증거, 5초 안에 보일 것을 정하고, ASCII 와이어프레임으로 배치를 먼저 보여 줍니다.
   - 누구 포트폴리오에나 붙일 수 있는 배치면 다시 짭니다.
3. **내용 모양대로 그리기**:
   - 단계는 타임라인, 전후는 막대, 배분은 흐름 띠, 누가 무엇을은 조직도·시스템 구조, 두 기준은 2×2로 그립니다.
   - 자주 쓰는 모양 28종을 미리 만들어 두었고, 맞지 않으면 SVG로 직접 그립니다.
4. **레이아웃 점검(두 번째 패스)**: 가장 흔한 실수를 경고로 잡습니다.
   - 잡는 것: 휑함, 아래 빔, 한쪽 열만 짧음, 블록을 키워 빈 곳을 가린 상자, 글자 눌림, 같은 도표 반복
   - 블록을 키워 빈 곳을 가리지 않고, 증거(숫자판·표·화면·원칙)를 더해 고칩니다.
5. **완성 기준까지 반복**:
   - 경고 0건이 될 때까지 고칩니다.
   - 모든 페이지가 구조, 결과, 기준 세 겹을 갖췄는지 봅니다.
   - 원본 페이지와 나란히 봐도 뒤지지 않을 때까지 고칩니다.
6. **마무리**: AI 말투를 걷어내고, 이력서·채용 사이트와 숫자를 맞춥니다.

## 들어 있는 것
| 파일 | 내용 |
|---|---|
| `SKILL.md` | 역할, 원칙, 작업 순서 (Claude가 처음 읽는 파일) |
| `references/from_resume.md` | 이력서·자소서 → 경험 목록 → 네 칸 쪼개기 → 묶어서 묻기 → 페이지 고르기 |
| `references/design.md` | 한 장 = 주장 하나, 정보 모양별 시각화, 그리드·위계, 알차게 채우는 순서, AI 티 목록, 실제 페이지 해부 |
| `references/planning.md` | 기획표·와이어프레임 양식, 경험·직무별 시작점(HR 외 마케팅·영업·PM·재무·운영) |
| `references/components.md` | 도식 헬퍼 28종 필드, 높이 규칙, 직접 그리기(`raw`) |
| `references/copy_rules.md` | 제목·배경·역할 쓰는 법, 빼야 할 표현 |
| `references/job_sites.md` | 포트폴리오에 맞춰 이력서·채용 사이트 정리 |
| `scripts/build.py` | deck.json → HTML. 레이아웃·반복 경고 |
| `scripts/render.py` | HTML → PDF + 검수용 PNG |
| `scripts/qa.py` | 렌더한 페이지의 빈 곳·밀도 측정, 문제 구역 표시 |
| `scripts/numcheck.py` | 포트폴리오와 이력서 숫자 대조 |
| `docs/ref/` | 원본 24쪽 화면(가상 데이터), 목표 품질 |

## 써 보기
Claude Code에서 이 저장소를 `~/.claude/skills/hr-portfolio-skill/`에 받아 두고 이력서·자기소개서 파일을 함께 주면서:

> 이 이력서랑 자소서로 포트폴리오 만들어줘. 다 만들면 이력서 숫자랑도 맞춰줘.

직접 돌릴 때:
```bash
python scripts/build.py examples/sample.json my.html     # 레이아웃 경고 0건이 목표
python scripts/render.py my.html my.pdf --png
python scripts/qa.py my.pdf --png qa/
python scripts/numcheck.py my.html examples/resume_sample.md
```
필요한 것: Python 3.8+, Chrome 또는 Chromium, `pip install pymupdf`.

## 경고 예시
```
warn: page 8 1행 1열 아래 147px 빔 (옆 열보다 짧음) -> 이 열에 패널을 쌓거나 열 비율을 바꾸세요
warn: page 5 블록이 내용보다 크게 늘어남 1곳 [system] -> 내용을 더하거나 그 칸을 줄이고 다른 패널을 두세요
warn: deck page 2·3 큰 도식이 연달아 같음 (hub) -> 둘 중 하나를 다른 형태로
레이아웃 경고 3건 (0건이 될 때까지 고치기)
```

## 참고한 것
스킬 구조는 Anthropic 공개 스킬(frontend-design, canvas-design, pptx, skill-creator)의 방식을 따랐습니다. 역할과 판단 기준을 먼저 쓰고, 기획 → 검토 → 제작 → 자기 비평 순서로 일하며, 자세한 내용은 참고 파일로 나눴습니다.

---

**English summary** — Give it your resume and cover letter, and this Claude Code skill turns them into a consulting-grade A4 landscape portfolio (Korean). It breaks each experience into problem, judgment, action and result, asks for missing numbers in one batch, picks a fitting diagram for each page instead of reusing the same chart, and keeps measuring and revising (empty space, inflated boxes, repeated layouts) until the pages match the reference quality. Includes a resume number cross-checker.

## License
MIT
