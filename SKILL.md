---
name: hr-portfolio-skill
description: >-
  내 경력·성과 내용을 넣으면 그에 맞춰 도식(단계·표·막대·조직도·흐름도)을 그려 컨설팅 덱 스타일 A4 가로
  HR 포트폴리오 PDF를 만들고, 이력서·채용 사이트 숫자까지 맞춘다. "포트폴리오 만들어줘", "HR 포트폴리오",
  "경력 포트폴리오 PDF", "이직 포트폴리오", "포트폴리오 페이지 추가", "포트폴리오랑 이력서 숫자 맞춰줘" 같은 요청에 쓴다.
---

# HR Portfolio Skill

실제 이직용 24쪽 포트폴리오의 디자인을 도식 단위로 쪼개 **데이터로 그리게** 만든 스킬입니다.
내용(단계 수, 표 행 수, 전후 숫자, 조직 구성)을 넣으면 박스 개수·막대 길이·표 크기가 그 내용대로 그려집니다.

## 파일
- `scripts/build.py` — deck.json → HTML. 도식 28종(`references/components.md`)
- `scripts/render.py` — HTML → PDF(+검수용 PNG)
- `scripts/numcheck.py` — 포트폴리오와 이력서·사이트 문구 숫자 대조
- `examples/sample.json` — 가상 인물 17쪽 예시(실제 포트폴리오 15개 페이지를 데이터로 다시 그린 것)
- `examples/adapt_test.json` — 개수를 바꿔도 깨지지 않는지 보는 시험용
- `references/planning.md` — **먼저 읽기**. 받을 자료, 페이지 기획표, 경험·직무별 도식 고르기, 한 장 짜는 기준
- `references/components.md` — 도식 종류·필드·높이 규칙
- `references/copy_rules.md` — 문구 규칙 (**쓰기 전에 꼭 읽기**)
- `references/job_sites.md` — 이력서·채용 사이트를 포트폴리오에 맞추는 순서
- `template/portfolio_template.pdf` — 원본 24쪽 디자인(가상 데이터). 목표 품질 기준

## 작업 순서
1. **자료 받기**: 이력서, 회사별 기간·직책, 프로젝트별 문제·한 일·성과 숫자, 스크린샷.
   숫자는 받은 것만 씁니다. 없으면 묻고, 끝까지 없으면 숫자 없는 도식(구조·과정)을 씁니다.
2. **페이지 기획표**: `planning.md` 양식대로 경험 하나 = 한 페이지로 챕터, 제목, 배경, 내 역할, 도식 조합, 숫자를 정리해
   사용자에게 먼저 보여 주고 확인받습니다. 도식은 `planning.md` 3장(경험 유형·직무별)에서 고릅니다.
3. **deck.json 쓰기**: `examples/sample.json`을 복사해 시작. 한국어 파일은 Write 도구로 씁니다.
   - 한 페이지는 보통 2행 × 1~2열. 위 행에 큰 도식(흐름·구조), 아래 행에 결과(숫자판·막대·표).
   - 성과 숫자가 있으면 반드시 `kpis`·`stats`·`barcards`·`cycle.result` 중 하나로 보이게 합니다.
4. **빌드·렌더**:
   ```
   python scripts/build.py my.json my.html
   python scripts/render.py my.html my.pdf --png
   ```
   `warn: page N 넘침`이 나오면 그 페이지 블록을 줄이거나 두 쪽으로 나눕니다.
5. **눈으로 검수**: `my_png/` PNG를 전부 열어 봅니다.
   - 글자 잘림·겹침, 글자가 너무 작아진 칸(넘치면 자동으로 줄어듦) → 문구를 줄임
   - 페이지 아래·패널 안 빈 공간 → 패널을 하나 더 두거나 `image`·`barcards` 같은 늘어나는 도식으로 바꿈
   - 막대 길이와 숫자가 맞는지, 강조(파란 글씨)가 한 곳인지
6. **문구 점검**: `copy_rules.md` 체크리스트(제목=성과·핵심 업무, 배경=문제, 역할=내가 한 일, AI 말투 제거).
7. **숫자 대조**: 이력서·사이트 문구를 txt로 받아 `python scripts/numcheck.py my.html resume.txt`. 어긋나면 하나로 통일.
8. **채용 사이트 반영**: `job_sites.md` 순서대로 맞추고 PDF를 새로 올립니다.

## 새 도식이 필요할 때
`build.py`에 `d_이름(s, x, y, w, h, d)` 함수를 추가하고 `NAT`에 기본 높이를 넣습니다.
색·글자 크기는 기존 함수의 값을 그대로 씁니다(ACC #1e40af, INK #16202c, 본문 10~12.5, 숫자 16~26).
추가 후 개수를 2개·최대치로 바꿔 렌더해 깨지지 않는지 확인합니다.
