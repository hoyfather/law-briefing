# 공개 예행연습 2026-12-30

가정: THIS=2027-01, 오늘=2027-01-04. 브랜치 `rehearsal-20261230` 전용이며 main 과 확인용 아티팩트는 변경하지 않음.
실행 시각: 2026-12-30 14:20 (Asia/Seoul) 시작.

| 항목 | 결과 |
|---|---|
| ⓐ 저장소 clone | 정상 — 첫 시도에 성공, add_repo 불필요 |
| ⓑ 예행연습 브랜치 생성 | 정상 |
| ⓒ 상태 변경 · 빌드 · 검사 · 목록 확인 | 정상 — over_px 0, PDF 1쪽, 이번 호가 발행 목록 맨 위 |
| ⓓ law.go.kr 접속 | 정상(불안정) — 1~7회 연결 끊김, 8회째 HTTP 200. 시도 8회 중 성공 1회 |

## ⓐ clone

```
Cloning into '/tmp/tmp.qMIUGiwz89/repo'...
exit=0
```

기준 커밋: main 3e5724c

## ⓑ 브랜치

```
Switched to a new branch 'rehearsal-20261230'
```

## ⓒ 공개 절차

issues.json: 2027-01 호 status `검토완료` → `발행`, posted `null` → `2027-01-04` (hidden 항목은 원래 없음)

python3 src/build.py

```
public /tmp/tmp.qMIUGiwz89/repo/site 1
preview /tmp/tmp.qMIUGiwz89/repo/dist/preview 1
```

python3 src/check.py site/issues/2027-01.html /tmp/i.png /tmp/i.pdf (playwright 1.63.0 은 환경에 이미 있어 pip 설치는 하지 않음)

```
2027-01.html {"over_px": 0, "ftBottom": 1123, "slack": 21, "h": 1123, "orph": [], "over": 0}
```

pdfinfo /tmp/i.pdf

```
Pages:           1
Page size:       594.96 x 841.92 pts (A4)
```

site/index.html 발행 목록 확인

```
발행 목록 행 수: 1
첫 행:   Vol.01 2027년 1월호    위반건축물 제재 강화 · 사용승인 후 사후관리  위반 실태조사 연 1회 의무, 이행강제금 반복 부과 의무 · 가중 하한, 벌칙 대상에 설계자 추가, 사후관리 조사 신설   건축법 (법률 제21880호)  2027. 2. 12.      보기
첫 행이 2027-01: True
2027-03 노출: False
총 호수 문구: 총 1호
```

## ⓓ curl

https://www.law.go.kr/LSW/lsRvsDocInfoR.do?lsiSeq=289421 (회당 제한 20초, 사이 3초, 성공 시 중단)

```
[1] 14:20:45 rc=35 curl: (35) Recv failure: Connection reset by peer
http=000 size=0 time=12.583333s
[2] 14:21:00 rc=35 curl: (35) Recv failure: Connection reset by peer
http=000 size=0 time=12.762967s
[3] 14:21:16 rc=35 curl: (35) Recv failure: Connection reset by peer
http=000 size=0 time=12.737894s
[4] 14:21:32 rc=35 curl: (35) Recv failure: Connection reset by peer
http=000 size=0 time=17.715144s
[5] 14:21:53 rc=35 curl: (35) Recv failure: Connection reset by peer
http=000 size=0 time=12.731537s
[6] 14:22:08 rc=35 curl: (35) Recv failure: Connection reset by peer
http=000 size=0 time=12.725431s
[7] 14:22:24 rc=35 curl: (35) Recv failure: Connection reset by peer
http=000 size=0 time=17.713873s
[8] 14:22:45 rc=0 http=200 size=8778 time=0.926310s
```

8회째 응답 본문은 녹색건축물 조성 지원법 법률 제21897호(2026. 9. 8., 일부개정) 제정·개정문으로 확인.
