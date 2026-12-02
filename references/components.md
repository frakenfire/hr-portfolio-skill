# 도식 헬퍼 (선택)

자주 쓰는 모양을 미리 만들어 둔 헬퍼입니다. 내용에 맞으면 쓰고, 맞지 않으면 `raw`로 직접 그립니다.
어떤 모양이 맞는지는 `design.md` 2장을 봅니다.

페이지 본문은 `rows`(행) → `cols`(열) → 패널 하나 또는 `stack`(세로로 쌓은 패널들)로 짭니다.
패널마다 `type` 하나를 고르고 아래 필드를 채웁니다. 개수(단계·행·막대·칸)는 데이터 길이대로 그려집니다.

| type | 쓰임 | 필드 | 높이 |
|---|---|---|---|
| `timeline` | 세로 단계 타임라인 | items [{title, when, desc, tag}] | 조금 늘어남 |
| `kpis` | 성과 숫자판 | items [[값, 이름]], cols, board '진한 머리 제목' | 조금 늘어남 |
| `chevrons` | 화살표 연결 체인 | items [[이름, 설명]] | 고정 |
| `barcards` | 전후 막대 카드 | items [{title, before, after, bl, al, delta, note}], labels [전, 후] | 늘어남 |
| `vbars` | 전후 막대(카드 없이 칸 안) | items [{title, before, after, bl, al, delta}] 세로로 쌓음 | 조금 늘어남 |
| `compare` | 기존 -> 개편 후 | rows [[항목, 기존, 개편]], heads | 조금 늘어남 |
| `cycle` | 운영 사이클 | items [[시점, 이름, 설명]], on [인덱스], band '문구', range [i, j], result '성과 문구' | 고정 |
| `table` | 표 | head [..], rows [[..]], widths [비율], align ['l','c','r'], em [강조 열] | 조금 늘어남 |
| `process` | 가로 단계 상자 | items [[제목, 설명]] | 고정 |
| `cards` | 칸 카드 | items [{title, lines[], tag}], phase=true 면 머리가 파란 화살표 | 조금 늘어남 |
| `org` | 조직도 | root '이름', children [{name, sub, items[], hl}] | 고정 |
| `swimlane` | 주체 x 단계 | actors [..], steps [[이름, 설명]], items [{a, s, title, sub}] 순서대로 화살표 | 늘어남 |
| `list` | 이름표 목록 | rows [[이름표, 내용]] | 조금 늘어남 |
| `stats` | 숫자 상자 | items [[이름, 설명, 값]], cols | 조금 늘어남 |
| `image` | 스크린샷·사진 | src(없으면 빈 자리), caption | 늘어남 |
| `alloc` | 배분 흐름(생키) | source {name, sub}, groups [{name, sub, w}], outs [{name, sub, w}], links [[g, o, 값]], cols [머리 3개] | 늘어남 |
| `quad` | 2x2 | cells [[제목, 설명]] 순서 왼위·오위·왼아래·오아래, hl 강조 칸 번호, x, y 축 이름 | 늘어남 |
| `checks` | 체크 항목 | items [[제목, 설명]], cols | 조금 늘어남 |
| `stairs` | 계단 그래프 | items [[이름, 설명]] 낮은 것부터, steps [계단 사이 문구] | 늘어남 |
| `career` | 경력 카드 | items [{period, name, role, l1, l2}], on 강조 번호 | 고정 |
| `banner` | 한 줄 띠 | label, text, dark(기본) 또는 light | 고정 |
| `hub` | 목록 -> 세로 허브 | items [[이름표, 이름, 설명]], hub '세로 글씨' | 늘어남 |
| `bsc` | BSC 전략맵 | rows [{name, goals[], metric{name, before, after, bl, al, delta}, tasks[]}] 위가 재무, heads [4개] | 늘어남 |
| `system` | 시스템 구조도 | actor {name, lines[]}, hub '이름', top [{tool, title, lines[]}], bottom [{tool, title, lines[]}], result {title, value, sub} | 늘어남 |
| `dmatrix` | 단계 x 점검 매트릭스 | stages [[이름, 설명]], rows [{label, kind: chips/text/score/find/fix, cells[]}], bar '흐름 띠 문구' | 늘어남 |
| `curve` | 곡선 그래프 | series [{name, values[], dash, strong}], levels [[값, 이름]], ymax, xlabel, ylabel | 늘어남 |
| `vtrack` | 이중 트랙(V자) | base '공통 출발', left {title, nodes[], cards[[등급, 제목, 설명]]}, right {...}, cross '교차 문구' | 늘어남 |
| `agent` | 입력 -> 처리 -> 출력 | inputs [[이름, 설명]], agent {name, modules [[이름, 설명]]}, outputs [[이름, 설명]] | 늘어남 |

## 패널 공통
- `title`: 패널 제목. `title_style`: `line`(기본, 밑줄) · `dark`(진한 띠) · `blue`(파란 띠)
- `note`: 제목 오른쪽 작은 글(출처·기준 등). `title_w`: 띠 제목 너비 비율(0.5 등, 나머지 자리에 note)
- `w`: 열 너비 비율, 행의 `h`: 남는 높이를 나눌 때 비율, stack 안 패널의 `h`도 같음
- 텍스트 안 `**강조**`는 파란 굵은 글씨

## 높이 규칙 (자동)
1. 도식마다 기본 높이를 계산해 행 높이를 정합니다.
2. 남는 높이는 `늘어남` 도식이 있는 행이 받습니다.
3. 그런 도식이 없으면 행 사이를 최대 30만큼 벌리고, 나머지는 표·목록 같은 `조금 늘어남` 행이 받습니다.
4. 넘치면 줄여서 그리고 `warn: page N 넘침`을 출력합니다. 이때는 블록을 빼거나 나눕니다.

## 페이지 짜는 법
경험 유형별 도식 조합은 `planning.md` 3장을 봅니다. 실제 예는 `examples/sample.json`(본문 15쪽, 빌드 경고 0건).

## 직접 그리기 (`raw`, 페이지 `svg`)
- 패널: `{"type": "raw", "title": "...", "vw": 600, "vh": 300, "svg": "<rect .../><text ...>...</text>"}`
  vw × vh 좌표로 그리면 패널 칸에 비율을 지키며 맞춰 넣습니다. 기본 높이는 칸 너비 × vh / vw.
- 페이지 전체: 페이지에 `"svg": "..."`를 주면 rows 대신 1044 × 570 본문을 통째로 직접 그립니다.
- 직접 그릴 때도 색과 글자 크기 단계는 `design.md` 4장을 따릅니다. 글자는 `font-weight` 600~800, 진한 띠 위 글자는 흰색.
