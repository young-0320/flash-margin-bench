# docs/ref — 외부 레퍼런스 (데이터시트·매뉴얼)

설계·판독의 근거가 된 벤더 문서 보관소. **판번(rev)이 핵심** — 데이터시트는
개정되므로, 파일을 추가할 때 아래 표에 판번·출처·수록일을 반드시 기록한다.

규칙:

- 파일명: `<대상>_<문서종류>_rev<판번>.pdf` (예: `w25q64jv_datasheet_revc.pdf`).
  소문자 + 언더스코어 (`CONTRIBUTING.md` §2)
- 대용량이거나 재배포가 꺼려지는 문서는 파일 대신 링크만 표에 남겨도 된다
- 본문 문서(로그·개념·런북)에서 인용할 때는 판번까지 적을 것

| 파일 | 문서 | 판번 | 출처 | 수록일 | 우리가 쓰는 곳 |
| ---- | ---- | ---- | ---- | ------ | -------------- |
| `w25q64jv_datasheet_revc.pdf` | W25Q64JV Datasheet (3V 64M-bit Serial Flash) | **Revision C** (2016-06-03) | winbond.com | 2026-07-08 | JEDEC ID·명령셋(0x9F/0x03/0x0B/0x4B)·타이밍(tSE·tPP·tCLQV)·내구성 "Min. 100K per sector"·BP 보호비트 |
| `w25q64fv_datasheet_revl.pdf` | W25Q64FV Datasheet (3V 64M-bit Serial Flash) — **우리 칩의 실제 세대** | **Revision L** (2013-10-07) | alldatasheet.com 재배포본 (Winbond 원본이 단종으로 안 보여서) | 2026-10-05 | 4KB 섹터 소거 tSE **typ 60ms(끝자리 IG) · 45ms(IQ · IF)** · max 400ms(76쪽) · 페이지 프로그램 tPP typ 0.7 · max 3ms — 기준선 ① 의 데이터시트 기준. 칩 마킹은 `../chip_registry.md` |
| `sakib2018_recycled_flash_timing_cryptography.pdf` | Sakib 외, *Non-Invasive Detection Method for Recycled Flash Memory Using Timing Characteristics*, Cryptography 2(3):17 (MDPI, doi 10.3390/cryptography2030017) | 게재판 (2018-08-12) | mdpi.com (오픈 액세스) | 2026-10-05 | 가장 가까운 선행 연구 — 기준선 비교 ① 의 판정 식(4절 식 (1)) · 발표 1장 · 7장. 요약은 `선행논문_재활용판별_NOR소거열화.md` §1 |
| `liu2019_nor_erase_time_degradation_juestc.pdf` | LIU Jing(刘璟) 외, *Optimization of Erase Time Degradation in 65nm NOR Flash Memory Chips*, 电子科技大学学报(JUESTC) 48(4) (doi 10.3969/j.issn.1001-0548.2019.04.003) | 게재판 (2019) | juestc.uestc.edu.cn | 2026-10-05 | NOR 섹터 소거의 내부 4단계와 열화 기전 — 계단 · 128KB 교란 · 두 무리의 가설 근거, 발표 예상 질문. 요약은 `선행논문_재활용판별_NOR소거열화.md` §5 |
| `guo2017_ffd_fake_flash_detection_dac.pdf` | Guo · Xu · Tehranipoor · Forte, *FFD: A Framework for Fake Flash Detection*, DAC 2017 (doi 10.1145/3061639.3062249) | 게재판 (2017-06) | dl.acm.org | 2026-10-06 | 사용량 추정의 선례(부분 프로그래밍 · 신품 때 등록 전제 · 점 추정) — 「정량 추정 최초」 를 쓰지 않는 근거, 발표 예상 질문. 요약은 `선행논문_재활용판별_NOR소거열화.md` §3 |
| *(파일 없음 — 링크만)* [원문 PDF (DigiKey 사본)](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/2208/Z200-PCN-DM201612-01-A.pdf) | Winbond PCN **Z200-PCN-DM201612-01-A** — *W25Q64JV "J-Series" (58nm) to replace W25Q64FV "F-Series" (58nm)* + 첨부 단종 통지서 | 2016-12-12 (통지서 2016-12-08) | DigiKey 가 올린 사본 — 문서에 「Winbond 허락 없이 공개 · 배포 · 복제 금지」 문구가 있어 파일은 넣지 않는다 | 2026-12-03 | FV 단종 공식 근거 — **마지막 주문 2017-06-15 · 마지막 출하 2017-12-15** · JV 양산 2016-04-01 · FV · JV 둘 다 58nm(공정이 아니라 설계 변경) · 「function-compatible」 · 명령 호환. 재마킹 판단(아래 메모) |
| `chakraborty2022_nvm_counterfeit_nano.pdf` | Chakraborty · Das · Suri, *Exploiting Nanoelectronic Properties of Memory Chips for Prevention of IC-Counterfeiting*, IEEE NANO 2022 (IIT Delhi, arXiv:2209.09197) | arXiv v1 (2022-09-09, 학회 채택판) | arxiv.org | 2026-12-19 | SPI NOR(Macronix · Micron · Winbond W25Q80DV · Microchip) · CBRAM · RRAM 의 소거 · 쓰기 지연(WIP 폴링)으로 제조사 분류(KNN 95.1%) · 사용 위치 검출(쓴 섹터가 안 쓴 섹터의 약 1.5-2.5배). **사용량(P/E 횟수) 추정은 향후 과제로 명시**(4쪽 「predict the range of usage」) — 결과보고서 1-가의 근거. 요약은 `선행논문_재활용판별_NOR소거열화.md` §9 |
| `zybo_z7_refmanual_rev20180221.pdf` | Zybo Z7 Board Reference Manual (보드 rev.B 대상) | **2018-02-21 개정** | digilent.com | 2026-07-08 | Pmod 종류(JB 고속/JE 200Ω)·핀 배정·JP5 부팅 모드 |

## 선행 연구 조사 문서

| 문서 | 범위 |
| ---- | ---- |
| `선행논문_조사.md` | 국내 — NAND · NOR 신뢰성 일반 |
| `해외논문_조사.md` | 해외 — NAND 문턱전압(Vth) · 내부 접근 계열 |
| `선행논문_재활용판별_NOR소거열화.md` | 같은 신호(소거 시간)의 재활용 플래시 판별(Sakib 2018 등) · 사용량 추정 선례(FFD 2017) · NOR 소거 시간 열화 기전(LIU 2019). 확인 수준(본문 · 초록 · 검색만) 표기 (2026-10-05) |


## 논문 메모 — 도입 · 재마킹 섹션 재료 (2026-12-03, 아직 쓰지 않음)

졸업논문(최종보고서 2026-12-22) 도입부와 「마킹 불일치 검출」 섹션에 쓸 재료. 지금 당장 쓰지 않지만 쓸 것이라 여기 모아 둔다.

- **이 칩이 연구용 장난감이 아니라는 점** — W25Q 계열 SPI NOR 는 임베디드 제품의 펌웨어 · 부트 코드 저장용으로 흔한 범용 양산 부품이다(공유기 · IoT 모듈 ·
  MCU 보드 · 메인보드 BIOS 등). 싸고 흔해서 회수 · 재판매(중고)와 재마킹 위조가 실제로 일어나고, 위 표의 Sakib 2018 · Guo 2017 이 바로 이 계열을 다룬다.
  **논문에 쓸 때는 사용처 · 시장을 Winbond 제품 페이지나 시장 자료로 인용할 것** — 이 줄은 일반 지식이고 아직 출처를 확인하지 않았다
- **FV 단종 일정(위 PCN)** — FV 마지막 출하 2017-12-15. 그 뒤 날짜 코드가 찍힌 FV 는 원래 마킹일 수 없다
- **우리 칩의 마킹 불일치 사례** (근거 `../results/data/newchip_survey_2026-09.md` §1 · 무리 정리 표, 로그 52 §22 추기) — 2026-12-04 학습 · 시험을 마킹 정보만으로 나눈 판정과 명령 집합 확인 계획은 `../log/young/56.remark_suspect_family_check.md` · `../results/data/family_indicators_2026-12.md` — **2026-12-05 판정: chip30 · 31 · 37 · 38 은 명령 집합(SR3 · 블록 잠금 · SFDP)으로도 FV 다이**(`../results/data/family_probe_2026-12.md` · 로그 56 [D56-6])
  - chip26 — 마킹 `25Q64FVSIG 2122`(2021년). FV 출하 종료 뒤 날짜라 날짜만으로 원래 마킹일 수 없다. UID `D16518…` 는 2015년 FV 번호대
  - chip30 · 31 · 37 · 38 — 마킹 `25Q64JVSIQ 2505` 인데 UID(`D1…`, 2013-16 FV 번호대) · 욕조곡선 창 폭(39.6-39.8k ps, UID `DF` JV 띠 38.7-38.9k 밖) ·
    신품 프로그램 시간(6.6-6.8ms, `DF` JV 5.8-6.1ms)이 모두 FV 쪽 — 단종 FV 를 JV 로 다시 찍은 것으로 의심
  - chip36 — UID `CA…` · 프로그램 10.7ms 로 어느 계열과도 맞지 않는다
  - 표현은 「적발」 이 아니라 **「마킹 · 전기 특성 불일치 검출(재마킹 의심)」**, 구매처는 익명(「국내 유통 경로 구매분」). 추가 확인 후보: 마킹 확대 사진 · SFDP 표 · 마모 동작
- **UID 의 공식 설명 범위** — FV · JV 데이터시트 모두 「Read Unique ID Number (4Bh)」 가 「factory-set read-only 64-bit number that is unique to each device」
  라고만 적는다(FV `w25q64fv_datasheet_revl.pdf` §6.2.33 · 60쪽, JV `w25q64jv_datasheet_revc.pdf` 47쪽). 계열(`D1` · `DF`) · 생산 시기 해석은 우리 31칩의 경험 규칙이다
