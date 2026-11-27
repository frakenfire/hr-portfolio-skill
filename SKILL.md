---
name: hr-portfolio-skill
description: >-
  실제로 쓰인 24쪽 HR 포트폴리오(컨설팅 덱 스타일 A4 가로)를 템플릿으로, 내 경력 내용만 바꿔 넣어
  포트폴리오 PDF를 만들고 이력서·채용 사이트 숫자까지 맞춘다. "포트폴리오 만들어줘", "HR 포트폴리오",
  "경력 포트폴리오 PDF", "이직 포트폴리오", "포트폴리오랑 이력서 숫자 맞춰줘" 같은 요청에 쓴다.
---

# HR Portfolio Skill

`template/portfolio_template.html`은 이직용으로 실제 만든 24쪽 포트폴리오에서 이름·회사·숫자를 가상으로 바꾼 것입니다.
도식과 레이아웃은 그대로라서 **페이지를 고르고 글자만 바꾸면** 같은 품질의 포트폴리오가 나옵니다.

## 파일
- `template/portfolio_template.html` — 24쪽 템플릿(가상 데이터), `.pdf`는 미리보기
- `references/page_catalog.md` — 쪽마다 어떤 도식인지, 어떤 경험에 맞는지
- `references/copy_rules.md` — 문구 규칙(제목·배경·역할, 빼야 할 AI 말투, 숫자) **쓰기 전에 꼭 읽을 것**
- `references/job_sites.md` — 이력서·채용 사이트를 포트폴리오에 맞추는 순서
- `scripts/pagetext.py` — 페이지별 글자 꺼내기(dump)·바꾸기(apply)·페이지 고르기(pick)
- `scripts/render.py` — HTML → PDF(+검수용 PNG)
- `scripts/numcheck.py` — 포트폴리오와 이력서 문구의 숫자 대조

## 작업 순서
1. **자료 받기**: 이력서, 회사별 기간, 성과 숫자, 스크린샷·사진. 숫자는 받은 것만 씁니다. 없는 숫자는 묻습니다.
2. **페이지 고르기**: `page_catalog.md`를 보고 경험마다 맞는 페이지를 정해 사용자에게 목록으로 보여 줍니다.
   ```
   python scripts/pagetext.py pick template/portfolio_template.html 1,2,3,6,11,13,21,24 my.html
   ```
3. **글자 꺼내기**: `python scripts/pagetext.py dump my.html texts.json`
4. **바꿀 글자 쓰기**: `edits.json`에 페이지별 `[옛 글자, 새 글자]` 쌍을 씁니다(Write 도구로. 셸 heredoc은 한글이 깨질 수 있음).
   ```
   python scripts/pagetext.py apply my.html edits.json my.html
   ```
   MISS가 나오면 dump에 있는 글자와 정확히 같은지 확인합니다.
5. **그래프 길이**: 숫자를 바꾼 막대·곡선은 같은 SVG 안 `<rect>` 길이도 비율에 맞게 고칩니다.
6. **사진 넣기**: 점선 상자 `스크린샷·사진 자리`의 `<rect>`+`<text>`를 같은 x·y·width·height의
   `<image href="shots/파일.png" ... preserveAspectRatio="xMidYMid meet"/>`로 바꿉니다. 사진은 자르지 않습니다.
7. **렌더·검수**: `python scripts/render.py my.html my.pdf --png` 후 PNG를 전부 열어 잘림·겹침·빈칸·넘침을 봅니다.
8. **문구 점검**: `copy_rules.md` 체크리스트로 제목·배경·역할을 한 번 더 봅니다.
9. **숫자 대조**: 이력서·사이트 문구를 txt로 받아 `python scripts/numcheck.py my.html resume.txt`. 어긋나면 한쪽으로 통일합니다.
10. **채용 사이트 반영**: `job_sites.md` 순서대로 경력기술서·소개·자소서를 맞추고 PDF를 새로 올립니다.

## 함정
- 글자가 박스를 넘치면 글자를 줄입니다. 글자 크기·좌표는 되도록 건드리지 않습니다.
- 맨 아래 박스가 viewBox 끝에 닿으면 테두리가 잘립니다. 템플릿 CSS에 `overflow:visible`이 들어 있으니 지우지 않습니다.
- PDF가 안 바뀌면 Chrome 프로필이 잠긴 것. `render.py`는 임시 프로필을 써서 피합니다.
- 쪽 번호와 챕터 탭은 페이지를 고른 뒤 직접 맞춥니다.
