# 건축법령 월간 브리핑

CJ대한통운 건설부문 기술팀이 매월 마지막 주에 게시하는 건축 관련 법령 개정 브리핑 사이트입니다.
대상 법령: 건축법 · 장애인등편의법 · 주차장법 및 하위 법령 · 행정규칙 (국가법령정보센터 법령체계도 기준)

- 사이트 주소: https://cj-law-briefing.netlify.app/
- 첫 화면(갑지): 발행 목록 — 호 · 주제 · 요약 · 근거 · 시행일(시행 예정 D-n / 시행 중 자동 표시), 검색, 갑지 인쇄
- 호별 페이지: A4 세로 1장, 이전 · 다음 호 이동, 보기 배율(축소 · 확대 · 원래 크기 · 폭 맞춤 · 쪽 맞춤, 키보드 + − 0), 인쇄 · PDF 저장
- 연간 종합: 갑지 하단 '연간 종합' — 2026년 건축법령 주요 개정사항(A4 가로 13쪽, 기준일 2026. 12. 14.)
- 발행 일정: 2026년은 연간 종합본으로 게시, 월간 호는 2027년 1월부터 매월 마지막 주 게시

## 구조

| 경로 | 내용 |
|---|---|
| `issues.json` | 발행 기록. `status`: `준비본`(미공개) / `발행`(공개), `hidden`: 준비본을 미리보기에서도 숨김 |
| `src/<YYYY-MM>.frag.html` | 호별 A4 본문 (이미지 경로는 `{IMG}`) |
| `src/annual/<연도>.html` | 연간 종합본 (issues.json `annual`) |
| `src/viewer.js` | 호별 · 연간 종합 페이지 보기 배율 도구 |
| `src/build.py` | `python3 src/build.py` → `site/`(공개) · `dist/preview/`(미리보기) 생성 |
| `site/` | Netlify 게시 폴더 (생성물, 직접 수정하지 않음) |
| `fonts/`, `img/` | CJ ONLYONE 글꼴, 로고 · 한눈보기 그림 |

## 매월 갱신

1. 매월 마지막 주 월요일 오전 예약 작업이 국가법령정보센터를 점검해 이번 호 본문(`src/YYYY-MM.frag.html`)을 쓰거나 준비본을 다시 대조합니다.
2. `issues.json`에서 이번 호를 `발행`으로 바꾸고 `python3 src/build.py` 실행 → `site/` 갱신.
3. `main`에 푸시하면 Netlify가 자동으로 다시 게시합니다.

## Netlify 연결 (최초 1회)

Netlify → Add new site → Import an existing project → GitHub → 이 저장소 선택.
게시 폴더는 `netlify.toml`에 `site`로 지정되어 있어 빌드 설정은 비워 둡니다. Site configuration → Change site name 에서 주소를 정합니다.
