# HR Portfolio Skill

경력 내용을 JSON으로 적으면 **컨설팅 덱처럼 보이는 A4 가로 포트폴리오 PDF**를 만들어 주는 Claude Code 스킬입니다.
포트폴리오와 이력서·채용 사이트 문구의 **숫자가 서로 맞는지 대조**하는 도구와, AI 티 안 나게 쓰는 **문구 규칙**도 함께 들어 있습니다.

![미리보기](docs/preview.png)

> 위 화면은 가상 인물(김하늘)의 예시 데이터입니다. 전체 예시는 [`examples/sample.pdf`](examples/sample.pdf).

## 왜 만들었나
이직 준비를 하면서 24쪽짜리 HR 포트폴리오를 Claude와 같이 만들었습니다. 그 과정에서 반복된 일이 세 가지였습니다.

1. 페이지마다 **같은 틀**(챕터, 제목, 배경, 내 역할)을 맞추는 일
2. "연결", "고도화", "선순환" 같은 **AI 말투를 걷어내는 일**
3. 포트폴리오, 이력서, 채용 사이트 세 곳의 **숫자와 기간을 하나로 맞추는 일**

이 세 가지를 스킬로 묶었습니다.

## 구성
| 파일 | 하는 일 |
|---|---|
| `SKILL.md` | Claude Code 스킬 정의 (작업 순서, 블록 사용법) |
| `scripts/build.py` | `deck.json` → HTML. 디자인은 이 파일 하나에 다 있음 |
| `scripts/render.py` | HTML → PDF(+검수용 PNG). 크롬이 켜져 있어도 렌더되게 임시 프로필 사용 |
| `scripts/numcheck.py` | 포트폴리오와 이력서·사이트 문구의 숫자 대조 |
| `references/copy_rules.md` | 문구 규칙: 제목·배경·역할 쓰는 법, 빼야 할 AI 표현 |
| `references/job_sites.md` | 이력서·채용 사이트를 포트폴리오와 맞추는 순서 |
| `examples/sample.json` | 가상 인물 예시 7쪽 |

## 바로 써 보기
```bash
pip install pymupdf          # 검수용 PNG를 만들 때만 필요
python scripts/build.py examples/sample.json my.html
python scripts/render.py my.html my.pdf --png
python scripts/numcheck.py my.html my_resume.txt
```
필요한 것: Python 3.8+, Chrome 또는 Chromium.

## Claude Code에서 쓰기
이 폴더를 `~/.claude/skills/hr-portfolio-skill/`에 넣고 Claude에게 이렇게 말하면 됩니다.

> 내 이력서랑 성과 자료로 HR 포트폴리오 만들어줘. 다 만들면 사람인 이력서 숫자랑도 맞춰줘.

## 페이지를 만드는 블록
`steps` 추진 과정 · `compare` 기존→개편 · `kpis` 성과 숫자판 · `table` 표·●◐ 매트릭스 · `cycle` 운영 사이클 · `bars` 전후 막대 · `flow` 연결 구조 · `image` 스크린샷 · `note` 결과 띠 · `list` 원칙 목록

자세한 필드는 [`SKILL.md`](SKILL.md)에 있습니다.

## 숫자 대조 예시
```
$ python scripts/numcheck.py portfolio.html resume.txt
포트폴리오에 없음 (1): 9%
이력서에 없음   (28): 0건, 100%, ...
```
이력서에는 "인건비율 9% 절감", 포트폴리오에는 "8%"로 적혀 있던 실수를 바로 잡아냅니다.

---

**English summary** — A Claude Code skill that turns a JSON description of your career into a consulting-style A4 landscape portfolio PDF (Korean-first), plus a checker that flags numbers that differ between your portfolio and your resume or job-site profile, and a copywriting guide for removing AI-sounding phrases.

## License
MIT
