# 도식(type) 목록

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

## 패널 공통
- `title`: 패널 제목. `title_style`: `line`(기본, 밑줄) · `dark`(진한 띠) · `blue`(파란 띠)
- `note`: 제목 오른쪽 작은 글(출처·기준 등). `title_w`: 띠 제목 너비 비율(0.5 등, 나머지 자리에 note)
- `w`: 열 너비 비율, 행의 `h`: 남는 높이를 나눌 때 비율, stack 안 패널의 `h`도 같음
- 텍스트 안 `**강조**`는 파란 굵은 글씨

## 높이 규칙 (자동)
1. 도식마다 기본 높이를 계산해 행 높이를 정합니다.
2. 남는 높이는 `늘어남` 도식(사진·생키·스윔레인·막대·2x2·계단·허브)이 있는 행이 받습니다.
3. 그런 도식이 없으면 행 사이를 최대 30만큼 벌리고, 나머지는 표·목록 같은 `조금 늘어남` 행이 받습니다.
4. 넘치면 줄여서 그리고 `warn: page N 넘침`을 출력합니다. 이때는 블록을 빼거나 나눕니다.

## 페이지 짜는 법 (실제 포트폴리오에서 쓴 조합)
| 경험 | 조합 예 (examples/sample.json) |
|---|---|
| 경력 한눈에 | career → table(●◐–) + table(경험·범위) |
| 조직 통합·체계 개편 | hub + timeline / chevrons + kpis(board) |
| 보상 재원·예산 | alloc + compare / cycle(result) + stats |
| 평가제도 | chevrons + cards (stack) + quad / stats + list |
| 승진·등급 | compare + stairs / process + stats |
| 조직개편 | org + org / chevrons + list / cards(phase) |
| 노무·절차 | swimlane / checks + stats |
| 효율화·전후 성과 | barcards / table + list |
| 자동화·시스템 | image(stack) + chevrons + compare |
