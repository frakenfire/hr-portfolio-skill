---
name: hr-portfolio-skill
description: >-
  경력 내용을 JSON으로 적으면 컨설팅 덱처럼 보이는 A4 가로 포트폴리오 PDF를 만들고,
  이력서·채용 사이트 문구와 숫자가 맞는지까지 대조한다. "포트폴리오 만들어줘", "경력 포트폴리오 PDF",
  "HR 포트폴리오", "이력 장표", "이직 포트폴리오", "포트폴리오랑 이력서 숫자 맞춰줘" 같은 요청에 쓴다.
---

# HR Portfolio Skill

경력을 `deck.json`에 쓰면 → HTML → PDF로 뽑습니다. 페이지마다 같은 머리(챕터 탭, 제목, 배경, 내 역할)가 붙고, 본문은 블록을 쌓아 만듭니다.

## 파일
- `scripts/build.py` — deck.json → HTML (디자인 전부 이 파일 안 CSS)
- `scripts/render.py` — HTML → PDF(+검수용 PNG). 격리 Chrome 프로필로 렌더
- `scripts/numcheck.py` — 포트폴리오와 이력서·사이트 문구의 숫자 대조
- `examples/sample.json` — 가상 인물 예시 7쪽 (여기서 복사해 시작)
- `references/copy_rules.md` — 문구 규칙 (반드시 읽고 쓸 것)
- `references/job_sites.md` — 이력서·채용 사이트 맞추는 순서

## 작업 순서
1. 사용자에게 경력 자료(이력서, 성과 숫자, 스크린샷)를 받습니다. 숫자는 받은 것만 씁니다.
2. `examples/sample.json`을 복사해 내용을 채웁니다. 한국어가 든 파일은 Write 도구로 씁니다(셸 heredoc은 깨질 수 있음).
3. `references/copy_rules.md` 기준으로 제목·배경·역할을 점검합니다.
4. 빌드와 렌더:
   ```
   python scripts/build.py my.json my.html
   python scripts/render.py my.html my.pdf --png
   ```
5. `my_png/`의 PNG를 전부 열어 잘림·겹침·빈 공간을 확인하고 고칩니다.
6. 이력서·사이트 문구가 있으면 `python scripts/numcheck.py my.html resume.txt`로 숫자를 대조하고 `references/job_sites.md` 순서로 맞춥니다.

## deck.json 구조
```json
{ "name": "이름", "chapters": ["PROFILE", "채용", ...],
  "pages": [
    {"kind": "cover", "title": "첫 줄\n**강조** 둘째 줄", "desc": "...", "sub": "..."},
    {"kind": "page", "chapter": "채용", "meta": "회사 · 기간",
     "title": "... **강조** ...", "background": "문제", "role": "내가 한 일",
     "widths": "1fr 1fr", "columns": [[블록, 블록], [블록]]},
    {"kind": "closing", "title": "...", "desc": "..."} ] }
```

## 블록
| type | 용도 | 필드 |
|---|---|---|
| `steps` | 추진 과정, 단계별 흐름 | items: [{title, period, desc, tag}] |
| `compare` | 기존 → 개편 후 | rows: [[항목, 기존, 개편]] |
| `kpis` | 큰 숫자 성과판 | cols, items: [[값, 이름]] |
| `table` | 표, ●◐– 매트릭스 | head, rows, center 또는 value |
| `cycle` | 월·주 단위 운영 사이클 | items: [[시점, 이름, 설명]], on: [강조 인덱스] |
| `bars` | 전후 비교 막대 | rows: [[이름, 부제, 전값, 후값, 전글, 후글, 변화]] |
| `flow` | 화살표 연결 구조 | items: [[이름, 설명]] |
| `image` | 스크린샷·사진 | src 또는 placeholder, caption, grow |
| `note` | 진한 띠 한 줄 결과 | label, text |
| `list` | 원칙·포인트 목록 | items: [[제목, 설명]] |

공통: `title`(블록 제목), `dark:true`(진한 제목 띠), `grow:true`(남는 높이 채우기). 텍스트 안 `**굵게**`는 파란 강조.

## 함정
- PDF가 안 바뀜 → Chrome이 켜져 있어 프로필이 잠긴 것. `render.py`는 임시 프로필을 써서 피합니다.
- 페이지 아래가 빔 → `image`에 `grow:true`를 주거나 `list`를 더합니다. 블록을 억지로 늘이지 않습니다.
- 한 페이지에 넘치면 블록을 줄입니다(`.page`는 넘치는 부분을 잘라냄).
