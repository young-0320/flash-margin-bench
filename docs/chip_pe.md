# 칩 P/E 이력 (append-only)

Updated: 2026-09-20

칩별·섹터 범위별 **P/E(Program/Erase) 증분의 이력**이다. 누적값을 들지 않는다 — 누적은
파생량이고 이력이 원시값이다(계약 §6의 "파생량은 저장하지 않는다"와 같은 태도). 합산이
필요하면 읽는 쪽이 라벨·섹터 범위로 골라 더한다.

왜 이력인가 (로그 23 부록 B): 마모 실험은 한 칩 안에서 섹터 그룹마다 마모량을 다르게
간다(S-1: 0\~6 마모 / 7\~13 근접 대조 / 121\~127 원격 대조). 칩 단위 누적값 하나로는
표현이 안 되고, 범위별 누적값을 두면 새 작업이 올 때마다 기존 행을 분할·병합해야 해서
파일이 망가질 여지가 크다. 증분만 덧붙이면 기계가 기존 행을 건드릴 일이 없고, `git diff`가
항상 추가만이라 사람이 확인하기 쉬우며, 마모 체크포인트마다 "언제 어떤 작업이 얼마를
넣었나"가 남는다 — **교정 곡선의 x축이 여기서 나온다.**

## 규칙

- **append-only.** 기존 행을 수정·삭제하지 않는다. 잘못된 행은 지우지 말고 정정 행을
  아래에 덧붙인다(비고에 사유, 증분은 상쇄값)
- 행 하나 = 작업 하나. `flash_prep` 1회 = 그 범위 P/E +1 (현재 prep은 항상 전 범위 `0~127`)
- 기계가 쓴다: `host/run/run_sweep_chip.py`가 `flash_prep`을 돌릴 때마다 한 줄
  (`host/run/chip_pe.py`). 사람은 정정 행과 소급 행만 쓴다
- `--blind`가 켜진 배치는 증분 대신 **`(MASK)`** 를 적는다. 행은 남고 값만 가린다. 2026-09-30 까지는 `(봉인)` 이었다 —
  `(미확보)` 와 같은 괄호 꼴이라 파서가 같은 규칙으로 거른다([U48-7]). 블라인드 절차는 S-1 §15 2026-09-30 추기
- `UID`는 등록부(`docs/chip_registry.md`)와 같은 대문자 16 hex. UID를 읽기 전 작업은
  `(미확보)`
- 정본 관계: 누적 P/E의 **정본은 칩 자신의 tally 섹터**(S-1 §8)다. 이 파일은 호스트 측
  이력이며 tally와 어긋나면 칩이 진실이다. 등록부는 값을 두지 않고 이 파일을 가리킨다

## 이력

| 일자 | 라벨 | UID | 섹터 범위 | P/E 증분 | 출처 | 비고 |
| ---- | ---- | --- | --------- | -------- | ---- | ---- |
| 2026-07-08 | chip01 | (미확보) | 0~127 | 미상(≥1) | flash_prep | 횟수 미기록 — 소급 불가. 로그 13·14·15 어디에도 실행 횟수 없음. 추정치를 넣지 않는다 |
| 2026-09-15 | chip02 | D1642C74E7134527 | 0~127 | +1 | flash_prep (batch 20260915T150530Z) |  |
| 2026-09-15 | chip02 | D1642C74E7134527 | 0~127 | +1 | flash_prep (batch 20260915T150248Z) | UART 단절로 호스트만 중단, 보드는 완주 — 다음 런 blank_pre가 증명(bits=2097152 = 페이지 0~2047 비트의 정확히 절반 = PRBS). 출고 blank 미관측 |
| 2026-09-15 | chip02 | D1642C74E7134527 | 0~127 | +1 | flash_prep (batch 20260915T152106Z) |  |
| 2026-09-15 | chip02 | D1642C74E7134527 | 0~127 | +1 | flash_prep (batch 20260915T153852Z) |  |
| 2026-09-15 | chip02 | D1642C74E7134527 | 0~127 | +1 | flash_prep (batch 20260915T154507Z) |  |
| 2026-09-15 | chip03 | D1628C10C3433F33 | 0~127 | +1 | flash_prep (batch 20260915T155433Z) |  |
| 2026-09-16 | chip04 | D16484578B525622 | 0~127 | +1 | flash_prep (batch 20260916T125643Z) |  |
| 2026-09-16 | chip01 | D1654CB09B352233 | 0~127 | +1 | flash_prep (batch 20260916T080924Z) |  |
| 2026-09-16 | chip02 | D1642C74E7134527 | 0~127 | +1 | flash_prep (batch 20260916T161728Z) |  |
| 2026-09-16 | chip06 | D16428231B4E182B | 0~127 | +1 | flash_prep (batch 20260916T162838Z) |  |
| 2026-09-20 | chip07 | D1629835DB334534 | 0~127 | +1 | flash_prep (batch 20260920T071531Z) |  |
| 2026-09-20 | chip09 | D1657C9713633921 | 0~127 | +1 | flash_prep (batch 20260920T072000Z) |  |
| 2026-09-20 | chip08 | D16414615B564524 | 0~127 | +1 | flash_prep (batch 20260920T072456Z) |  |
| 2026-09-20 | chip10 | DF685453E7791531 | 0~127 | +1 | flash_prep (batch 20260920T072822Z) |  |
| 2026-09-21 | chip02 | D1642C74E7134527 | 1000~1006 | +100 | run_wear accept (session 1789984537) | cycle 0→100 |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~127 | +1 | flash_prep (batch 20260922T153213Z) |  |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~127 | +1 | flash_prep (batch 20260922T153648Z) |  |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +100 | run_wear accept (session 1790091548) | cycle 0→100 |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +1 | run_wear checkpoint (session 1790091548) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +200 | run_wear accept (session 1790091548) | cycle 100→300 |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +1 | run_wear checkpoint (session 1790091548) | 체크포인트 300 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +300 | run_wear accept (session 1790091548) | cycle 300→600 |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +1 | run_wear checkpoint (session 1790091548) | 체크포인트 600 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +800 | run_wear accept (session 1790091548) | cycle 600→1400 |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +1 | run_wear checkpoint (session 1790091548) | 체크포인트 1400 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +1600 | run_wear accept (session 1790091548) | cycle 1400→3000 |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +1 | run_wear checkpoint (session 1790091548) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +3400 | run_wear accept (session 1790091548) | cycle 3000→6400 |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +1 | run_wear checkpoint (session 1790091548) | 체크포인트 6400 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +7400 | run_wear accept (session 1790091548) | cycle 6400→13800 |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +1 | run_wear checkpoint (session 1790091548) | 체크포인트 13800 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +15800 | run_wear accept (session 1790091548) | cycle 13800→29600 |
| 2026-09-22 | chip01 | D1654CB09B352233 | 0~6 | +1 | run_wear checkpoint (session 1790091548) | 체크포인트 29600 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-23 | chip01 | D1654CB09B352233 | 0~6 | +30000 | run_wear accept (session 1790091548) | cycle 29600→59600 |
| 2026-09-23 | chip01 | D1654CB09B352233 | 0~6 | +4100 | run_wear accept (session 1790091548) | cycle 59600→63700 |
| 2026-09-23 | chip01 | D1654CB09B352233 | 0~6 | +1 | run_wear checkpoint (session 1790091548) | 체크포인트 63700 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-23 | chip01 | D1654CB09B352233 | 0~6 | +30000 | run_wear accept (session 1790091548) | cycle 63700→93700 |
| 2026-09-23 | chip01 | D1654CB09B352233 | 0~6 | +28464 | run_wear accept (session 1790091548) | cycle 93700→122164 · error |
| 2026-09-24 | chip01 | D1654CB09B352233 | 6 | ±1 | run_wear resume (session 1790211816) | reerase · ±1 |
| 2026-09-24 | chip01 | D1654CB09B352233 | 0~6 | +14836 | run_wear accept (session 1790212214) | cycle 122164→137000 |
| 2026-09-24 | chip01 | D1654CB09B352233 | 0~6 | +1 | run_wear checkpoint (session 1790212214) | 체크포인트 137000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-24 | chip01 | D1654CB09B352233 | 0~6 | +30000 | run_wear accept (session 1790212214) | cycle 137000→167000 |
| 2026-09-24 | chip01 | D1654CB09B352233 | 0~6 | +30000 | run_wear accept (session 1790212214) | cycle 167000→197000 |
| 2026-09-25 | chip01 | D1654CB09B352233 | 0~6 | +30000 | run_wear accept (session 1790212214) | cycle 197000→227000 |
| 2026-09-25 | chip01 | D1654CB09B352233 | 0~6 | +30000 | run_wear accept (session 1790212214) | cycle 227000→257000 |
| 2026-09-26 | chip01 | D1654CB09B352233 | 0~6 | +30000 | run_wear accept (session 1790212214) | cycle 257000→287000 |
| 2026-09-26 | chip01 | D1654CB09B352233 | 0~6 | +7500 | run_wear accept (session 1790212214) | cycle 287000→294500 |
| 2026-09-26 | chip01 | D1654CB09B352233 | 0~6 | +1 | run_wear checkpoint (session 1790212214) | 체크포인트 294500 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip01 | D1654CB09B352233 | 0~6 | +5500 | run_wear accept (session 1790212214) | cycle 294500→300000 |
| 2026-09-26 | chip01 | D1654CB09B352233 | 0~6 | +1 | run_wear checkpoint (session 1790212214) | 체크포인트 300000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +100 | run_wear accept (session 1790408609) | cycle 0→100 |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1790408609) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +900 | run_wear accept (session 1790408609) | cycle 100→1000 |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1790408609) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +2000 | run_wear accept (session 1790408609) | cycle 1000→3000 |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1790408609) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +7000 | run_wear accept (session 1790408609) | cycle 3000→10000 |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1790408609) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1790408609) | cycle 10000→20000 |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1790408609) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1790408609) | cycle 20000→30000 |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1790408609) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1790408609) | cycle 30000→40000 |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1790408609) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1790408609) | cycle 40000→50000 |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1790408609) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1790408609) | cycle 50000→60000 |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1790408609) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1790408609) | cycle 60000→70000 |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1790408609) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1790408609) | cycle 70000→80000 |
| 2026-09-26 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1790408609) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1790408609) | cycle 80000→90000 |
| 2026-09-27 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1790408609) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1790408609) | cycle 90000→100000 |
| 2026-09-27 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1790408609) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip03 | D1628C10C3433F33 | 0~127 | +1 | flash_prep (batch 20260927T034035Z) |  |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +100 | run_wear accept (session 1790494073) | cycle 0→100 |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1790494073) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +900 | run_wear accept (session 1790494073) | cycle 100→1000 |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1790494073) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +2000 | run_wear accept (session 1790494073) | cycle 1000→3000 |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1790494073) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +7000 | run_wear accept (session 1790494073) | cycle 3000→10000 |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1790494073) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1790494073) | cycle 10000→20000 |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1790494073) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1790494073) | cycle 20000→30000 |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1790494073) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1790494073) | cycle 30000→40000 |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1790494073) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1790494073) | cycle 40000→50000 |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1790494073) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1790494073) | cycle 50000→60000 — 호스트 USB 끊김(09-28 01:20:56 KST) 뒤 엔진 단독 완주, resume 채택값 60000 (tally 두 벌 일치 · A 로그 52,670 까지) |
| 2026-09-28 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1790562456) | cycle 60000→70000 |
| 2026-09-28 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1790562456) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-28 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1790562456) | cycle 70000→80000 — 호스트 USB 끊김(09-29 01:18:21 KST) 뒤 엔진 단독 완주, resume 채택값 80000 (A 로그 76,169 까지) |
| 2026-09-29 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1790643103) | cycle 80000→90000 |
| 2026-09-29 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1790643103) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-29 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1790643103) | cycle 90000→100000 |
| 2026-09-29 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1790643103) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-30 | chip07 | D1629835DB334534 | 0~127 | +1 | flash_prep (batch 20260930T041700Z) |  |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +100 | run_wear accept (session 1790423530) | cycle 0→100 |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +1 | run_wear checkpoint (session 1790423530) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +900 | run_wear accept (session 1790423530) | cycle 100→1000 |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +1 | run_wear checkpoint (session 1790423530) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +2000 | run_wear accept (session 1790423530) | cycle 1000→3000 |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +1 | run_wear checkpoint (session 1790423530) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +7000 | run_wear accept (session 1790423530) | cycle 3000→10000 |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +1 | run_wear checkpoint (session 1790423530) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +10000 | run_wear accept (session 1790423530) | cycle 10000→20000 |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +1 | run_wear checkpoint (session 1790423530) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +10000 | run_wear accept (session 1790423530) | cycle 20000→30000 |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +1 | run_wear checkpoint (session 1790423530) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +10000 | run_wear accept (session 1790423530) | cycle 30000→40000 |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +1 | run_wear checkpoint (session 1790423530) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +10000 | run_wear accept (session 1790423530) | cycle 40000→50000 |
| 2026-09-26 | chip04 | D16484578B525622 | 0~6 | +1 | run_wear checkpoint (session 1790423530) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip04 | D16484578B525622 | 0~6 | +10000 | run_wear accept (session 1790423530) | cycle 50000→60000 |
| 2026-09-27 | chip04 | D16484578B525622 | 0~6 | +1 | 수기 체크포인트 prep (session 1790423530) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) · DUMP 62/64 중단 뒤 수작업 |
| 2026-09-27 | chip04 | D16484578B525622 | 0~6 | +6671 | run_wear accept (session 1790482991) | cycle 60000→66671 · error |
| 2026-09-27 | chip04 | D16484578B525622 | 0~6 | +1 | 수기 복구 prep (session 1790482991) | wip_timeout@66671 후 복구 기준 66600 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip04 | D16484578B525622 | 0~6 | +3400 | run_wear accept (session 1790491294) | cycle 66600→70000 |
| 2026-09-27 | chip04 | D16484578B525622 | 0~6 | +1 | run_wear checkpoint (session 1790491294) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip04 | D16484578B525622 | 0~6 | +10000 | run_wear accept (session 1790491294) | cycle 70000→80000 |
| 2026-09-27 | chip04 | D16484578B525622 | 0~6 | +1 | run_wear checkpoint (session 1790491294) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip04 | D16484578B525622 | 0~6 | +10000 | run_wear accept (session 1790491294) | cycle 80000→90000 |
| 2026-09-27 | chip04 | D16484578B525622 | 0~6 | +1 | run_wear checkpoint (session 1790491294) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip04 | D16484578B525622 | 0~6 | +10000 | run_wear accept (session 1790491294) | cycle 90000→100000 |
| 2026-09-27 | chip04 | D16484578B525622 | 0~6 | +1 | run_wear checkpoint (session 1790491294) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-27 | chip04 | D16484578B525622 | 0~127 | +1 | flash_prep (batch 20260927T173048Z) |  |
| 2026-09-30 | chip12 | D165B43013742436 | 0~127 | +1 | flash_prep (batch 20260930T160205Z) |  |
| 2026-09-30 | chip15 | D16314314B671B24 | 0~127 | +1 | flash_prep (batch 20260930T161054Z) |  |
| 2026-09-30 | chip18 | D1652C218B613936 | 0~127 | +1 | flash_prep (batch 20260930T161746Z) |  |
| 2026-09-30 | chip17 | D1642C325331242E | 0~127 | +1 | flash_prep (batch 20260930T162156Z) |  |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +100 | run_wear accept (session 1790786787) | cycle 0→100 |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1790786787) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +900 | run_wear accept (session 1790786787) | cycle 100→1000 |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1790786787) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +2000 | run_wear accept (session 1790786787) | cycle 1000→3000 |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1790786787) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +7000 | run_wear accept (session 1790786787) | cycle 3000→10000 |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1790786787) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1790786787) | cycle 10000→20000 |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1790786787) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1790786787) | cycle 20000→30000 |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1790786787) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1790786787) | cycle 30000→40000 |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1790786787) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1790786787) | cycle 40000→50000 |
| 2026-09-30 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1790786787) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1790786787) | cycle 50000→60000 |
| 2026-10-01 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1790786787) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1790786787) | cycle 60000→70000 |
| 2026-10-01 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1790786787) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1790786787) | cycle 70000→80000 |
| 2026-10-01 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1790786787) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1790786787) | cycle 80000→90000 |
| 2026-10-01 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1790786787) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1790786787) | cycle 90000→100000 · 호스트가 정지 직후 종료해 자동 기록 누락 — resume 채택값 100000(tally 2벌 일치·잔류 0)으로 정정 |
| 2026-10-01 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1790786787) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip14 | DF678C14CF384F30 | 0~127 | +1 | flash_prep (batch 20261001T060304Z) | 라벨 입력 전 Ctrl-C — 장부 자동 기록 누락, 세션 로그(#PREP PASS)로 정정 |
| 2026-10-01 | chip14 | DF678C14CF384F30 | 0~127 | +1 | flash_prep (batch 20261001T061018Z) | 라벨 입력 전 Ctrl-C — 장부 자동 기록 누락, 세션 로그(#PREP PASS)로 정정 |
| 2026-10-01 | chip14 | DF678C14CF384F30 | 0~127 | +1 | flash_prep (batch 20261001T061625Z) |  |
| 2026-10-01 | chip14 | DF678C14CF384F30 | 0~127 | +1 | flash_prep (batch 20261001T062828Z) |  |
| 2026-10-01 | chip16 | D165906063442A33 | 0~127 | +1 | flash_prep (batch 20261001T063724Z) |  |
| 2026-10-01 | chip06 | D16428231B4E182B | 0~6 | +100 | run_wear accept (수기 복구, 호스트 로그 유실) | cycle 0→100 — 칩 내부 tally 확인 후 장부 보정 |
| 2026-09-30 | chip06 | D16428231B4E182B | 0~6 | +900 | run_wear accept (session 1790788847) | cycle 100→1000 |
| 2026-09-30 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1790788847) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-30 | chip06 | D16428231B4E182B | 0~6 | +2000 | run_wear accept (session 1790788847) | cycle 1000→3000 |
| 2026-09-30 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1790788847) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-30 | chip06 | D16428231B4E182B | 0~6 | +7000 | run_wear accept (session 1790788847) | cycle 3000→10000 |
| 2026-09-30 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1790788847) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-30 | chip06 | D16428231B4E182B | 0~6 | +2000 | run_wear accept (session 1790788847) | cycle 10000→12000 |
| 2026-09-30 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1790788847) | 체크포인트 12000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-09-30 | chip06 | D16428231B4E182B | 0~127 | +1 | flash_prep (batch 20260930T210515Z) |  |
| 2026-09-30 | chip06 | D16428231B4E182B | 0~127 | +1 | flash_prep (batch 20260930T211318Z) |  |
| 2026-09-30 | chip06 | D16428231B4E182B | 0~127 | +1 | flash_prep (batch 20260930T224142Z) |  |
| 2026-09-30 | chip06 | D16428231B4E182B | 0~127 | +1 | flash_prep (batch 20260930T224956Z) |  |
| 2026-09-30 | chip06 | D16428231B4E182B | 0~127 | +1 | flash_prep (batch 20260930T225928Z) |  |
| 2026-10-01 | chip12 | D165B43013742436 | 0~6 | +100 | run_wear accept (session 1790852877) | cycle 0→100 |
| 2026-10-01 | chip12 | D165B43013742436 | 0~6 | +1 | run_wear checkpoint (session 1790852877) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip12 | D165B43013742436 | 0~6 | +900 | run_wear accept (session 1790852877) | cycle 100→1000 |
| 2026-10-01 | chip12 | D165B43013742436 | 0~6 | +1 | run_wear checkpoint (session 1790852877) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip12 | D165B43013742436 | 0~6 | +2000 | run_wear accept (session 1790852877) | cycle 1000→3000 |
| 2026-10-01 | chip12 | D165B43013742436 | 0~6 | +1 | run_wear checkpoint (session 1790852877) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip12 | D165B43013742436 | 0~6 | +4400 | run_wear accept (session 1790852877) | cycle 3000→7400 · error |
| 2026-10-01 | chip12 | D165B43013742436 | 1 | ±1 | run_wear resume (session 1790864208) | reerase · ±1 |
| 2026-10-01 | chip12 | D165B43013742436 | 6 | ±1 | run_wear resume (session 1790864208) | reerase · ±1 |
| 2026-10-01 | chip12 | D165B43013742436 | 2 | ±1 | run_wear resume (session 1790880901) | reerase · ±1 |
| 2026-10-01 | chip12 | D165B43013742436 | 3 | ±1 | run_wear resume (session 1790880901) | reerase · ±1 |
| 2026-10-01 | chip12 | D165B43013742436 | 4 | ±1 | run_wear resume (session 1790880901) | reerase · ±1 |
| 2026-10-01 | chip12 | D165B43013742436 | 5 | ±1 | run_wear resume (session 1790880901) | reerase · ±1 |
| 2026-10-01 | chip12 | D165B43013742436 | 0~6 | +2600 | run_wear accept (session 1790880923) | cycle 7400→10000 |
| 2026-10-01 | chip12 | D165B43013742436 | 0~6 | +1 | run_wear checkpoint (session 1790880923) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip12 | D165B43013742436 | 0~6 | +10000 | run_wear accept (session 1790880923) | cycle 10000→20000 |
| 2026-10-01 | chip12 | D165B43013742436 | 0~6 | +1 | run_wear checkpoint (session 1790880923) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip12 | D165B43013742436 | 0~6 | +10000 | run_wear accept (session 1790880923) | cycle 20000→30000 |
| 2026-10-01 | chip12 | D165B43013742436 | 0~6 | +1 | run_wear checkpoint (session 1790880923) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +10000 | run_wear accept (session 1790880923) | cycle 30000→40000 |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +1 | run_wear checkpoint (session 1790880923) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +10000 | run_wear accept (session 1790880923) | cycle 40000→50000 |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +1 | run_wear checkpoint (session 1790880923) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +10000 | run_wear accept (session 1790880923) | cycle 50000→60000 |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +1 | run_wear checkpoint (session 1790880923) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +100 | run_wear accept (session 1790851785) | cycle 0→100 |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +1 | run_wear checkpoint (session 1790851785) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +900 | run_wear accept (session 1790851785) | cycle 100→1000 |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +1 | run_wear checkpoint (session 1790851785) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +2000 | run_wear accept (session 1790851785) | cycle 1000→3000 |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +1 | run_wear checkpoint (session 1790851785) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +7000 | run_wear accept (session 1790851785) | cycle 3000→10000 |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +1 | run_wear checkpoint (session 1790851785) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +10000 | run_wear accept (session 1790851785) | cycle 10000→20000 |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +1 | run_wear checkpoint (session 1790851785) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +10000 | run_wear accept (session 1790851785) | cycle 20000→30000 |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +1 | run_wear checkpoint (session 1790851785) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +10000 | run_wear accept (session 1790851785) | cycle 30000→40000 |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +1 | run_wear checkpoint (session 1790851785) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +10000 | run_wear accept (session 1790851785) | cycle 40000→50000 |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +1 | run_wear checkpoint (session 1790851785) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +10000 | run_wear accept (session 1790879592) | cycle 50000→60000 |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +1 | run_wear checkpoint (session 1790879592) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +10000 | run_wear accept (session 1790879592) | cycle 60000→70000 |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +1 | run_wear checkpoint (session 1790879592) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +10000 | run_wear accept (session 1790879592) | cycle 70000→80000 |
| 2026-10-01 | chip17 | D1642C325331242E | 0~6 | +1 | run_wear checkpoint (session 1790879592) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-02 | chip17 | D1642C325331242E | 0~6 | +10000 | run_wear accept (session 1790879592) | cycle 80000→90000 |
| 2026-10-02 | chip17 | D1642C325331242E | 0~6 | +1 | run_wear checkpoint (session 1790879592) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-02 | chip17 | D1642C325331242E | 0~6 | +10000 | run_wear accept (session 1790879592) | cycle 90000→100000 |
| 2026-10-02 | chip17 | D1642C325331242E | 0~6 | +1 | run_wear checkpoint (session 1790879592) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +10000 | run_wear accept (session 1790880923) | cycle 60000→70000 |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +1 | run_wear checkpoint (session 1790880923) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +10000 | run_wear accept (session 1790880923) | cycle 70000→80000 |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +1 | run_wear checkpoint (session 1790880923) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +10000 | run_wear accept (session 1790880923) | cycle 80000→90000 |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +1 | run_wear checkpoint (session 1790880923) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +10000 | run_wear accept (session 1790880923) | cycle 90000→100000 |
| 2026-10-02 | chip12 | D165B43013742436 | 0~6 | +1 | run_wear checkpoint (session 1790880923) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-03 | chip12 | D165B43013742436 | 0~127 | +1 | flash_prep (batch 20261003T003713Z) |  |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +100 | run_wear accept (session 1790989701) | cycle 0→100 |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +1 | run_wear checkpoint (session 1790989701) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +900 | run_wear accept (session 1790989701) | cycle 100→1000 |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +1 | run_wear checkpoint (session 1790989701) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +2000 | run_wear accept (session 1790989701) | cycle 1000→3000 |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +1 | run_wear checkpoint (session 1790989701) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +7000 | run_wear accept (session 1790989701) | cycle 3000→10000 |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +1 | run_wear checkpoint (session 1790989701) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +10000 | run_wear accept (session 1790989701) | cycle 10000→20000 |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +1 | run_wear checkpoint (session 1790989701) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +10000 | run_wear accept (session 1790989701) | cycle 20000→30000 |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +1 | run_wear checkpoint (session 1790989701) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +10000 | run_wear accept (session 1790989701) | cycle 30000→40000 |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +1 | run_wear checkpoint (session 1790989701) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +10000 | run_wear accept (session 1790989701) | cycle 40000→50000 |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +1 | run_wear checkpoint (session 1790989701) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +10000 | run_wear accept (session 1790989701) | cycle 50000→60000 |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +1 | run_wear checkpoint (session 1790989701) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +10000 | run_wear accept (session 1790989701) | cycle 60000→70000 |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +1 | run_wear checkpoint (session 1790989701) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +10000 | run_wear accept (session 1790989701) | cycle 70000→80000 |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +1 | run_wear checkpoint (session 1790989701) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +10000 | run_wear accept (session 1790989701) | cycle 80000→90000 |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +1 | run_wear checkpoint (session 1790989701) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +10000 | run_wear accept (session 1790989701) | cycle 90000→100000 |
| 2026-10-03 | chip18 | D1652C218B613936 | 0~6 | +1 | run_wear checkpoint (session 1790989701) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-04 | chip18 | D1652C218B613936 | 0~127 | +1 | flash_prep (batch 20261004T003236Z) |  |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +100 | run_wear accept (session 1791078343) | cycle 0→100 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1791078343) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +900 | run_wear accept (session 1791078343) | cycle 100→1000 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1791078343) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +2000 | run_wear accept (session 1791078343) | cycle 1000→3000 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1791078343) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +7000 | run_wear accept (session 1791078343) | cycle 3000→10000 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1791078343) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1791078343) | cycle 10000→20000 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1791078343) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1791078343) | cycle 20000→30000 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1791078343) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1791078343) | cycle 30000→40000 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1791078343) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1791078343) | cycle 40000→50000 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1791078343) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1791078343) | cycle 50000→60000 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1791078343) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +9109 | run_wear accept (session 1791078343) | cycle 60000→69109 · error |
| 2026-10-04 | chip15 | D16314314B671B24 | 6 | ±1 | run_wear resume (session 1791123737) | reerase · ±1 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +891 | run_wear accept (session 1791123800) | cycle 69109→70000 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1791123800) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1791123800) | cycle 70000→80000 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1791123800) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1791123800) | cycle 80000→90000 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1791123800) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1791123800) | cycle 90000→100000 |
| 2026-10-04 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1791123800) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip15 | D16314314B671B24 | 0~127 | +1 | flash_prep (batch 20261005T020850Z) |  |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +100 | run_wear accept (session 1791175305) | cycle 0→100 |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +1 | run_wear checkpoint (session 1791175305) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +900 | run_wear accept (session 1791175305) | cycle 100→1000 |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +1 | run_wear checkpoint (session 1791175305) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +2000 | run_wear accept (session 1791175305) | cycle 1000→3000 |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +1 | run_wear checkpoint (session 1791175305) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +7000 | run_wear accept (session 1791175305) | cycle 3000→10000 |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +1 | run_wear checkpoint (session 1791175305) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +10000 | run_wear accept (session 1791175305) | cycle 10000→20000 |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +1 | run_wear checkpoint (session 1791175305) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +10000 | run_wear accept (session 1791175305) | cycle 20000→30000 |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +1 | run_wear checkpoint (session 1791175305) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +10000 | run_wear accept (session 1791175305) | cycle 30000→40000 |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +1 | run_wear checkpoint (session 1791175305) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +10000 | run_wear accept (session 1791175305) | cycle 40000→50000 |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +1 | run_wear checkpoint (session 1791175305) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +10000 | run_wear accept (session 1791175305) | cycle 50000→60000 |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +1 | run_wear checkpoint (session 1791175305) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +10000 | run_wear accept (session 1791175305) | cycle 60000→70000 |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +1 | run_wear checkpoint (session 1791175305) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +10000 | run_wear accept (session 1791175305) | cycle 70000→80000 |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +1 | run_wear checkpoint (session 1791175305) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +10000 | run_wear accept (session 1791175305) | cycle 80000→90000 |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +1 | run_wear checkpoint (session 1791175305) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +10000 | run_wear accept (session 1791175305) | cycle 90000→100000 |
| 2026-10-05 | chip10 | DF685453E7791531 | 0~6 | +1 | run_wear checkpoint (session 1791175305) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip10 | DF685453E7791531 | 0~127 | +1 | flash_prep (batch 20261006T002446Z) |  |
| 2026-10-06 | chip02 | D1642C74E7134527 | 512 | +1 | run_wear tally-erase (session 1791280528) | tally erase · 지운 값 a=1 b=1 |
| 2026-10-06 | chip02 | D1642C74E7134527 | 1536 | +1 | run_wear tally-erase (session 1791280528) | tally erase · 지운 값 a=1 b=1 |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +100 | run_wear accept (session 1791280572) | cycle 0→100 |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1791280572) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +900 | run_wear accept (session 1791280572) | cycle 100→1000 |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1791280572) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +2000 | run_wear accept (session 1791280572) | cycle 1000→3000 |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1791280572) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +7000 | run_wear accept (session 1791280572) | cycle 3000→10000 |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1791280572) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1791280572) | cycle 10000→20000 |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1791280572) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1791280572) | cycle 20000→30000 |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1791280572) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1791280572) | cycle 30000→40000 |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1791280572) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1791280572) | cycle 40000→50000 |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1791280572) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1791280572) | cycle 50000→60000 |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1791280572) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1791280572) | cycle 60000→70000 |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1791280572) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1791280572) | cycle 70000→80000 |
| 2026-10-06 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1791280572) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-07 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1791280572) | cycle 80000→90000 |
| 2026-10-07 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1791280572) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-07 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1791280572) | cycle 90000→100000 |
| 2026-10-07 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1791280572) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-07 | chip02 | D1642C74E7134527 | 0~127 | +1 | flash_prep (batch 20261007T034458Z) |  |
| 2026-10-07 | chip16 | D165906063442A33 | 0~127 | +1 | flash_prep (batch 20261007T034756Z) |  |
| 2026-10-04 | chip14 | DF678C14CF384F30 | 0~6 | +100 | run_wear accept (session 1791089978) | cycle 0→100 |
| 2026-10-04 | chip14 | DF678C14CF384F30 | 0~6 | +1 | run_wear checkpoint (session 1791089978) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0 | ±1 | run_wear resume (session 1791201309) | reerase · ±1 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 1 | ±1 | run_wear resume (session 1791201309) | reerase · ±1 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 2 | ±1 | run_wear resume (session 1791201309) | reerase · ±1 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 3 | ±1 | run_wear resume (session 1791201309) | reerase · ±1 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 4 | ±1 | run_wear resume (session 1791201309) | reerase · ±1 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 5 | ±1 | run_wear resume (session 1791201309) | reerase · ±1 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 6 | ±1 | run_wear resume (session 1791201309) | reerase · ±1 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +300 | run_wear accept (session 1791201358) | cycle 100→400 · error |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0 | ±1 | run_wear resume (session 1791201933) | reerase · ±1 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 1 | ±1 | run_wear resume (session 1791201933) | reerase · ±1 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | -1 | run_wear accept (ledger correction, session 1791201358/1791201933) | erase_fail@400, tally=300·host_log=400 — 완료 확정 상한 399로 보정 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | -1 | 수기 정정 (session 1791201358/1791201933) | erase_fail@400, tally=300·host_log=400 — 완료 확정 상한 399로 보정 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +1 | 수기 정정 (session 1791201933) | 직전 -1 정정 행 중복 입력 상쇄 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +601 | run_wear accept (session 1791204058) | cycle 399→1000 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +1 | run_wear checkpoint (session 1791204058) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +2000 | run_wear accept (session 1791204058) | cycle 1000→3000 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +1 | run_wear checkpoint (session 1791204058) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +7000 | run_wear accept (session 1791204058) | cycle 3000→10000 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +1 | run_wear checkpoint (session 1791204058) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +10000 | run_wear accept (session 1791204058) | cycle 10000→20000 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +1 | run_wear checkpoint (session 1791204058) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +10000 | run_wear accept (session 1791204058) | cycle 20000→30000 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +1 | run_wear checkpoint (session 1791204058) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +10000 | run_wear accept (session 1791204058) | cycle 30000→40000 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +1 | run_wear checkpoint (session 1791204058) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +10000 | run_wear accept (session 1791204058) | cycle 40000→50000 |
| 2026-10-05 | chip14 | DF678C14CF384F30 | 0~6 | +1 | run_wear checkpoint (session 1791204058) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip14 | DF678C14CF384F30 | 0~6 | +10000 | run_wear accept (session 1791204058) | cycle 50000→60000 |
| 2026-10-06 | chip14 | DF678C14CF384F30 | 0~6 | +1 | run_wear checkpoint (session 1791204058) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip14 | DF678C14CF384F30 | 0~6 | +10000 | run_wear accept (session 1791204058) | cycle 60000→70000 |
| 2026-10-06 | chip14 | DF678C14CF384F30 | 0~6 | +1 | run_wear checkpoint (session 1791204058) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip14 | DF678C14CF384F30 | 0~6 | +10000 | run_wear accept (session 1791204058) | cycle 70000→80000 |
| 2026-10-06 | chip14 | DF678C14CF384F30 | 0~6 | +1 | run_wear checkpoint (session 1791204058) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip14 | DF678C14CF384F30 | 0~6 | +10000 | run_wear accept (session 1791204058) | cycle 80000→90000 |
| 2026-10-06 | chip14 | DF678C14CF384F30 | 0~6 | +1 | run_wear checkpoint (session 1791204058) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-06 | chip14 | DF678C14CF384F30 | 0~6 | +10000 | run_wear accept (session 1791204058) | cycle 90000→100000 |
| 2026-10-06 | chip14 | DF678C14CF384F30 | 0~6 | +1 | run_wear checkpoint (session 1791204058) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-07 | chip14 | DF678C14CF384F30 | 0~127 | +1 | flash_prep (batch 20261007T013209Z) |  |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +100 | run_wear accept (session 1791434740) | cycle 0→100 |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +1 | run_wear checkpoint (session 1791434740) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +900 | run_wear accept (session 1791434740) | cycle 100→1000 |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +1 | run_wear checkpoint (session 1791434740) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +2000 | run_wear accept (session 1791434740) | cycle 1000→3000 |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +1 | run_wear checkpoint (session 1791434740) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +7000 | run_wear accept (session 1791434740) | cycle 3000→10000 |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +1 | run_wear checkpoint (session 1791434740) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +10000 | run_wear accept (session 1791434740) | cycle 10000→20000 |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +1 | run_wear checkpoint (session 1791434740) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +10000 | run_wear accept (session 1791434740) | cycle 20000→30000 |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +1 | run_wear checkpoint (session 1791434740) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +10000 | run_wear accept (session 1791434740) | cycle 30000→40000 |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +1 | run_wear checkpoint (session 1791434740) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +10000 | run_wear accept (session 1791434740) | cycle 40000→50000 |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +1 | run_wear checkpoint (session 1791434740) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +10000 | run_wear accept (session 1791434740) | cycle 50000→60000 |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +1 | run_wear checkpoint (session 1791434740) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +10000 | run_wear accept (session 1791434740) | cycle 60000→70000 |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +1 | run_wear checkpoint (session 1791434740) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +10000 | run_wear accept (session 1791434740) | cycle 70000→80000 |
| 2026-10-08 | chip16 | D165906063442A33 | 0~6 | +1 | run_wear checkpoint (session 1791434740) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-09 | chip16 | D165906063442A33 | 0~6 | +10000 | run_wear accept (session 1791434740) | cycle 80000→90000 |
| 2026-10-09 | chip16 | D165906063442A33 | 0~6 | +1 | run_wear checkpoint (session 1791434740) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-09 | chip16 | D165906063442A33 | 0~6 | +7957 | run_wear accept (session 1791434740) | cycle 90000→97957 · error |
| 2026-10-09 | chip16 | D165906063442A33 | 0 | ±1 | run_wear resume (session 1791523104) | reerase · ±1 |
| 2026-10-09 | chip16 | D165906063442A33 | 1 | ±1 | run_wear resume (session 1791523104) | reerase · ±1 |
| 2026-10-09 | chip16 | D165906063442A33 | 2 | ±1 | run_wear resume (session 1791523104) | reerase · ±1 |
| 2026-10-09 | chip16 | D165906063442A33 | 3 | ±1 | run_wear resume (session 1791523104) | reerase · ±1 |
| 2026-10-09 | chip16 | D165906063442A33 | 4 | ±1 | run_wear resume (session 1791523104) | reerase · ±1 |
| 2026-10-09 | chip16 | D165906063442A33 | 0~6 | +2043 | run_wear accept (session 1791523150) | cycle 97957→100000 |
| 2026-10-09 | chip16 | D165906063442A33 | 0~6 | +1 | run_wear checkpoint (session 1791523150) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-09 | chip16 | D165906063442A33 | 0~127 | +1 | flash_prep (batch 20261009T060753Z) |  |
| 2026-10-11 | chip06 | D16428231B4E182B | 0~6 | +8000 | run_wear accept (session 1791740291) | cycle 12000→20000 |
| 2026-10-11 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791740291) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-11 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791740291) | cycle 20000→30000 |
| 2026-10-11 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791740291) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-11 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791740291) | cycle 30000→40000 |
| 2026-10-11 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791740291) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-11 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791740291) | cycle 40000→50000 |
| 2026-10-11 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791740291) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791740291) | cycle 50000→60000 |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791740291) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791740291) | cycle 60000→70000 |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791740291) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791740291) | cycle 70000→80000 |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791740291) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791740291) | cycle 80000→90000 |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791740291) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791740291) | cycle 90000→100000 |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791740291) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791800419) | cycle 100000→110000 |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791800419) | 체크포인트 110000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791800419) | cycle 110000→120000 |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791800419) | 체크포인트 120000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791800419) | cycle 120000→130000 |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791800419) | 체크포인트 130000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791800419) | cycle 130000→140000 |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791800419) | 체크포인트 140000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791800419) | cycle 140000→150000 |
| 2026-10-12 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791800419) | 체크포인트 150000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-13 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791800419) | cycle 150000→160000 |
| 2026-10-13 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791800419) | 체크포인트 160000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-13 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791800419) | cycle 160000→170000 |
| 2026-10-13 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791800419) | 체크포인트 170000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-13 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791800419) | cycle 170000→180000 |
| 2026-10-13 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791800419) | 체크포인트 180000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-13 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791800419) | cycle 180000→190000 |
| 2026-10-13 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791800419) | 체크포인트 190000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-13 | chip06 | D16428231B4E182B | 0~6 | +10000 | run_wear accept (session 1791800419) | cycle 190000→200000 |
| 2026-10-13 | chip06 | D16428231B4E182B | 0~6 | +1 | run_wear checkpoint (session 1791800419) | 체크포인트 200000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-13 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1791904816) | cycle 100000→110000 |
| 2026-10-13 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1791904816) | 체크포인트 110000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-13 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1791904816) | cycle 110000→120000 |
| 2026-10-13 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1791904816) | 체크포인트 120000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-13 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1791904816) | cycle 120000→130000 |
| 2026-10-13 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1791904816) | 체크포인트 130000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-13 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1791904816) | cycle 130000→140000 |
| 2026-10-13 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1791904816) | 체크포인트 140000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-14 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1791904816) | cycle 140000→150000 |
| 2026-10-14 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1791904816) | 체크포인트 150000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-14 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1791904816) | cycle 150000→160000 |
| 2026-10-14 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1791904816) | 체크포인트 160000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-14 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1791904816) | cycle 160000→170000 |
| 2026-10-14 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1791904816) | 체크포인트 170000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-14 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1791904816) | cycle 170000→180000 |
| 2026-10-14 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1791904816) | 체크포인트 180000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-14 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1791904816) | cycle 180000→190000 |
| 2026-10-14 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1791904816) | 체크포인트 190000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-14 | chip09 | D1657C9713633921 | 0~6 | +10000 | run_wear accept (session 1791904816) | cycle 190000→200000 |
| 2026-10-14 | chip09 | D1657C9713633921 | 0~6 | +1 | run_wear checkpoint (session 1791904816) | 체크포인트 200000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +100 | run_wear accept (session 1792494617) | cycle 0→100 |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +1 | run_wear checkpoint (session 1792494617) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +900 | run_wear accept (session 1792494617) | cycle 100→1000 |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +1 | run_wear checkpoint (session 1792494617) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +2000 | run_wear accept (session 1792494617) | cycle 1000→3000 |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +1 | run_wear checkpoint (session 1792494617) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +7000 | run_wear accept (session 1792494617) | cycle 3000→10000 |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +1 | run_wear checkpoint (session 1792494617) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +10000 | run_wear accept (session 1792494617) | cycle 10000→20000 |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +1 | run_wear checkpoint (session 1792494617) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +10000 | run_wear accept (session 1792494617) | cycle 20000→30000 |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +1 | run_wear checkpoint (session 1792494617) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +10000 | run_wear accept (session 1792494617) | cycle 30000→40000 |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +1 | run_wear checkpoint (session 1792494617) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +10000 | run_wear accept (session 1792494617) | cycle 40000→50000 |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +1 | run_wear checkpoint (session 1792494617) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +10000 | run_wear accept (session 1792494617) | cycle 50000→60000 |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +1 | run_wear checkpoint (session 1792494617) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +10000 | run_wear accept (session 1792494617) | cycle 60000→70000 |
| 2026-10-20 | chip24 | D1656C51CF672034 | 0~6 | +1 | run_wear checkpoint (session 1792494617) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-21 | chip24 | D1656C51CF672034 | 0~6 | +10000 | run_wear accept (session 1792494617) | cycle 70000→80000 |
| 2026-10-21 | chip24 | D1656C51CF672034 | 0~6 | +1 | run_wear checkpoint (session 1792494617) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-21 | chip24 | D1656C51CF672034 | 0~6 | +10000 | run_wear accept (session 1792494617) | cycle 80000→90000 |
| 2026-10-21 | chip24 | D1656C51CF672034 | 0~6 | +1 | run_wear checkpoint (session 1792494617) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-21 | chip24 | D1656C51CF672034 | 0~6 | +10000 | run_wear accept (session 1792494617) | cycle 90000→100000 |
| 2026-10-21 | chip24 | D1656C51CF672034 | 0~6 | +1 | run_wear checkpoint (session 1792494617) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-21 | chip24 | D1656C51CF672034 | 0~127 | +1 | flash_prep (batch 20261021T065958Z) |  |
| 2026-10-14 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1791990254) | cycle 100000→110000 |
| 2026-10-14 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1791990254) | 체크포인트 110000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-14 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1791990254) | cycle 110000→120000 |
| 2026-10-14 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1791990254) | 체크포인트 120000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-14 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1791990254) | cycle 120000→130000 |
| 2026-10-14 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1791990254) | 체크포인트 130000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1791990254) | cycle 130000→140000 |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1791990254) | 체크포인트 140000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1791990254) | cycle 140000→150000 |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1791990254) | 체크포인트 150000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1791990254) | cycle 150000→160000 |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1791990254) | 체크포인트 160000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1791990254) | cycle 160000→170000 |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1791990254) | 체크포인트 170000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1791990254) | cycle 170000→180000 |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1791990254) | 체크포인트 180000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1791990254) | cycle 180000→190000 |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1791990254) | 체크포인트 190000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +10000 | run_wear accept (session 1791990254) | cycle 190000→200000 |
| 2026-10-15 | chip03 | D1628C10C3433F33 | 0~6 | +1 | run_wear checkpoint (session 1791990254) | 체크포인트 200000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-15 | chip21 | D1659431272A2339 | 0~127 | +1 | flash_prep (batch 20261015T154301Z) |  |
| 2026-10-15 | chip22 | D163C424D305372D | 0~127 | +1 | flash_prep (batch 20261015T154743Z) |  |
| 2026-10-15 | chip23 | D16660141F1B132F | 0~127 | +1 | flash_prep (batch 20261015T155317Z) |  |
| 2026-10-15 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1792080192) | cycle 100000→110000 |
| 2026-10-15 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1792080192) | 체크포인트 110000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-15 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1792080192) | cycle 110000→120000 |
| 2026-10-15 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1792080192) | 체크포인트 120000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-15 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1792080192) | cycle 120000→130000 |
| 2026-10-15 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1792080192) | 체크포인트 130000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1792080192) | cycle 130000→140000 |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1792080192) | 체크포인트 140000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1792080192) | cycle 140000→150000 |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1792080192) | 체크포인트 150000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1792080192) | cycle 150000→160000 |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1792080192) | 체크포인트 160000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1792080192) | cycle 160000→170000 |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1792080192) | 체크포인트 170000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1792080192) | cycle 170000→180000 |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1792080192) | 체크포인트 180000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1792080192) | cycle 180000→190000 |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1792080192) | 체크포인트 190000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +10000 | run_wear accept (session 1792080192) | cycle 190000→200000 |
| 2026-10-16 | chip15 | D16314314B671B24 | 0~6 | +1 | run_wear checkpoint (session 1792080192) | 체크포인트 200000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-16 | chip21 | D1659431272A2339 | 0~6 | +100 | run_wear accept (session 1792170748) | cycle 0→100 |
| 2026-10-16 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-16 | chip21 | D1659431272A2339 | 0~6 | +900 | run_wear accept (session 1792170748) | cycle 100→1000 |
| 2026-10-16 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-16 | chip21 | D1659431272A2339 | 0~6 | +2000 | run_wear accept (session 1792170748) | cycle 1000→3000 |
| 2026-10-16 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-16 | chip21 | D1659431272A2339 | 0~6 | +7000 | run_wear accept (session 1792170748) | cycle 3000→10000 |
| 2026-10-16 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-16 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 10000→20000 |
| 2026-10-16 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-16 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 20000→30000 |
| 2026-10-16 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 30000→40000 |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 40000→50000 |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 50000→60000 |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 60000→70000 |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 70000→80000 |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 80000→90000 |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 90000→100000 |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 100000→110000 |
| 2026-10-17 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 110000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 110000→120000 |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 120000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 120000→130000 |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 130000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 130000→140000 |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 140000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 140000→150000 |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 150000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 150000→160000 |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 160000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 160000→170000 |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 170000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 170000→180000 |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 180000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 180000→190000 |
| 2026-10-18 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 190000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-19 | chip21 | D1659431272A2339 | 0~6 | +10000 | run_wear accept (session 1792170748) | cycle 190000→200000 |
| 2026-10-19 | chip21 | D1659431272A2339 | 0~6 | +1 | run_wear checkpoint (session 1792170748) | 체크포인트 200000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +100 | run_wear accept (session 1792205864) | cycle 0→100 |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +1 | run_wear checkpoint (session 1792205864) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +900 | run_wear accept (session 1792205864) | cycle 100→1000 |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +1 | run_wear checkpoint (session 1792205864) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +2000 | run_wear accept (session 1792205864) | cycle 1000→3000 |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +1 | run_wear checkpoint (session 1792205864) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +7000 | run_wear accept (session 1792205864) | cycle 3000→10000 |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +1 | run_wear checkpoint (session 1792205864) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +10000 | run_wear accept (session 1792205864) | cycle 10000→20000 |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +1 | run_wear checkpoint (session 1792205864) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +10000 | run_wear accept (session 1792205864) | cycle 20000→30000 |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +1 | run_wear checkpoint (session 1792205864) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +10000 | run_wear accept (session 1792205864) | cycle 30000→40000 |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +1 | run_wear checkpoint (session 1792205864) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +10000 | run_wear accept (session 1792205864) | cycle 40000→50000 |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +1 | run_wear checkpoint (session 1792205864) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +10000 | run_wear accept (session 1792205864) | cycle 50000→60000 |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +1 | run_wear checkpoint (session 1792205864) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +10000 | run_wear accept (session 1792205864) | cycle 60000→70000 |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +1 | run_wear checkpoint (session 1792205864) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +10000 | run_wear accept (session 1792205864) | cycle 70000→80000 |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +1 | run_wear checkpoint (session 1792205864) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +10000 | run_wear accept (session 1792205864) | cycle 80000→90000 |
| 2026-10-17 | chip22 | D163C424D305372D | 0~6 | +1 | run_wear checkpoint (session 1792205864) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip22 | D163C424D305372D | 0~6 | +10000 | run_wear accept (session 1792205864) | cycle 90000→100000 |
| 2026-10-18 | chip22 | D163C424D305372D | 0~6 | +1 | run_wear checkpoint (session 1792205864) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-19 | chip24 | D1656C51CF672034 | 0~127 | +1 | flash_prep (batch 20261019T043858Z) |  |
| 2026-10-19 | chip25 | D1666C67A72B2835 | 0~127 | +1 | flash_prep (batch 20261019T044428Z) |  |
| 2026-10-19 | chip07 | D1629835DB334534 | 4 | ±1 | run_wear resume (session 1792429311) | reerase · ±1 |
| 2026-10-19 | chip07 | D1629835DB334534 | 5 | ±1 | run_wear resume (session 1792429311) | reerase · ±1 |
| 2026-10-19 | chip07 | D1629835DB334534 | 6 | ±1 | run_wear resume (session 1792429311) | reerase · ±1 |
| 2026-10-19 | chip07 | D1629835DB334534 | 0~6 | +3600 | run_wear accept (session 1792387087) | 정정 행 — 10/19 15:01 PC 전원 상실로 호스트 로그 유실, 칩 tally 103,600 기준(100,000→103,600). A 행 없음 |
| 2026-10-19 | chip07 | D1629835DB334534 | 0~6 | +6400 | run_wear accept (session 1792429510) | cycle 103600→110000 |
| 2026-10-19 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1792429510) | 체크포인트 110000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-19 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1792429510) | cycle 110000→120000 |
| 2026-10-19 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1792429510) | 체크포인트 120000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-19 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1792429510) | cycle 120000→130000 |
| 2026-10-19 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1792429510) | 체크포인트 130000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1792429510) | cycle 130000→140000 |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1792429510) | 체크포인트 140000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1792429510) | cycle 140000→150000 |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1792429510) | 체크포인트 150000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1792429510) | cycle 150000→160000 |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1792429510) | 체크포인트 160000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1792429510) | cycle 160000→170000 |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1792429510) | 체크포인트 170000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +8137 | run_wear accept (session 1792429510) | cycle 170000→178137 · error |
| 2026-10-20 | chip07 | D1629835DB334534 | 0 | ±1 | run_wear resume (session 1792494375) | reerase · ±1 |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +663 | run_wear accept (session 1792493738) | 정정 행 — 계획 확인용으로 띄운 accept 가 취소되지 않고 START(178,137 → 178,800, tally 기준). 호스트를 중단시켜 A 행 유실 |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +1200 | run_wear accept (session 1792494559) | cycle 178800→180000 |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1792494559) | 체크포인트 180000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1792494559) | cycle 180000→190000 |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1792494559) | 체크포인트 190000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +10000 | run_wear accept (session 1792494559) | cycle 190000→200000 |
| 2026-10-20 | chip07 | D1629835DB334534 | 0~6 | +1 | run_wear checkpoint (session 1792494559) | 체크포인트 200000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1792520588) | cycle 100000→110000 |
| 2026-10-20 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1792520588) | 체크포인트 110000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-20 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1792520588) | cycle 110000→120000 |
| 2026-10-20 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1792520588) | 체크포인트 120000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1792520588) | cycle 120000→130000 |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1792520588) | 체크포인트 130000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1792520588) | cycle 130000→140000 |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1792520588) | 체크포인트 140000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1792520588) | cycle 140000→150000 |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1792520588) | 체크포인트 150000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1792520588) | cycle 150000→160000 |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1792520588) | 체크포인트 160000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1792520588) | cycle 160000→170000 |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1792520588) | 체크포인트 170000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1792520588) | cycle 170000→180000 |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1792520588) | 체크포인트 180000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1792520588) | cycle 180000→190000 |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1792520588) | 체크포인트 190000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +10000 | run_wear accept (session 1792520588) | cycle 190000→200000 |
| 2026-10-21 | chip02 | D1642C74E7134527 | 0~6 | +1 | run_wear checkpoint (session 1792520588) | 체크포인트 200000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip22 | D163C424D305372D | 0~127 | +1 | flash_prep (batch 20261018T041648Z) |  |
| 2026-10-18 | chip23 | D16660141F1B132F | 512 | +1 | run_wear tally-erase (session 1792309720) | tally erase · 지운 값 a=0 b=0 |
| 2026-10-18 | chip23 | D16660141F1B132F | 1536 | +1 | run_wear tally-erase (session 1792309720) | tally erase · 지운 값 a=0 b=0 |
| 2026-10-18 | chip23 | D16660141F1B132F | 0~6 | +100 | run_wear accept (session 1792309823) | cycle 0→100 |
| 2026-10-18 | chip23 | D16660141F1B132F | 0~6 | +1 | run_wear checkpoint (session 1792309823) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip23 | D16660141F1B132F | 0~6 | +900 | run_wear accept (session 1792309823) | cycle 100→1000 |
| 2026-10-18 | chip23 | D16660141F1B132F | 0~6 | +1 | run_wear checkpoint (session 1792309823) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip23 | D16660141F1B132F | 0 | ±1 | run_wear resume (session 1792312085) | reerase · ±1 |
| 2026-10-18 | chip23 | D16660141F1B132F | 1 | ±1 | run_wear resume (session 1792312085) | reerase · ±1 |
| 2026-10-18 | chip23 | D16660141F1B132F | 2 | ±1 | run_wear resume (session 1792312085) | reerase · ±1 |
| 2026-10-18 | chip23 | D16660141F1B132F | 0~6 | +900 | run_wear accept (ledger correction, session 1792312085) | cycle 1000→1900 — USB link drop 후 tally=1900 채택 |
| 2026-10-18 | chip23 | D16660141F1B132F | 0~6 | +1100 | run_wear accept (session 1792312282) | cycle 1900→3000 |
| 2026-10-18 | chip23 | D16660141F1B132F | 0~6 | +1 | run_wear checkpoint (session 1792312282) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip23 | D16660141F1B132F | 0~6 | +7000 | run_wear accept (session 1792312282) | cycle 3000→10000 |
| 2026-10-18 | chip23 | D16660141F1B132F | 0~6 | +1 | run_wear checkpoint (session 1792312282) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-18 | chip23 | D16660141F1B132F | 0~6 | +10000 | run_wear accept (session 1792312282) | cycle 10000→20000 |
| 2026-10-18 | chip23 | D16660141F1B132F | 0~6 | +1 | run_wear checkpoint (session 1792312282) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-25 | chip26 | D16518B58F503638 | 0~127 | +1 | flash_prep (batch 20261025T130546Z) |  |
| 2026-10-25 | chip30 | D1628C6597471430 | 0~127 | +1 | flash_prep (batch 20261025T131440Z) |  |
| 2026-10-25 | chip31 | D1641086635D0E37 | 0~127 | +1 | flash_prep (batch 20261025T131755Z) |  |
| 2026-10-25 | chip32 | DF603D0357252F26 | 0~127 | +1 | flash_prep (batch 20261025T132450Z) |  |
| 2026-10-25 | chip33 | DF6858705F745F33 | 0~127 | +1 | flash_prep (batch 20261025T134153Z) |  |
| 2026-10-25 | chip34 | DF6738825B416137 | 0~127 | +1 | flash_prep (batch 20261025T134537Z) |  |
| 2026-10-25 | chip35 | DF6994870F4F412F | 0~127 | +1 | flash_prep (batch 20261025T134829Z) |  |
| 2026-10-25 | chip36 | CA6194A2C32F0733 | 0~127 | +1 | flash_prep (batch 20261025T135109Z) |  |
| 2026-10-25 | chip37 | D166B805DF3C2638 | 0~127 | +1 | flash_prep (batch 20261025T135546Z) |  |
| 2026-10-25 | chip38 | D163808443284C2D | 0~127 | +1 | flash_prep (batch 20261025T135856Z) |  |
| 2026-10-25 | chip39 | DF603D0357693E33 | 0~127 | +1 | flash_prep (batch 20261025T140650Z) |  |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +100 | run_wear accept (session 1792996750) | cycle 0→100 |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +1 | run_wear checkpoint (session 1792996750) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +900 | run_wear accept (session 1792996750) | cycle 100→1000 |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +1 | run_wear checkpoint (session 1792996750) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +2000 | run_wear accept (session 1792996750) | cycle 1000→3000 |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +1 | run_wear checkpoint (session 1792996750) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +7000 | run_wear accept (session 1792996750) | cycle 3000→10000 |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +1 | run_wear checkpoint (session 1792996750) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +10000 | run_wear accept (session 1792996750) | cycle 10000→20000 |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +1 | run_wear checkpoint (session 1792996750) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +10000 | run_wear accept (session 1792996750) | cycle 20000→30000 |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +1 | run_wear checkpoint (session 1792996750) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +3100 | run_wear accept (session 1792996750) | cycle 30000→33100 · error |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +6900 | run_wear accept (session 1793025714) | cycle 33100→40000 |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +1 | run_wear checkpoint (session 1793025714) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +10000 | run_wear accept (session 1793025714) | cycle 40000→50000 |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +1 | run_wear checkpoint (session 1793025714) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +10000 | run_wear accept (session 1793025714) | cycle 50000→60000 |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +1 | run_wear checkpoint (session 1793025714) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +10000 | run_wear accept (session 1793025714) | cycle 60000→70000 |
| 2026-10-26 | chip26 | D16518B58F503638 | 0~6 | +1 | run_wear checkpoint (session 1793025714) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-01 | chip26 | D16518B58F503638 | 0~127 | +1 | flash_prep (batch 20261101T142328Z) |  |
| 2026-11-01 | chip23 | D16660141F1B132F | 0~127 | +1 | flash_prep (batch 20261101T142549Z) |  |
| 2026-11-05 | chip08 | D16414615B564524 | 0~6 | +100 | run_wear accept (session 1793893689) | cycle 0→100 |
| 2026-11-05 | chip08 | D16414615B564524 | 0~6 | +1 | run_wear checkpoint (session 1793893689) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-05 | chip08 | D16414615B564524 | 0~6 | +900 | run_wear accept (session 1793893689) | cycle 100→1000 |
| 2026-11-05 | chip08 | D16414615B564524 | 0~6 | +1 | run_wear checkpoint (session 1793893689) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-05 | chip08 | D16414615B564524 | 0~6 | +2000 | run_wear accept (session 1793893689) | cycle 1000→3000 |
| 2026-11-05 | chip08 | D16414615B564524 | 0~6 | +1 | run_wear checkpoint (session 1793893689) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-05 | chip08 | D16414615B564524 | 0~6 | +7000 | run_wear accept (session 1793893689) | cycle 3000→10000 |
| 2026-11-05 | chip08 | D16414615B564524 | 0~6 | +1 | run_wear checkpoint (session 1793893689) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-05 | chip08 | D16414615B564524 | 0~6 | +10000 | run_wear accept (session 1793893689) | cycle 10000→20000 |
| 2026-11-05 | chip08 | D16414615B564524 | 0~6 | +1 | run_wear checkpoint (session 1793893689) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-05 | chip08 | D16414615B564524 | 0~6 | +10000 | run_wear accept (session 1793893689) | cycle 20000→30000 |
| 2026-11-05 | chip08 | D16414615B564524 | 0~6 | +1 | run_wear checkpoint (session 1793893689) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-05 | chip08 | D16414615B564524 | 0~127 | +1 | flash_prep (batch 20261105T235448Z) |  |
| 2026-11-06 | chip26 | D16518B58F503638 | 0~127 | +1 | flash_prep (batch 20261106T012331Z) |  |
| 2026-11-06 | chip26 | D16518B58F503638 | 0~127 | +1 | flash_prep (batch 20261106T061759Z) |  |
| 2026-11-06 | chip26 | D16518B58F503638 | 0~127 | +1 | flash_prep (batch 20261106T065223Z) |  |
| 2026-11-06 | chip26 | D16518B58F503638 | 0~127 | +1 | flash_prep (batch 20261106T070545Z) |  |
| 2026-11-06 | chip06 | D16428231B4E182B | 0~127 | +1 | flash_prep (batch 20261106T072052Z) |  |
| 2026-11-06 | chip26 | D16518B58F503638 | 0~127 | +1 | flash_prep (batch 20261106T073545Z) |  |
| 2026-11-06 | chip26 | D16518B58F503638 | 0~127 | +1 | flash_prep (batch 20261106T080601Z) |  |
| 2026-11-06 | chip26 | D16518B58F503638 | 0~127 | +1 | flash_prep (batch 20261106T093039Z) |  |
| 2026-11-22 | chip26 | D16518B58F503638 | 0~127 | +1 | flash_prep (batch 20261122T124101Z) |  |
| 2026-11-24 | chip08 | D16414615B564524 | 0~6 | +10000 | run_wear accept (session 1795524494) | cycle 30000→40000 |
| 2026-11-24 | chip08 | D16414615B564524 | 0~6 | +1 | run_wear checkpoint (session 1795524494) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-25 | chip08 | D16414615B564524 | 0~6 | +10000 | run_wear accept (session 1795524494) | cycle 40000→50000 |
| 2026-11-25 | chip08 | D16414615B564524 | 0~6 | +1 | run_wear checkpoint (session 1795524494) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-25 | chip08 | D16414615B564524 | 0~6 | +10000 | run_wear accept (session 1795524494) | cycle 50000→60000 |
| 2026-11-25 | chip08 | D16414615B564524 | 0~6 | +1 | run_wear checkpoint (session 1795524494) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-25 | chip08 | D16414615B564524 | 0~6 | +10000 | run_wear accept (session 1795524494) | cycle 60000→70000 |
| 2026-11-25 | chip08 | D16414615B564524 | 0~6 | +1 | run_wear checkpoint (session 1795524494) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-25 | chip08 | D16414615B564524 | 0~6 | +10000 | run_wear accept (session 1795524494) | cycle 70000→80000 |
| 2026-11-25 | chip08 | D16414615B564524 | 0~6 | +1 | run_wear checkpoint (session 1795524494) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-25 | chip08 | D16414615B564524 | 0~6 | +10000 | run_wear accept (session 1795524494) | cycle 80000→90000 |
| 2026-11-25 | chip08 | D16414615B564524 | 0~6 | +1 | run_wear checkpoint (session 1795524494) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-25 | chip08 | D16414615B564524 | 0~6 | +10000 | run_wear accept (session 1795524494) | cycle 90000→100000 |
| 2026-11-25 | chip08 | D16414615B564524 | 0~6 | +1 | run_wear checkpoint (session 1795524494) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-25 | chip08 | D16414615B564524 | 0~127 | +1 | flash_prep (batch 20261125T171028Z) |  |
| 2026-11-25 | chip25 | D1666C67A72B2835 | 0~6 | +100 | run_wear accept (session 1795627244) | cycle 0→100 |
| 2026-11-25 | chip25 | D1666C67A72B2835 | 0~6 | +1 | run_wear checkpoint (session 1795627244) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-25 | chip25 | D1666C67A72B2835 | 0~6 | +900 | run_wear accept (session 1795627244) | cycle 100→1000 |
| 2026-11-25 | chip25 | D1666C67A72B2835 | 0~6 | +1 | run_wear checkpoint (session 1795627244) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-25 | chip25 | D1666C67A72B2835 | 0~6 | +2000 | run_wear accept (session 1795627244) | cycle 1000→3000 |
| 2026-11-25 | chip25 | D1666C67A72B2835 | 0~6 | +1 | run_wear checkpoint (session 1795627244) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-25 | chip25 | D1666C67A72B2835 | 0~6 | +7000 | run_wear accept (session 1795627244) | cycle 3000→10000 |
| 2026-11-25 | chip25 | D1666C67A72B2835 | 0~6 | +1 | run_wear checkpoint (session 1795627244) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-25 | chip25 | D1666C67A72B2835 | 0~6 | +10000 | run_wear accept (session 1795627244) | cycle 10000→20000 |
| 2026-11-25 | chip25 | D1666C67A72B2835 | 0~6 | +1 | run_wear checkpoint (session 1795627244) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-25 | chip25 | D1666C67A72B2835 | 0~6 | +10000 | run_wear accept (session 1795627244) | cycle 20000→30000 |
| 2026-11-25 | chip25 | D1666C67A72B2835 | 0~6 | +1 | run_wear checkpoint (session 1795627244) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 0~6 | +10000 | run_wear accept (session 1795627244) | cycle 30000→40000 |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 0~6 | +1 | run_wear checkpoint (session 1795627244) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 0~6 | +259 | run_wear accept (session 1795627244) | cycle 40000→40259 · error |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 4 | ±1 | run_wear resume (session 1795700729) | reerase · ±1 |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 5 | ±1 | run_wear resume (session 1795700729) | reerase · ±1 |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 6 | ±1 | run_wear resume (session 1795700729) | reerase · ±1 |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 0~6 | +9741 | run_wear accept (session 1795700791) | cycle 40259→50000 |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 0~6 | +1 | run_wear checkpoint (session 1795700791) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 0~6 | +10000 | run_wear accept (session 1795700791) | cycle 50000→60000 |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 0~6 | +1 | run_wear checkpoint (session 1795700791) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 0~6 | +10000 | run_wear accept (session 1795700791) | cycle 60000→70000 |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 0~6 | +1 | run_wear checkpoint (session 1795700791) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 0~6 | +10000 | run_wear accept (session 1795700791) | cycle 70000→80000 |
| 2026-11-26 | chip25 | D1666C67A72B2835 | 0~6 | +1 | run_wear checkpoint (session 1795700791) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-27 | chip25 | D1666C67A72B2835 | 0~6 | +10000 | run_wear accept (session 1795700791) | cycle 80000→90000 |
| 2026-11-27 | chip25 | D1666C67A72B2835 | 0~6 | +1 | run_wear checkpoint (session 1795700791) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-27 | chip25 | D1666C67A72B2835 | 0~6 | +10000 | run_wear accept (session 1795700791) | cycle 90000→100000 |
| 2026-11-27 | chip25 | D1666C67A72B2835 | 0~6 | +1 | run_wear checkpoint (session 1795700791) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-11-27 | chip25 | D1666C67A72B2835 | 0~127 | +1 | flash_prep (batch 20261127T114731Z) |  |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~127 | +1 | flash_prep (batch 20261203T120446Z) |  |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +100 | run_wear accept (session 1796300717) | cycle 0→100 |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +1 | run_wear checkpoint (session 1796300717) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +900 | run_wear accept (session 1796300717) | cycle 100→1000 |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +1 | run_wear checkpoint (session 1796300717) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +2000 | run_wear accept (session 1796300717) | cycle 1000→3000 |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +1 | run_wear checkpoint (session 1796300717) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +7000 | run_wear accept (session 1796300717) | cycle 3000→10000 |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +1 | run_wear checkpoint (session 1796300717) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +10000 | run_wear accept (session 1796300717) | cycle 10000→20000 |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +1 | run_wear checkpoint (session 1796300717) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +10000 | run_wear accept (session 1796300717) | cycle 20000→30000 |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +1 | run_wear checkpoint (session 1796300717) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +10000 | run_wear accept (session 1796300717) | cycle 30000→40000 |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +1 | run_wear checkpoint (session 1796300717) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +10000 | run_wear accept (session 1796300717) | cycle 40000→50000 |
| 2026-12-03 | chip30 | D1628C6597471430 | 0~6 | +1 | run_wear checkpoint (session 1796300717) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip30 | D1628C6597471430 | 0~6 | +10000 | run_wear accept (session 1796300717) | cycle 50000→60000 |
| 2026-12-04 | chip30 | D1628C6597471430 | 0~6 | +1 | run_wear checkpoint (session 1796300717) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip30 | D1628C6597471430 | 0~6 | +10000 | run_wear accept (session 1796300717) | cycle 60000→70000 |
| 2026-12-04 | chip30 | D1628C6597471430 | 0~6 | +1 | run_wear checkpoint (session 1796300717) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip30 | D1628C6597471430 | 0~6 | +10000 | run_wear accept (session 1796300717) | cycle 70000→80000 |
| 2026-12-04 | chip30 | D1628C6597471430 | 0~6 | +1 | run_wear checkpoint (session 1796300717) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip30 | D1628C6597471430 | 0~6 | +10000 | run_wear accept (session 1796300717) | cycle 80000→90000 |
| 2026-12-04 | chip30 | D1628C6597471430 | 0~6 | +1 | run_wear checkpoint (session 1796300717) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip30 | D1628C6597471430 | 0~6 | +10000 | run_wear accept (session 1796300717) | cycle 90000→100000 |
| 2026-12-04 | chip30 | D1628C6597471430 | 0~6 | +1 | run_wear checkpoint (session 1796300717) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +100 | run_wear accept (session 1796385775) | cycle 0→100 |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +1 | run_wear checkpoint (session 1796385775) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +900 | run_wear accept (session 1796385775) | cycle 100→1000 |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +1 | run_wear checkpoint (session 1796385775) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +2000 | run_wear accept (session 1796385775) | cycle 1000→3000 |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +1 | run_wear checkpoint (session 1796385775) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +7000 | run_wear accept (session 1796385775) | cycle 3000→10000 |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +1 | run_wear checkpoint (session 1796385775) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +10000 | run_wear accept (session 1796385775) | cycle 10000→20000 |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +1 | run_wear checkpoint (session 1796385775) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +10000 | run_wear accept (session 1796385775) | cycle 20000→30000 |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +1 | run_wear checkpoint (session 1796385775) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +10000 | run_wear accept (session 1796385775) | cycle 30000→40000 |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +1 | run_wear checkpoint (session 1796385775) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +10000 | run_wear accept (session 1796385775) | cycle 40000→50000 |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +1 | run_wear checkpoint (session 1796385775) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +10000 | run_wear accept (session 1796385775) | cycle 50000→60000 |
| 2026-12-04 | chip33 | DF6858705F745F33 | 0~6 | +1 | run_wear checkpoint (session 1796385775) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-05 | chip33 | DF6858705F745F33 | 0~6 | +10000 | run_wear accept (session 1796385775) | cycle 60000→70000 |
| 2026-12-05 | chip33 | DF6858705F745F33 | 0~6 | +1 | run_wear checkpoint (session 1796385775) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-05 | chip33 | DF6858705F745F33 | 0~6 | +10000 | run_wear accept (session 1796385775) | cycle 70000→80000 |
| 2026-12-05 | chip33 | DF6858705F745F33 | 0~6 | +1 | run_wear checkpoint (session 1796385775) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-05 | chip33 | DF6858705F745F33 | 0~6 | +10000 | run_wear accept (session 1796385775) | cycle 80000→90000 |
| 2026-12-05 | chip33 | DF6858705F745F33 | 0~6 | +1 | run_wear checkpoint (session 1796385775) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-05 | chip33 | DF6858705F745F33 | 0~6 | +10000 | run_wear accept (session 1796385775) | cycle 90000→100000 |
| 2026-12-05 | chip33 | DF6858705F745F33 | 0~6 | +1 | run_wear checkpoint (session 1796385775) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~127 | +1 | flash_prep (batch 20261205T085725Z) |  |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +100 | run_wear accept (session 1796461513) | cycle 0→100 |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +1 | run_wear checkpoint (session 1796461513) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +900 | run_wear accept (session 1796461513) | cycle 100→1000 |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +1 | run_wear checkpoint (session 1796461513) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +2000 | run_wear accept (session 1796461513) | cycle 1000→3000 |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +1 | run_wear checkpoint (session 1796461513) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +7000 | run_wear accept (session 1796461513) | cycle 3000→10000 |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +1 | run_wear checkpoint (session 1796461513) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +10000 | run_wear accept (session 1796461513) | cycle 10000→20000 |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +1 | run_wear checkpoint (session 1796461513) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +10000 | run_wear accept (session 1796461513) | cycle 20000→30000 |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +1 | run_wear checkpoint (session 1796461513) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +10000 | run_wear accept (session 1796461513) | cycle 30000→40000 |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +1 | run_wear checkpoint (session 1796461513) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip34 | DF6738825B416137 | 0~6 | +10000 | run_wear accept (session 1796461513) | cycle 40000→50000 · 터미널이 닫혀 호스트가 START 직후 종료(00:51 KST), 엔진이 혼자 구간을 끝냄 — 자동 기록 누락, resume 채택값 50000(tally 2벌 일치 · 잔류 0, session 1796492933)으로 정정. A 행 40001-42953 유실, 42954-50000 은 수동 수신(raw_after_host_exit.txt) |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +1 | run_wear checkpoint (session 1796492953) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +10000 | run_wear accept (session 1796492953) | cycle 50000→60000 |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +1 | run_wear checkpoint (session 1796492953) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +10000 | run_wear accept (session 1796492953) | cycle 60000→70000 |
| 2026-12-05 | chip34 | DF6738825B416137 | 0~6 | +1 | run_wear checkpoint (session 1796492953) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip34 | DF6738825B416137 | 0~6 | +10000 | run_wear accept (session 1796492953) | cycle 70000→80000 |
| 2026-12-06 | chip34 | DF6738825B416137 | 0~6 | +1 | run_wear checkpoint (session 1796492953) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip34 | DF6738825B416137 | 0~6 | +10000 | run_wear accept (session 1796492953) | cycle 80000→90000 |
| 2026-12-06 | chip34 | DF6738825B416137 | 0~6 | +1 | run_wear checkpoint (session 1796492953) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip34 | DF6738825B416137 | 0~6 | +10000 | run_wear accept (session 1796492953) | cycle 90000→100000 |
| 2026-12-06 | chip34 | DF6738825B416137 | 0~6 | +1 | run_wear checkpoint (session 1796492953) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~127 | +1 | flash_prep (batch 20261206T050158Z) |  |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +100 | run_wear accept (session 1796533818) | cycle 0→100 |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +1 | run_wear checkpoint (session 1796533818) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +900 | run_wear accept (session 1796533818) | cycle 100→1000 |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +1 | run_wear checkpoint (session 1796533818) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +2000 | run_wear accept (session 1796533818) | cycle 1000→3000 |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +1 | run_wear checkpoint (session 1796533818) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +7000 | run_wear accept (session 1796533818) | cycle 3000→10000 |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +1 | run_wear checkpoint (session 1796533818) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +10000 | run_wear accept (session 1796533818) | cycle 10000→20000 |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +1 | run_wear checkpoint (session 1796533818) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +10000 | run_wear accept (session 1796533818) | cycle 20000→30000 |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +1 | run_wear checkpoint (session 1796533818) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +10000 | run_wear accept (session 1796533818) | cycle 30000→40000 |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +1 | run_wear checkpoint (session 1796533818) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +10000 | run_wear accept (session 1796533818) | cycle 40000→50000 |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +1 | run_wear checkpoint (session 1796533818) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +10000 | run_wear accept (session 1796533818) | cycle 50000→60000 |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +1 | run_wear checkpoint (session 1796533818) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +10000 | run_wear accept (session 1796533818) | cycle 60000→70000 |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +1 | run_wear checkpoint (session 1796533818) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +10000 | run_wear accept (session 1796533818) | cycle 70000→80000 |
| 2026-12-06 | chip32 | DF603D0357252F26 | 0~6 | +1 | run_wear checkpoint (session 1796533818) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-07 | chip32 | DF603D0357252F26 | 0~6 | +10000 | run_wear accept (session 1796533818) | cycle 80000→90000 |
| 2026-12-07 | chip32 | DF603D0357252F26 | 0~6 | +1 | run_wear checkpoint (session 1796533818) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-07 | chip32 | DF603D0357252F26 | 0~6 | +10000 | run_wear accept (session 1796533818) | cycle 90000→100000 |
| 2026-12-07 | chip32 | DF603D0357252F26 | 0~6 | +1 | run_wear checkpoint (session 1796533818) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +100 | run_wear accept (session 1796615830) | cycle 0→100 |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +1 | run_wear checkpoint (session 1796615830) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +900 | run_wear accept (session 1796616459) | cycle 100→1000 |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +1 | run_wear checkpoint (session 1796616459) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +2000 | run_wear accept (session 1796616459) | cycle 1000→3000 |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +1 | run_wear checkpoint (session 1796616459) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +7000 | run_wear accept (session 1796616459) | cycle 3000→10000 |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +1 | run_wear checkpoint (session 1796616459) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +10000 | run_wear accept (session 1796616459) | cycle 10000→20000 |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +1 | run_wear checkpoint (session 1796616459) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +10000 | run_wear accept (session 1796616459) | cycle 20000→30000 |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +1 | run_wear checkpoint (session 1796616459) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +10000 | run_wear accept (session 1796616459) | cycle 30000→40000 |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +1 | run_wear checkpoint (session 1796616459) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +10000 | run_wear accept (session 1796616459) | cycle 40000→50000 |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +1 | run_wear checkpoint (session 1796616459) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +10000 | run_wear accept (session 1796616459) | cycle 50000→60000 |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +1 | run_wear checkpoint (session 1796616459) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +10000 | run_wear accept (session 1796616459) | cycle 60000→70000 |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +1 | run_wear checkpoint (session 1796616459) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +10000 | run_wear accept (session 1796616459) | cycle 70000→80000 |
| 2026-12-07 | chip39 | DF603D0357693E33 | 0~6 | +1 | run_wear checkpoint (session 1796616459) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-08 | chip39 | DF603D0357693E33 | 0~6 | +10000 | run_wear accept (session 1796616459) | cycle 80000→90000 |
| 2026-12-08 | chip39 | DF603D0357693E33 | 0~6 | +1 | run_wear checkpoint (session 1796616459) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-08 | chip39 | DF603D0357693E33 | 0~6 | +10000 | run_wear accept (session 1796616459) | cycle 90000→100000 |
| 2026-12-08 | chip39 | DF603D0357693E33 | 0~6 | +1 | run_wear checkpoint (session 1796616459) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~127 | +1 | flash_prep (batch 20261208T144442Z) |  |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +100 | run_wear accept (session 1796741237) | cycle 0→100 |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +1 | run_wear checkpoint (session 1796741237) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +900 | run_wear accept (session 1796741757) | cycle 100→1000 |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +1 | run_wear checkpoint (session 1796741757) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +2000 | run_wear accept (session 1796741757) | cycle 1000→3000 |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +1 | run_wear checkpoint (session 1796741757) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +7000 | run_wear accept (session 1796741757) | cycle 3000→10000 |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +1 | run_wear checkpoint (session 1796741757) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +10000 | run_wear accept (session 1796741757) | cycle 10000→20000 |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +1 | run_wear checkpoint (session 1796741757) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +10000 | run_wear accept (session 1796741757) | cycle 20000→30000 |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +1 | run_wear checkpoint (session 1796741757) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +10000 | run_wear accept (session 1796741757) | cycle 30000→40000 |
| 2026-12-08 | chip35 | DF6994870F4F412F | 0~6 | +1 | run_wear checkpoint (session 1796741757) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-09 | chip35 | DF6994870F4F412F | 0~6 | +10000 | run_wear accept (session 1796741757) | cycle 40000→50000 |
| 2026-12-09 | chip35 | DF6994870F4F412F | 0~6 | +1 | run_wear checkpoint (session 1796741757) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-09 | chip35 | DF6994870F4F412F | 0~6 | +10000 | run_wear accept (session 1796741757) | cycle 50000→60000 |
| 2026-12-09 | chip35 | DF6994870F4F412F | 0~6 | +1 | run_wear checkpoint (session 1796741757) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-09 | chip35 | DF6994870F4F412F | 0~6 | +10000 | run_wear accept (session 1796741757) | cycle 60000→70000 |
| 2026-12-09 | chip35 | DF6994870F4F412F | 0~6 | +1 | run_wear checkpoint (session 1796741757) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-09 | chip35 | DF6994870F4F412F | 0~6 | +10000 | run_wear accept (session 1796741757) | cycle 70000→80000 |
| 2026-12-09 | chip35 | DF6994870F4F412F | 0~6 | +1 | run_wear checkpoint (session 1796741757) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-09 | chip35 | DF6994870F4F412F | 0~6 | +10000 | run_wear accept (session 1796741757) | cycle 80000→90000 |
| 2026-12-09 | chip35 | DF6994870F4F412F | 0~6 | +1 | run_wear checkpoint (session 1796741757) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-09 | chip35 | DF6994870F4F412F | 0~6 | +10000 | run_wear accept (session 1796741757) | cycle 90000→100000 |
| 2026-12-09 | chip35 | DF6994870F4F412F | 0~6 | +1 | run_wear checkpoint (session 1796741757) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-09 | chip35 | DF6994870F4F412F | 0~127 | +1 | flash_prep (batch 20261209T132342Z) |  |
| 2026-12-09 | chip35 | DF6994870F4F412F | 700~706 | +1 | flash_prep (batch 20261209T133047Z) | 원격 기준 섹터 소거 시간 측정 — 범위 prep ELF `vitis_prep_700_7` 를 run_prep 으로 직접 호출 (마모 뒤 기준값 확인) |
| 2026-12-09 | chip35 | DF6994870F4F412F | 1200~1206 | +1 | flash_prep (batch 20261209T133057Z) | 원격 기준 섹터 소거 시간 측정 — 범위 prep ELF `vitis_prep_1200_7` 를 run_prep 으로 직접 호출 (마모 뒤 기준값 확인) |
| 2026-12-09 | chip35 | DF6994870F4F412F | 2041~2047 | +1 | flash_prep (batch 20261209T133107Z) | 원격 기준 섹터 소거 시간 측정 — 범위 prep ELF `vitis_prep_2041_7` 를 run_prep 으로 직접 호출 (마모 뒤 기준값 확인) |
| 2026-12-22 | chip40 | D166A421DF3F2D38 | 0~127 | +1 | flash_prep (batch 20261222T152514Z) |  |
| 2026-12-22 | chip41 | DF6014B6CF684222 | 0~127 | +1 | flash_prep (batch 20261222T152818Z) |  |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~127 | +1 | flash_prep (batch 20261222T153200Z) |  |
| 2026-12-22 | chip43 | D164B4B313692B39 | 0~127 | +1 | flash_prep (batch 20261222T153555Z) |  |
| 2026-12-22 | chip44 | D1651498875F262B | 0~127 | +1 | flash_prep (batch 20261222T154124Z) |  |
| 2026-12-22 | chip45 | DF6990F54F2C3722 | 0~127 | +1 | flash_prep (batch 20261222T154616Z) |  |
| 2026-12-22 | chip46 | DF68D084C3565522 | 0~127 | +1 | flash_prep (batch 20261222T155019Z) |  |
| 2026-12-22 | chip45 | DF6990F54F2C3722 | 0~127 | +1 | flash_prep (batch 20261222T155557Z) | newchip 2회째(1회째 스윕 접촉 끊김 무효). 사이의 실패 런 `155257Z`(`busy stuck`, 자동 기록 없음)가 섹터 0 을 일부 소거 — 이 런의 blank_pre 가 17,256비트 적음. 섹터 0 은 불완전 소거 1회 더 |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +100 | run_wear accept (session 1797957572) | cycle 0→100 |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +1 | run_wear checkpoint (session 1797957572) | 체크포인트 100 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +900 | run_wear accept (session 1797957572) | cycle 100→1000 |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +1 | run_wear checkpoint (session 1797957572) | 체크포인트 1000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +2000 | run_wear accept (session 1797957572) | cycle 1000→3000 |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +1 | run_wear checkpoint (session 1797957572) | 체크포인트 3000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +7000 | run_wear accept (session 1797957572) | cycle 3000→10000 |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +1 | run_wear checkpoint (session 1797957572) | 체크포인트 10000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +10000 | run_wear accept (session 1797957572) | cycle 10000→20000 |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +1 | run_wear checkpoint (session 1797957572) | 체크포인트 20000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +10000 | run_wear accept (session 1797957572) | cycle 20000→30000 |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +1 | run_wear checkpoint (session 1797957572) | 체크포인트 30000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +10000 | run_wear accept (session 1797957572) | cycle 30000→40000 |
| 2026-12-22 | chip42 | DF68A487C34A3B23 | 0~6 | +1 | run_wear checkpoint (session 1797957572) | 체크포인트 40000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 0~6 | +10000 | run_wear accept (session 1797957572) | cycle 40000→50000 |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 0~6 | +1 | run_wear checkpoint (session 1797957572) | 체크포인트 50000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 0~6 | +10000 | run_wear accept (session 1798002920) | cycle 50000→60000 |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 0~6 | +1 | run_wear checkpoint (session 1798002920) | 체크포인트 60000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 2 | ±1 | run_wear resume (session 1798048535) | reerase · ±1 |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 3 | ±1 | run_wear resume (session 1798048535) | reerase · ±1 |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 4 | ±1 | run_wear resume (session 1798048535) | reerase · ±1 |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 5 | ±1 | run_wear resume (session 1798048535) | reerase · ±1 |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 6 | ±1 | run_wear resume (session 1798048535) | reerase · ±1 |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 0~6 | +8300 | run_wear accept (session 1798002920) | 정정 행 — 12/23 17:50 KST 무렵 PC 꺼짐(정상 종료 기록 없음)으로 호스트 로그 유실, 칩 tally 68,300 기준(60,000→68,300, 2벌 일치). A 행 없음 |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 0~6 | +1700 | run_wear accept (session 1798048642) | cycle 68300→70000 |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 0~6 | +1 | run_wear checkpoint (session 1798048642) | 체크포인트 70000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 0~6 | +10000 | run_wear accept (session 1798048642) | cycle 70000→80000 |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 0~6 | +1 | run_wear checkpoint (session 1798048642) | 체크포인트 80000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 0~6 | +10000 | run_wear accept (session 1798048642) | cycle 80000→90000 |
| 2026-12-23 | chip42 | DF68A487C34A3B23 | 0~6 | +1 | run_wear checkpoint (session 1798048642) | 체크포인트 90000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-24 | chip42 | DF68A487C34A3B23 | 0~6 | +10000 | run_wear accept (session 1798048642) | cycle 90000→100000 |
| 2026-12-24 | chip42 | DF68A487C34A3B23 | 0~6 | +1 | run_wear checkpoint (session 1798048642) | 체크포인트 100000 — 소거+PRBS (측정용, 마모 카운터에는 안 센다) |
| 2026-12-24 | chip42 | DF68A487C34A3B23 | 0~127 | +1 | flash_prep (batch 20261224T040133Z) |  |
