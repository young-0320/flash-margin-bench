# wear_inverse.py — 수명 역산 1차(현장) 모델: 개봉 prep 의 섹터별 소거 시간 → 마모 섹터 0-6 의 누적 P/E 사이클 x 의 구간
#
# 현재 버전: v4 · 최종 수정 2026-10-08 (버전을 올리면 아래 MODEL_VERSION 도 같이 — 기록 파일 머리말에 찍힌다)
#   v1 09-30 (4칩 · R 2.0 · MAP) → v2 10-01 (+chip09) → v3 10-05 (7칩 · R 1.6 · 사후 중앙값 · 입력 C 삭제)
#   → v3.1 10-05 (R 무리별: 빠른 1.6 · 느린 1.3) → v3.2 10-05 (r 적분을 격자 없이)
#   → v4 10-08 (고른 값을 잰 값으로 — ① 셀 분포를 분위수 21개로 ② 증거량을 상관 ρ 로 ③ 교정 곡선을 칩 속도로 정렬
#               ④ R 을 속도 흩어짐에서 유도 ⑤ LOCO 관측을 A 행 그대로 · 합격 띠를 미리). 버전별 사양: docs/spec/s5.lifetime_inverse_model.md
#   --model v3.2 로 이전 모델을 그대로 돌린다 (교정 표는 --curves 로 그 버전의 칩만)
#
# 사용:
#   uv run python host/analysis/wear_inverse.py data/session_chipNN_<uid>_<stamp>.log [prep 로그 더]   # 블라인드 개봉
#   uv run python host/analysis/wear_inverse.py --loco                                                   # 모의 블라인드
#   옵션: --scale ms|ratio (기본 ratio — 규칙은 S-1 §15 2026-09-30 추기, 4칩 LOCO 로 확정) · --rate-range R (기본은 무리별 — 빠른 1.6 · 느린 1.3) · --split-ms 40 · --curves <glob>
#         --synthetic N [--plot <png>]  합성 복원 (가정대로 만든 가짜 칩으로 포함률) · --prep-indep  시험용 우도 (기본 꺼짐)
#         --out <경로>  추정 결과를 파일로도 — 머리말에 모델 버전 · git_rev · 인자 · 입력 로그 sha256 · 교정 표 (블라인드 기록용)
#   화면은 시연용(계획 화면 꼴 — 칩 · 측정 · 무리 · 교정 곡선 · 사후 분포 한 줄 · 판정 신품/저마모/중마모/고마모), --out 기록은
#   입력 A·B · 답 줄 그대로다 (블라인드 기록 형식을 바꾸지 않는다 — 로그 48 [D48-69]. v3 에서 입력 C 줄을 빼고 답 줄 앞에 중앙값을 더했다 [D48-94])
#
# 모델 (버전별 사양의 정본은 docs/spec/s5.lifetime_inverse_model.md · 등록 원문은 S-1 §15 추기):
#   입력 A  섹터 32-127 소거 시간의 중앙값  = 이 칩의 신품값. 40ms 아래면 빠른 무리, 위면 느린 무리 — 교정 곡선은 같은 무리 칩만 쓴다
#   입력 B  섹터 0-6 의 소거 시간 (prep 을 k 번 돌렸으면 7k 개)
#   (입력 C — prep 프로그램 시간으로 무리를 교차 확인하던 줄은 v3 에서 뺐다. 다 쓴 느린 칩에서 헛울렸다 — 로그 48 [U48-16])
#   교정    wear_curves CSV(1k 구간 × 섹터 × p10/p50/p90 · v4 는 5% 분위수 21개). 무리 안 칩 × 섹터 하나하나를 그 구간의 "구성원"으로 두고,
#           v3: 구성원마다 p50 을 중심, (p90-p10)/2.56 을 폭으로 하는 정규분포 · v4: 분위수 사이 5% 씩의 조각별 균일 밀도(모양을 가정하지 않는다 —
#           계단 셀의 빈 구간이 그대로 낮은 밀도가 된다). 분위수 밖은 1/(n+1)÷범위 (1,001번째 표본의 몫), 조각 폭 하한은 1µs (측정 해상도)
#   정렬    v4: 교정 칩마다 속도 r̂_j(쌍별 pair_speed 를 최소제곱으로 칩당 하나, 무리 안 로그 합 0)를 두고, 공통 시계 c 에 칩 j 의 c/r̂_j 셀을
#           구성원으로 넣는다 — 칩 속도 차가 혼합 폭과 r 적분에 두 번 들어가던 것을 r 한 곳으로 (보간 없이 가장 가까운 셀)
#   계산    곡선 지점 M 마다 관측 B 가 나올 우도 = 관측별 (구성원 평균 밀도) 의 기하 평균 × 유효 관측 수 — 7개 관측은 같은 칩이라 독립으로 곱하지 않는다.
#           v3: 유효 관측 수 1 (prep 전부를 관측 하나로) · v4: 섹터 간 상관 ρ_s · prep 간 상관 ρ_p 에서 n_eff = 1/(ρ_s/P + ρ_p/k + (1−ρ_s−ρ_p)/kP)
#           (k 섹터 · P prep) 에 칩 효과 ρ_chip(7섹터·모든 prep 에 공통이라 안 주는 몫)을 더한 것 — n_eff 함수. ρ_s · ρ_p 는 --rho 로 A 행
#           (P 연속 사이클 × 7섹터 표의 이원 분산 성분)과 prep 로그에서, ρ_chip 은 칩을 하나씩 빼고 나머지 정렬 혼합과 비교한 잔차에서 재서 RHO 에 등록한다
#   속도 r  같은 무리 안에서도 사이클당 손상량이 칩마다 다르다 — 곡선 모양은 같고 가로축만 r 배 늘어난다(chip01 대 chip04 약 1.4,
#           chip03 대 chip07 약 1.25). 누적 사이클 x 인 칩은 교정 곡선의 M = x·r 지점처럼 보인다. r 은 [1/R, R] 에서 로그 균등으로
#           적분한다(v3.2 부터 격자 없이 — 걸치는 곡선 구간을 전부 더한다, 로그 48 [D48-98]). R 의 규칙: 두 쌍의 로그 차이 평균 ÷ 1.13 = 개체 표준편차(약 0.25), 새 칩 하나 대 교정 칩 하나의 95% 범위
#           = √2 × 1.96 × 표준편차 → R ≈ 2.0 (v1 · v2). v3 는 교정 7칩 LOCO 로 1.6 (로그 48 [D48-94]),
#           v3.1 은 무리별 — 빠른 1.6 · 느린 1.3 (로그 48 [D48-95]) · 1 이면 끔
#           v4: 정렬에 쓴 r̂_j 의 로그 표준편차 σ_r 에서 R = exp(1.96·σ_r·√(1+1/M)) — 새 칩 하나 대 교정 M개 평균. 고르는 값이 아니라
#           유도되는 값이고, 무리에 칩이 하나면 두 무리를 합친 σ_r 을 쓴다(가정). --rate-range 를 주면 그 값이 이긴다
#           x 의 사전은 1-100k 에 평평. → x 구간별 확률. 기호: 누적 P/E 사이클 = x (N 은 위상당 읽기 112 에만 쓴다, 로그 51 [D51-1])
#   출력    사후 중앙값 구간(대표값, v3 — MAP 은 오른쪽 꼬리가 긴 사후에서 낮게 치우쳤다, 로그 48 [D48-94]) · 68% · 95% 최고밀도 집합
#           (사이클 범위로 합쳐서). 100k 너머는 교정이 없어 답하지 않는다
#           r 을 뺀 곡선 최우 지점의 밴드(구성원 p10 최소 ~ p90 최대) 밖에 있는 관측 수를 같이 찍는다 — 전부 밖이면 교정 범위 밖이다
#
# --loco: 교정 칩 하나를 빼고 그 칩의 구간별 p50(섹터 7개)을 관측으로 넣어, 나머지 칩만으로 맞힌다. 블라인드 전에 기대 오차를 얻는
#         유일한 방법이다. 눈금(ms/ratio)은 이 결과가 더 좁고 정답을 더 자주 품는 쪽으로 고른다 — 규칙은 S-1 에 먼저 적었다

import argparse
import bisect
import csv
import glob
import math
import re
import statistics
from collections import defaultdict, namedtuple
from pathlib import Path

MODEL_VERSION = "v5"                       # 기록 파일(--out) 머리말에 찍는 버전 — docs/spec/s5.lifetime_inverse_model.md §2
MODELS = {                                 # 버전별로 달라지는 네 자리 (나머지는 공통). --model 로 고른다
    "v3.2": {"cell": "gauss", "evidence": "one", "align": False, "rate": "fixed"},
    "v4": {"cell": "quantile", "evidence": "neff", "align": True, "rate": "speeds"},
    "v4.3": {"cell": "quantile", "evidence": "neff", "align": True, "rate": "speeds", "point": "mean"},   # 브랜치 inverse-v4.3-ceiling: 대표값 = 사후 평균
    # v4.4 — 느린 무리를 UID 세대로 두 띠(gen_split), FV 가 아닌 칩은 거절(fv_only). 나머지는 v4.3 그대로 (로그 52 §22 [D52-21] · [D52-23])
    "v4.4": {"cell": "quantile", "evidence": "neff", "align": True, "rate": "speeds", "point": "mean", "gen_split": True, "fv_only": True},
    # v5 — 역산 앞단에서 욕조곡선 폭으로 계열(FV · JV)을 가르고 계열별 띠로 보낸다(family). FV 는 v4.4 그대로, JV 는 빠른 무리만 (로그 52 §24 [D52-26] - [D52-28])
    "v5": {"cell": "quantile", "evidence": "neff", "align": True, "rate": "speeds", "point": "mean", "gen_split": True, "family": True},
}                                          # (v4.3.2 — 로그 52 §15, docs/results/data/inverse_v4_3_ceiling_2026-10.md). 교정 칩은 CALIB, LOCO 의 A 행은 A_SESSIONS
GEN_OLD_MAX = 0x642C                       # v4.4 노화형 경계 — UID[2:6] 이 이 값 이하면 완만 노화형(생산 2013-14), GEN_NEW_MIN 이상이면 가파른 노화형(2014 말-2016).
                                           # 이름은 2026-12-05 「구세대 · 신세대」 에서 바꿨다 — 제품 세대(FV → JV)로 읽히지 않게 (로그 52 [D52-29]). 키 slow_old · slow_new 는 그대로
GEN_NEW_MIN = 0x6484                       # 사이는 느린 칩을 본 적이 없어 두 띠를 반반 섞는다. 근거: 로그 52 §21 · docs/results/data/inverse_v4_4_probe_2026-11.md
FV_UID_PREFIX = "D1"                       # FV 의 UID 앞바이트 (JV 는 DF). v4.x 는 FV 전용 — [D52-23]
JV_UID_PREFIX = "DF"
FAMILY_WIDTH_PS = 39_112                   # v5 계열 문턱 — 25MHz 폭(BER 1e-2)이 이보다 넓으면 FV, 아니면 JV. 마킹을 믿을 수 있는 학습 23칩 FV 39,327-39,802 ·
                                           # JV 38,704-38,897 의 가운데 (로그 52 [D52-26] · docs/results/data/family_indicators_2026-12.md §1)
FAMILY_PROGRAM_MS = 6.262                  # 교차 확인만 — 프로그램(섹터 32-127 중앙값)이 이보다 길면 FV, 아니면 JV (같은 문서, 문턱 6.26225). 어긋나면 폭을 따르고 경고 [D52-27]
GROUP_NAMES = {"fast": "빠른 무리", "slow": "느린 무리", "slow_old": "느린 · 완만 노화형", "slow_new": "느린 · 가파른 노화형", "slow_gap": "느린 (노화형 경계 사이)",
               "jv_fast": "JV 빠른 무리", "jv_slow": "JV 느린 무리"}
FAMILY_NAMES = {"fv": "W25Q64FV", "jv": "W25Q64JV"}
# 버전별 교정 칩 — 재현 가능한 판만 (옛 판까지의 표는 docs/spec/s5.lifetime_inverse_model.md). 개수는 목록에서 센다 [D52-22]
CALIB = {
    "v4.3": ("wear_curves_chip01_2026-09.csv", "wear_curves_chip02_2026-10.csv", "wear_curves_chip03_2026-10.csv",
             "wear_curves_chip04_2026-09.csv", "wear_curves_chip06_2026-10.csv", "wear_curves_chip07_2026-10.csv",
             "wear_curves_chip09_2026-10.csv", "wear_curves_chip15_2026-10.csv", "wear_curves_chip18_2026-10.csv"),
    "v4.4": ("wear_curves_chip01_2026-09.csv", "wear_curves_chip02_2026-10.csv", "wear_curves_chip04_2026-09.csv",
             "wear_curves_chip06_2026-10.csv", "wear_curves_chip09_2026-10.csv", "wear_curves_chip18_2026-10.csv",    # 빠른
             "wear_curves_chip03_2026-10.csv", "wear_curves_chip07_2026-10.csv", "wear_curves_chip15_2026-10.csv",
             "wear_curves_chip08_nocal_2026-11.csv",                                                                   # 느린 · 완만 노화형
             "wear_curves_chip12_ali_2026-10.csv", "wear_curves_chip21_nocal_2026-10.csv",
             "wear_curves_chip25_nocal_2026-11.csv"),                                                                  # 느린 · 가파른 노화형
}
CALIB["v5"] = CALIB["v4.4"] + ("wear_curves_chip10_nocal_2026-10.csv", "wear_curves_chip14_nocal_2026-10.csv",
                               "wear_curves_chip33_nocal_2026-12.csv",                                       # + JV 빠른 (chip33 12/3 - 12/5 마모)
                               "wear_curves_chip34_nocal_2026-12.csv")                                       # + JV 빠른 (chip34 12/5 - 12/6 마모)
RHO = {"sector": 0.00, "prep": 0.78, "chip": 0.21}   # v4.3 재측정 (2026-10-21 6장 판 `--rho --prep-k 5`, 4,450표 — 빠른 0.24 · 느린 0.01). v4 등록값은 0.29 · v4 상관 — 같은 prep 안 섹터 간(ρ_s) · 같은 섹터 prep 간(ρ_p) · 칩 효과(ρ_chip — 이 칩이
                                           # 교정 혼합에서 7섹터 공통으로 벗어나는 몫, 섹터·prep 을 늘려도 안 준다). `--rho` 로 잰 값을 여기 등록한다.
                                           # 등록 2026-10-09 (한영웅): `--rho --prep-k 5` · 교정 8칩 A 행 · seed 0 — ρ_s 0.00 (전체 중앙값) · ρ_p 0.78 (전체 중앙값) ·
                                           # ρ_chip 0.29 (전체 3,890표; 빠른 0.33 · 느린 0.03 은 발견으로만 — 무리별 등록은 하지 않는다). chip06 개봉 prep 5회는
                                           # ρ_s 0.00 · ρ_p 0.72 로 마모 루프와 같다. 수치: docs/results/data/inverse_v4_eval_2026-10.md
                                           # None 이면 v4 는 --rho-sector/--rho-prep/--rho-chip 없이 돌지 않는다 (고른 값을 두지 않는다)
Q_LEVELS = tuple(range(0, 101, 5))         # 교정 표의 분위수 열 (wear_curves.Q_LEVELS 와 같다)
Q_FIELDS = tuple(f"erase_us_q{q:02d}" for q in Q_LEVELS)
Q_N = 1000                                 # 셀의 표본 수 — 분위수 밖 바닥 밀도 1/(Q_N+1)÷범위 의 n
Q_MIN_WIDTH_US = 1                         # 분위수 조각 폭의 하한 — A 행 소거 시간의 해상도 1µs
REPO = Path(__file__).resolve().parents[2]
CURVES_GLOB = str(REPO / "docs" / "results" / "data" / "wear_curves" / "wear_curves_chip[0-9][0-9]_20[0-9][0-9]-[0-9][0-9].csv")   # 교정 = 접미사 없는 이름 (_65C · _ali · _nocal 은 밖)
CURVES_DIR = REPO / "docs" / "results" / "data" / "wear_curves"
SURVEY_CSV = REPO / "docs" / "results" / "data" / "newchip_survey_2026-09.csv"
WORN = range(0, 7)
REFERENCE = range(32, 128)                 # 마모 영역에서 128KB 넘게 떨어진 섹터 — 세 칩에서 신품 대비 1.00
SIGMA_FLOOR = 0.02                         # 구간이 판판해도 폭을 p50 의 2% 아래로 두지 않는다 (한 표본의 자릿수 흔들림)
RATE_RANGE = {"fast": 1.6, "slow": 1.3}    # 속도 배율 r 의 범위 [1/R, R], 무리별 (v3.1 — 로그 48 [D48-95]). 느린 1.3 은 느린 3칩 LOCO 가 95% 를 다 품는
                                           # 가장 작은 값(1.2)의 한 칸 위. v3 는 두 무리 1.6 ([D48-94]) · v2 는 2.0 ([D48-60])
N_RATE = 41                                # 부속 연구 --dx 의 r 격자 전용 (로그 등간격). 등록 모델은 v3.2 부터 격자 없이 적분한다
MAX_CYCLE = 100_000                        # 답하는 범위(x)의 끝 — 교정 칩이 모두 닿는 곳. 곡선 지점 M = x·r 은 그 너머(chip01 의
                                           # 100k-300k)도 쓴다 — r > 1 인(교정 칩보다 빨리 늙는) 칩의 x ≤ 100k 를 설명하려면 필요하다
LOCO_CYCLES = (1_000, 3_000, 10_000, 20_000, 30_000, 40_000, 50_000, 60_000, 70_000, 80_000, 90_000, 100_000)

PREP_ERASE = re.compile(r"#PREP ERASE (\d+) (\d+)\s*$", re.M)
PREP_PROGRAM = re.compile(r"#PREP PROGRAM (\d+) (\d+)\s*$", re.M)
PREP_UID = re.compile(r"#PREP UID ([0-9A-F]{16})")
SWEEP_WIDTH = re.compile(r"width@1e-2=([0-9.]+) ps[ \t]*$", re.M)   # newchip 세션 로그의 스윕 분석 줄 — v5 의 계열 판별 입력. 「— 체크 FAIL N건」 이 붙은 줄은 안 맞는다
SWEEP_MHZ = re.compile(r"\bmhz=(\d+)")                       # 세션 로그의 batch 줄 — 문턱은 25MHz 폭이라 다른 클럭의 폭은 쓰지 않는다
FAMILY_MHZ = 25
RATED = 100_000                            # 정격 내구 — W25Q64JV 데이터시트 "Min. 100K per sector" (docs/ref)
GRADES = ((0.01, "신품"), (0.20, "저마모"), (0.60, "중마모"), (1.00, "고마모"))   # 정격 대비 상한 — 20-60% 는 빠른 무리의 계단 구간


# ---------- 입력 ----------

Cell = namedtuple("Cell", "p10 p50 p90 q")   # 교정 표의 한 칸 (µs). q 는 5% 분위수 21개, 표에 열이 없으면 None


def calib_label(curves):
    """「N칩: chip01 · chip02 …」 — 개수와 목록을 함께 (개수를 따로 적지 않는다, [D52-22])."""
    return f"교정 {len(curves)}칩: " + " · ".join(sorted(curves))


def calib_paths(model=MODEL_VERSION):
    """모델 버전의 교정 표 경로 목록. CALIB 에 없는 옛 판은 glob(접미사 없는 이름)."""
    if model in CALIB:
        return [str(CURVES_DIR / f) for f in CALIB[model]]
    return sorted(glob.glob(CURVES_GLOB))


def curve_paths(pattern):
    """glob 문자열이나 경로 목록 → 정렬된 경로 목록."""
    return sorted(pattern) if isinstance(pattern, (list, tuple)) else sorted(glob.glob(pattern))


def load_curves(pattern=CURVES_GLOB):
    """wear_curves CSV 들(glob 문자열 또는 경로 목록) → {chip: {bin_start: {sector: Cell}}} (µs)."""
    curves = defaultdict(lambda: defaultdict(dict))
    for path in curve_paths(pattern):
        with open(path, newline="", encoding="utf-8") as f:
            rd = csv.DictReader(f)
            has_q = all(k in rd.fieldnames for k in Q_FIELDS)
            for r in rd:
                curves[r["chip"]][int(r["bin_start"])][int(r["sector"])] = Cell(
                    int(r["erase_us_p10"]), int(r["erase_us_p50"]), int(r["erase_us_p90"]),
                    tuple(int(r[k]) for k in Q_FIELDS) if has_q else None)
    if not curves:
        raise SystemExit(f"교정 표가 없다: {pattern} — docs/results/data/wear_curves/wear_curves_2026-09.md 의 재현 명령으로 만든다")
    return curves


def load_fresh(path=SURVEY_CSV):
    """신품 집계표 → {chip: 신품 소거 중앙값 µs}. 교정 칩의 무리 판정과 ratio 눈금의 분모."""
    with open(path, newline="", encoding="utf-8") as f:
        return {r["label"]: int(r["erase_us_median"]) for r in csv.DictReader(f) if r["erase_us_median"]}


def parse_prep_logs(paths):
    """prep 세션 로그들 → (섹터→소거 µs 목록, 섹터→프로그램 µs 목록). 로그 여러 개면 같은 섹터에 값이 쌓인다."""
    erase, program = defaultdict(list), defaultdict(list)
    for p in paths:
        txt = Path(p).read_text(encoding="utf-8", errors="replace")
        for m in PREP_ERASE.finditer(txt):
            erase[int(m.group(1))].append(int(m.group(2)))
        for m in PREP_PROGRAM.finditer(txt):
            program[int(m.group(1))].append(int(m.group(2)))
    if not erase:
        raise SystemExit("#PREP ERASE 행이 없다 — newchip prep 의 세션 로그인가")
    return erase, program


def log_width(paths):
    """세션 로그들의 25MHz 폭(BER 1e-2) — 여럿이면 중앙값, 없으면 None. 체크 FAIL 난 스윕 · 25MHz 가 아닌 로그의 폭은 뺀다."""
    vals = []
    for p in paths:
        txt = Path(p).read_text(encoding="utf-8", errors="replace")
        mhz = SWEEP_MHZ.search(txt)
        if mhz and int(mhz.group(1)) != FAMILY_MHZ:           # 문턱은 25MHz 폭 — 다른 클럭의 폭은 단위 구간부터 다르다
            continue
        vals += [float(v) for v in SWEEP_WIDTH.findall(txt)]
    return statistics.median(vals) if vals else None


def program_ms(program):
    """prep 의 섹터 32-127 프로그램 시간 중앙값 (ms) — v5 계열 교차 확인용. 없으면 None."""
    vals = [v for s in REFERENCE for v in program.get(s, [])]
    return statistics.median(vals) / 1000 if vals else None


def refusal_reason(paths, model=MODEL_VERSION, width_ps=None, split_us=40_000):
    """이 로그들에 모델이 답하지 않으면 그 사유 한 줄, 답하면 None. main 과 pe_end 가 같이 쓴다 (사유를 한 곳에서 정한다).
    v4.x(fv_only): UID 가 FV 가 아니면 [D52-23]. v5(family): 폭이 없으면 · JV 느린 무리면 [D52-28]."""
    m = MODELS[model]
    texts = [Path(p).read_text(encoding="utf-8", errors="replace") for p in paths]
    uids = {u for t in texts for u in PREP_UID.findall(t)}
    if m.get("fv_only") and any(not u.startswith(FV_UID_PREFIX) for u in uids):
        return (f"{model} 은 W25Q64FV 전용이다 — UID {' · '.join(sorted(uids))} 는 FV(앞바이트 {FV_UID_PREFIX})가 아니라 답하지 않는다. "
                "JV 등은 v5 에서 (로그 52 [D52-23])")
    if m.get("family"):
        if len(uids) > 1:
            return f"{model} 은 한 칩의 로그만 받는다 — 로그의 UID 가 {len(uids)}개다 ({' · '.join(sorted(uids))})"
        w = width_ps if width_ps is not None else log_width(paths)
        if w is None:
            return (f"{model} 은 욕조곡선 폭으로 계열을 가른다 — 로그에 쓸 수 있는 25MHz 스윕 폭(width@1e-2, 체크 FAIL 없음)이 없다. "
                    "newchip 세션 로그(스윕 포함)를 주거나 --width-ps 로 준다 (로그 52 [D52-26])")
        if family_of_width(w) == "jv":
            erase, _ = parse_prep_logs(paths)
            ref, _ = observation(erase)
            if ref >= split_us:
                return JV_SLOW_REFUSAL.format(model=model)
    return None


def observation(erase):
    """입력 A(신품값)와 B(마모 섹터 소거 시간 목록)."""
    ref = [v for s in REFERENCE for v in erase.get(s, [])]
    worn = [v for s in WORN for v in erase.get(s, [])]
    if not ref or not worn:
        raise SystemExit("섹터 32-127 또는 0-6 의 소거 시간이 없다 — 전 범위 prep(0-127) 이어야 한다")
    return statistics.median(ref), worn


# ---------- 모델 ----------

def load_uids(path=SURVEY_CSV):
    """신품 집계표 → {chip: UID}. v4.4 교정 칩의 세대 판정용."""
    with open(path, newline="", encoding="utf-8") as f:
        return {r["label"]: r["uid"] for r in csv.DictReader(f) if r["uid"]}


_UIDS = None


def uid_of(chip):
    global _UIDS
    if _UIDS is None:
        _UIDS = load_uids()
    return _UIDS.get(chip)


def load_widths(path=SURVEY_CSV):
    """신품 집계표 → {chip: 25MHz 폭 ps}. v5 교정 칩의 계열 판정용."""
    with open(path, newline="", encoding="utf-8") as f:
        return {r["label"]: float(r["width_1e2_ps"]) for r in csv.DictReader(f) if r["width_1e2_ps"]}


_WIDTHS = None


def width_of(chip):
    global _WIDTHS
    if _WIDTHS is None:
        _WIDTHS = load_widths()
    return _WIDTHS.get(chip)


def family_of_width(width_ps):
    """v5 의 계열 — 욕조곡선 폭 하나로 ([D52-26])."""
    return "fv" if width_ps > FAMILY_WIDTH_PS else "jv"


def chip_family(chip):
    """교정 · 채점 칩의 계열 — 신품 집계표의 폭에서."""
    w = width_of(chip)
    if w is None:
        raise SystemExit(f"{chip} 의 신품 폭이 집계표에 없다 — v5 는 폭으로 계열을 가른다")
    return family_of_width(w)


def classify_family(width_ps, uid=None, program_ms=None):
    """v5 계열 판별 — 폭으로 정하고([D52-26]) UID 앞바이트 · 프로그램 시간은 교차 확인만. 어긋나면 폭을 따르고 mismatch 에 적는다([D52-27])."""
    fam = family_of_width(width_ps)
    by_uid = None if not uid else "fv" if uid.startswith(FV_UID_PREFIX) else "jv" if uid.startswith(JV_UID_PREFIX) else "?"
    by_prog = None if program_ms is None else "fv" if program_ms > FAMILY_PROGRAM_MS else "jv"
    off = [name for name, v in (("UID", by_uid), ("프로그램", by_prog)) if v is not None and v != fam]
    return {"family": fam, "width_ps": width_ps, "uid": by_uid, "program": by_prog, "program_ms": program_ms, "mismatch": off}


def group_of(fresh_us, split_us, uid=None, gen_split=False, family=None):
    """무리 — 신품 소거로 빠름/느림. gen_split(v4.4)이고 UID 가 있으면 느린 무리를 UID[2:6] 세대로 한 번 더 가른다
    (구 · 신 · 경계 사이). UID 가 없으면 「slow」 그대로 — 현장 입력은 main 이 UID 를 요구한다.
    family="jv"(v5)면 JV 띠 — 빠름/느림만, 세대 가르기 없음."""
    if family == "jv":
        return "jv_fast" if fresh_us < split_us else "jv_slow"
    if fresh_us < split_us:
        return "fast"
    if family == "fv" and gen_split and uid and not uid.startswith(FV_UID_PREFIX):
        return "slow_gap"                                 # v5 — 폭은 FV 인데 UID 가 D1 이 아니면 세대를 못 읽는다 → 두 띠 반반
    if not (gen_split and uid):
        return "slow"
    g = int(uid[2:6], 16)
    return "slow_old" if g <= GEN_OLD_MAX else "slow_new" if g >= GEN_NEW_MIN else "slow_gap"


def chip_group(chip, fresh, split_us, model=MODEL_VERSION):
    """교정 칩의 무리 — 신품값은 fresh, UID · 폭(v5 계열)은 신품 집계표에서."""
    return group_of(fresh[chip], split_us, uid_of(chip), MODELS[model].get("gen_split", False), model_family(chip, model))


def model_family(chip, model):
    """계열을 가르는 모델(v5)이면 그 칩의 계열, 아니면 None (v4.x 이하는 계열 없이 무리만)."""
    return chip_family(chip) if MODELS[model].get("family") else None


def base_group(grp):
    """띠 이름 → 빠름/느림 (RATE_RANGE 같은 무리별 상수용)."""
    return grp.split("_")[0]


class Gauss:
    """v3 구성원 — 셀 하나를 정규분포로. mu = p50, sigma = (p90−p10)/2.5631 (하한 2%·mu). lo/hi 는 밴드 검사의 p10/p90."""
    __slots__ = ("mu", "sigma", "lo", "hi")

    def __init__(self, cell, div):
        self.mu = cell.p50 / div
        self.sigma = max((cell.p90 - cell.p10) / 2.5631 / div, SIGMA_FLOOR * self.mu)
        self.lo, self.hi = self.mu - 1.2816 * self.sigma, self.mu + 1.2816 * self.sigma

    def logpdf(self, x):
        return _logpdf(x, self.mu, self.sigma)


def _logpdf(x, mu, sigma):
    z = (x - mu) / sigma
    return -0.5 * z * z - math.log(sigma) - 0.9189385332046727


class Quant:
    """v4 구성원 — 셀 하나를 분위수 21개 그대로. 이웃 분위수 사이 조각마다 5% 가 들어 있으니 밀도 = 0.05 ÷ 조각 폭.
    조각 폭은 1µs 아래로 두지 않는다 (A 행 해상도). 분위수 밖은 1/(n+1) ÷ (q100−q00) — 1,001번째 표본이 거기 있을 몫."""
    __slots__ = ("q", "logd", "logeps", "mu", "lo", "hi")

    def __init__(self, cell, div):
        if cell.q is None:
            raise SystemExit("교정 표에 분위수 열(erase_us_q00…q100)이 없다 — wear_curves.py 로 표를 다시 만든다 (v4). 이전 표는 --model v3.2")
        self.q = [v / div for v in cell.q]
        step = 1.0 / (len(self.q) - 1)
        self.logd = [math.log(step / max(b - a, Q_MIN_WIDTH_US / div)) for a, b in zip(self.q, self.q[1:])]
        self.logeps = math.log(1.0 / (Q_N + 1) / max(self.q[-1] - self.q[0], Q_MIN_WIDTH_US / div))
        self.mu, self.lo, self.hi = self.q[10], self.q[2], self.q[18]          # p50 · p10 · p90

    def logpdf(self, x):
        if x < self.q[0] or x > self.q[-1]:
            return self.logeps
        return self.logd[min(bisect.bisect_right(self.q, x) - 1, len(self.logd) - 1)]


def source_bin(c, r):
    """공통 시계의 사이클 c 에 해당하는, 속도 r 인 칩의 자기 1k 구간 시작 — r 배 빨리 늙는 칩은 c/r 번째에 그 상태다."""
    return int((c / r - 1) // 1000) * 1000 + 1


def members(curves, fresh, chips, scale, cell="gauss", speeds=None):
    """무리 안 칩들의 구간별 구성원 목록 → {bin_start: [구성원, ...]} (선택한 눈금).

    speeds({chip: ln r̂}) 를 주면 공통 시계로 정렬한다 — 공통 구간 B 마다 칩 j 의 (B 가운데)/r̂_j 셀을 넣는다. 보간하지 않는다:
    이웃 셀의 분위수를 섞으면 계단 앞뒤 사이에 한 번도 안 나온 중간값이 생긴다."""
    make = Quant if cell == "quantile" else Gauss
    out = defaultdict(list)
    for chip in chips:
        div = fresh[chip] if scale == "ratio" else 1.0
        if speeds is None:
            for b, sectors in curves[chip].items():
                out[b].extend(make(c, div) for c in sectors.values())
        else:
            r = math.exp(speeds[chip])
            top = max(curves[chip]) + 999
            for b in range(1, int(top * r) + 1, 1000):
                src = source_bin(b + 499, r)
                if src in curves[chip]:
                    out[b].extend(make(c, div) for c in curves[chip][src].values())
    return out


def chip_speeds(curves, fresh, chips):
    """무리 안 칩마다 로그 속도 ŝ_j — 쌍별 pair_speed(양방향 로그 평균)를 ŝ_a − ŝ_b = ln r_ab 로 두고 최소제곱, 합 0. 칩이 하나면 0."""
    chips = sorted(chips)
    if len(chips) < 2:
        return {c: 0.0 for c in chips}
    import numpy as np
    idx = {c: i for i, c in enumerate(chips)}
    rows, rhs = [[1.0] * len(chips)], [0.0]                   # 합 0
    for i, a in enumerate(chips):
        for b in chips[i + 1:]:
            ab, ba = pair_speed(curves, fresh, a, b), pair_speed(curves, fresh, b, a)
            if ab and ba:
                row = [0.0] * len(chips)
                row[idx[a]], row[idx[b]] = 1.0, -1.0
                rows.append(row)
                rhs.append((math.log(ab[0]) - math.log(ba[0])) / 2)
    s = np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=None)[0]
    return {c: float(s[idx[c]]) for c in chips}


_SPEED_CACHE = {}


def _speeds_cached(curves, fresh, chips):
    """chip_speeds 를 같은 교정 집합에 한 번만 — LOCO 가 빠진 칩마다 12점을 돌릴 때 쌍 맞춤을 되풀이하지 않는다.
    키는 칩 이름 · 신품값 · 곡선 dict 의 id 이고, 값에 그 dict 들의 참조를 함께 잡아 id 재사용을 막는다."""
    chips = sorted(chips)
    key = (tuple(chips), tuple(fresh[c] for c in chips), tuple(id(curves[c]) for c in chips))
    hit = _SPEED_CACHE.get(key)
    if hit is None:
        hit = _SPEED_CACHE[key] = (chip_speeds(curves, fresh, chips), [curves[c] for c in chips])
    return hit[0]


def rate_from_speeds(speeds_by_group, grp):
    """v4 의 R — 무리 grp 의 ŝ_j 표준편차 σ_r 에서 exp(1.96·σ_r·√(1+1/M)). 무리에 칩이 하나면 두 무리를 합친 σ_r (가정).
    합친 뒤에도 자유도가 없으면 1 (r 적분 끔). → (R, σ_r, M)."""
    own = speeds_by_group.get(grp, {})
    groups = [own] if len(own) >= 2 else [g for g in speeds_by_group.values() if len(g) >= 2]
    df = sum(len(g) - 1 for g in groups)                      # 무리마다 합이 0 이라 Σŝ² ÷ (M−1) 이 표본 분산
    if df <= 0:
        return 1.0, 0.0, len(own)
    sigma = math.sqrt(sum(v * v for g in groups for v in g.values()) / df)
    return math.exp(1.96 * sigma * math.sqrt(1 + 1 / max(len(own), 1))), sigma, len(own)


def n_eff(k, preps, rho_s, rho_p, rho_chip=0.0):
    """유효 관측 수 — k 섹터 × P prep 의 평균이 줄이는 분산의 역수. 관측 하나가 교정 곡선에서 벗어나는 분산을 넷으로 나눈다:
    ρ_chip = 칩 효과(7섹터·모든 prep 에 공통 — 아무리 늘려도 안 준다) · 나머지 1−ρ_chip 은 칩 안 몫이고 그 안에서 ρ_s = 같은 prep 안 섹터 간,
    ρ_p = 같은 섹터 prep 간 상관(칩 안 표에서 잰 값이라 칩 안 몫에 대한 비율). ρ_chip 0 · ρ_s 1 · P 1 이면 1 (v3 와 같다), 전부 0 이면 k·P.
    ρ_chip 이 c 면 n_eff 는 1/c 를 못 넘는다 — 「7번 재도 그 칩이 평균적인 칩이 되진 않는다」."""
    w = 1 - rho_chip
    return 1.0 / (rho_chip + w * (rho_s / preps + rho_p / k + (1 - rho_s - rho_p) / (k * preps)))


def _logmeanexp(vals):
    m = max(vals)
    return m + math.log(sum(math.exp(v - m) for v in vals) / len(vals))


def curve_loglik(obs, mem, evidence=1):
    """곡선 지점(bin_start)마다 관측 B 의 로그 우도 — 관측별 로그 점수의 평균 × 유효 관측 수(evidence).

    evidence 1 이면 prep 전부를 관측 하나로 친다(v3 기본). 측정 잡음만 보면 따로 돌린 prep 은 독립이라 prep 횟수를 곱할 수
    있지만, 처음 보는 칩에는 교정 곡선과의 차이가 있고 그것은 prep 을 반복해도 줄지 않는다 — 합성 복원에서 곱하면 정체 칩을
    뺀 prep 5회의 95% 구간이 82% 만 품었다(곱하지 않으면 96%) (2026-10-01, 로그 48 [D48-58]). v4 는 그 사이를 재서 넣는다 (n_eff)."""
    return {b: evidence * sum(_logmeanexp([m.logpdf(x) for m in ms]) for x in obs) / len(obs)
            for b, ms in mem.items()}


def posterior(obs, mem, rate_range=1.0, evidence=1, support=None, prior=None):
    """관측 목록(선택한 눈금) → {x 구간 bin_start: 확률}. x(누적 사이클)는 1-MAX_CYCLE 에 평평한 사전. evidence 는 유효 관측 수.

    속도 배율 r 을 [1/R, R] 로그 균등으로 적분한다: P(x) ∝ ∫ L(x·r) d ln r. 곡선 지점 M = x·r 로 바꾸면 d ln r = dM/M 이라,
    곡선 구간 [x/R, x·R] 에 걸치는 1k 구간을 빠짐없이 더하되 구간마다 ln(걸친 끝 ÷ 걸친 시작)을 곱한다 (v3.2 — r 을 41점만
    찍던 격자는 x 가 크면 곡선 구간을 건너뛰어 68% 구간이 빗살처럼 쪼개졌다, 로그 48 [D48-98]).
    곡선에 없는 지점(교정 범위 밖)은 0 — 그래서 큰 x 는 r 이 작은 쪽만 기여하고, 그것이 교정 범위가 주는 자연스러운 제약이다.
    rate_range ≤ 1 이면 r = 1 하나."""
    ll = curve_loglik(obs, mem, evidence)
    m = max(ll.values())
    post = {}
    for xb in range(1, (support or MAX_CYCLE) + 1, 1000):      # support: v4.3 연구용 지지 상한(기본 = 답 범위)
        c = xb + 499                                           # x 구간 중앙
        if rate_range <= 1:
            mb = int((c - 1) // 1000) * 1000 + 1
            tot = math.exp(ll[mb] - m) if mb in ll else 0.0
        else:
            lo, hi = c / rate_range, c * rate_range            # 곡선 지점 M = x·r 의 범위
            tot = 0.0
            for mb in range(int((lo - 1) // 1000) * 1000 + 1, int(hi) + 1, 1000):
                a, z = max(lo, mb), min(hi, mb + 1000)         # 이 1k 구간이 범위에 걸친 부분
                if mb in ll and z > a:
                    tot += math.exp(ll[mb] - m) * math.log(z / a)
        if tot > 0:
            post[xb] = tot / c if prior == "log" else tot     # prior="log": x 에 로그 균등 사전(연구용)
    z = sum(post.values())
    return {b: v / z for b, v in post.items()}


def hpd(post, mass):
    """확률 상위부터 모아 mass 를 넘는 순간까지의 구간 집합."""
    acc, keep = 0.0, []
    for b, p in sorted(post.items(), key=lambda kv: -kv[1]):
        keep.append(b)
        acc += p
        if acc >= mass:
            break
    return sorted(keep)


def median_bin(post):
    """사후 누적 확률이 처음 절반을 넘는 1k 구간의 시작 — v3 의 대표값."""
    acc, total = 0.0, sum(post.values())
    for b in sorted(post):
        acc += post[b]
        if acc >= total / 2:
            return b
    return max(post)


def ranges(bins, width=1000):
    """[1, 1001, 2001, 5001] → [(1, 3000), (5001, 6000)] — 이어진 구간을 합친다."""
    out = []
    for b in bins:
        if out and out[-1][1] + 1 == b:
            out[-1] = (out[-1][0], b + width - 1)
        else:
            out.append((b, b + width - 1))
    return out


def fit(curves, fresh, grp, scale, split_us, model=MODEL_VERSION, rate_range=None):
    """무리 grp 의 교정 → (구성원 {bin: [...]}, 교정 칩, R, 속도 {chip: ŝ} 또는 None, σ_r).
    v4: 두 무리의 칩 속도를 내고(정렬 · σ_r), R 을 유도한다. rate_range 를 주면 그 값이 이긴다. v3: 구간 그대로 · 무리별 R 상수."""
    m = MODELS[model]
    groups = defaultdict(list)                                # v4.4 는 느린 무리가 세대 띠 둘 — 띠마다 정렬 · σ_r
    for c in curves:
        groups[chip_group(c, fresh, split_us, model)].append(c)
    chips = groups.get(grp, [])
    if not chips:
        raise SystemExit(f"{grp} 무리의 교정 칩이 없다")
    speeds, sigma_r = None, 0.0
    if m["align"]:
        by_group = {g: _speeds_cached(curves, fresh, cs) for g, cs in groups.items()}
        speeds = by_group[grp]
        if m["rate"] == "speeds":
            derived, sigma_r, _ = rate_from_speeds(by_group, grp)
            rate_range = derived if rate_range is None else rate_range
    if rate_range is None:                                    # v3 기본 — 무리별 R 상수
        rate_range = RATE_RANGE[base_group(grp)]
    return members(curves, fresh, chips, scale, m["cell"], speeds), chips, rate_range, speeds, sigma_r


def invert(ref_us, worn_us, curves, fresh, scale, split_us, rate_range=1.0, preps=1, prep_indep=False, model=MODEL_VERSION, rho=RHO,
           support=None, prior=None, uid=None, family=None):
    """입력 A·B → 결과 dict. 눈금 변환은 여기서만 한다. preps 는 prep 횟수(관측 = 섹터 × preps).
    uid 는 v4.4 의 세대 판정용 — 경계 사이(slow_gap)면 두 띠의 사후를 반반 섞는다 ([D52-21]).
    family 는 v5 의 계열("fv" · "jv") — 계열을 가르는 모델이면 꼭 준다. JV 느린 무리는 답하지 않는다 ([D52-28])."""
    if MODELS[model].get("family"):
        if family not in FAMILY_NAMES:
            raise SystemExit(f"{model} 은 계열(fv · jv)이 있어야 띠를 고른다")
    else:
        family = None
    grp = group_of(ref_us, split_us, uid, MODELS[model].get("gen_split", False), family)
    if grp == "jv_slow":
        raise SystemExit(JV_SLOW_REFUSAL.format(model=model))
    if grp != "slow_gap":
        return _invert_band(grp, ref_us, worn_us, curves, fresh, scale, split_us, rate_range, preps, prep_indep, model, rho, support, prior)
    parts = [_invert_band(g, ref_us, worn_us, curves, fresh, scale, split_us, rate_range, preps, prep_indep, model, rho, support, prior)
             for g in ("slow_old", "slow_new")]
    post = {b: 0.5 * parts[0]["post"].get(b, 0.0) + 0.5 * parts[1]["post"].get(b, 0.0) for b in set(parts[0]["post"]) | set(parts[1]["post"])}
    r = _summarize(post, MODELS[model])
    return {**parts[0], **r, "group": grp, "chips": parts[0]["chips"] + parts[1]["chips"],
            "outside_at_map": min(p["outside_at_map"] for p in parts), "below_first": min(p["below_first"] for p in parts),
            "rate_range": max(p["rate_range"] for p in parts), "sigma_r": max(p["sigma_r"] for p in parts),   # 표시용 — 넓은 쪽
            "bands": {p["group"]: p["rate_range"] for p in parts}}


JV_SLOW_REFUSAL = ("{model} 은 JV 느린 무리(신품 소거 40ms 이상)에 답하지 않는다 — 교정이 chip32 한 칩뿐이라 띠 폭을 못 잰다. "
                   "최종 보고서(12/22)까지 (로그 52 [D52-28])")


def _summarize(post, m):
    """사후 → 대표값 · MAP · 중앙값 · 평균 · 68% · 95%."""
    top = max(post, key=post.get)
    med = median_bin(post)
    mean = int(sum((b + 499.5) * p for b, p in post.items()) - 1) // 1000 * 1000 + 1   # 사후 평균이 든 1k 구간
    pb = mean if m.get("point") == "mean" else med
    return {"map": (top, top + 999), "median": (med, med + 999), "mean": (mean, mean + 999), "point": (pb, pb + 999),
            "point_kind": "평균" if m.get("point") == "mean" else "중앙값", "hpd68": ranges(hpd(post, 0.68)), "hpd95": ranges(hpd(post, 0.95)), "post": post}


def _invert_band(grp, ref_us, worn_us, curves, fresh, scale, split_us, rate_range, preps, prep_indep, model, rho, support, prior):
    """띠 하나로 역산 — invert 의 본체."""
    m = MODELS[model]
    mem, chips, rate_range, speeds, sigma_r = fit(curves, fresh, grp, scale, split_us, model, rate_range)
    obs = [v / ref_us for v in worn_us] if scale == "ratio" else list(worn_us)
    if m["evidence"] == "neff":
        if rho["sector"] is None or rho["prep"] is None or rho.get("chip") is None:
            raise SystemExit("v4 의 ρ 가 등록되지 않았다 — `--rho` 로 재서 RHO 에 적거나 --rho-sector/--rho-prep/--rho-chip 으로 준다")
        evidence = n_eff(max(1, len(obs) // preps), preps, rho["sector"], rho["prep"], rho["chip"])
    else:
        evidence = preps if prep_indep else 1
    post = posterior(obs, mem, rate_range, evidence, support, prior)
    # 밴드 검사는 r 을 빼고 곡선 위에서 가장 그럴듯한 지점(M*)의 구성원 p10 최소 ~ p90 최대로 한다
    ll = curve_loglik(obs, mem)
    mstar = max(ll, key=ll.get)
    lo = min(mm.lo for mm in mem[mstar])
    hi = max(mm.hi for mm in mem[mstar])
    outside = sum(1 for x in obs if not lo <= x <= hi)
    below = sum(1 for x in obs if x < lo)
    return {"group": grp, "chips": chips, **_summarize(post, m), "outside_at_map": outside, "n_obs": len(obs), "rate_range": rate_range,
            "below_first": below if mstar == min(ll) else 0,       # 곡선 첫 구간보다도 덜 닳은 관측 — 신품 쪽으로 밖
            "evidence": evidence, "speeds": speeds, "sigma_r": sigma_r}


def rate_label(rate_range, model=MODEL_VERSION):
    """R 표기 — None(기본)이면 v3 는 무리별 상수, v4 는 속도 흩어짐에서 유도."""
    if rate_range is None:
        if MODELS[model]["rate"] == "speeds":
            return "유도 (σ_r)"
        return f"빠른 {RATE_RANGE['fast']:g} · 느린 {RATE_RANGE['slow']:g}"
    return f"{rate_range:g}"


def coverage_band(n, q):
    """정답 n 점 · 명목 q 의 합격 띠 — 포함률이 정확히 q 여도 흔들리는 2σ(이항 근사). → (최소 적중, 최대 적중).
    LOCO 를 돌리기 전에 정해 두는 값이다 (v4 — 포함률을 손잡이로 쓰지 않는다). 점들이 칩 몇 개에서 나와 독립이 아니라 띠는 실제보다 좁다."""
    half = 1.96 * math.sqrt(n * q * (1 - q))
    return max(0, math.ceil(n * q - half)), min(n, math.floor(n * q + half))


def band_verdict(hits, n, q):
    lo, hi = coverage_band(n, q)
    word = "합격" if lo <= hits <= hi else ("과신" if hits < lo else "과소신")
    return f"{int(q * 100)}% 띠 {lo}-{hi}/{n} → {word}" + (" (전부 적중 — 과소신 기록)" if word == "합격" and hits == n and q < 1 else "")


def fmt_ranges(rs):
    return " · ".join(f"{a:,}-{b:,}" for a, b in rs)


# ---------- 화면 (시연용 — 기록 파일(--out)은 위의 입력 A·B · 답 줄 그대로) ----------

def grade(post):
    """사후 확률이 가장 큰 등급과 그 확률. 등급은 정격 대비 구간(GRADES) — 구간 끝 사이클 기준으로 1k 구간을 나눈다."""
    mass, lo = [], 0.0
    for hi, name in GRADES:
        mass.append((sum(p for b, p in post.items() if lo * RATED < b + 999 <= hi * RATED), name, lo, hi))
        lo = hi
    p, name, lo, hi = max(mass)
    span = f"{hi:.0%} 미만" if lo == 0 else f"{lo:.0%} 이상" if hi >= 1 else f"{lo:.0%}-{hi:.0%}"
    return name, span.replace("%-", "-"), p


def sparkline(post, top):
    """사후 분포를 한 줄 점자 막대로 — 1k 구간 하나가 점 한 열(글자 하나에 두 열), 높이 4단. 가장 큰 구간이 꽉 찬 열."""
    cols = [post.get(k * 1000 + 1, 0.0) for k in range(top // 1000)]
    peak = max(cols) or 1
    lv = [0 if v == 0 else max(1, round(v / peak * 4)) for v in cols]
    left, right = (0, 0x40, 0x44, 0x46, 0x47), (0, 0x80, 0xA0, 0xB0, 0xB8)   # 점자 점은 아래부터 채운다
    return "".join(chr(0x2800 + left[lv[i]] + right[lv[i + 1]]) for i in range(0, len(lv) - 1, 2))


def _w(s):
    import unicodedata
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in s)


def _row(label, text, width=13):
    """계획 화면(run_wear.py)과 같은 꼴 — 라벨을 화면 폭 width 칸에 맞춘다 (한글은 2칸). 「68% 신뢰구간」 이 12칸이라 13."""
    return label + " " * max(0, width - _w(label)) + ": " + text


def chip_label(uids):
    if len(uids) != 1:
        return "UID " + " · ".join(sorted(uids)) + ("  ⚠ 로그의 칩이 서로 다르다" if uids else "(로그에 없음)")
    uid = next(iter(uids))
    try:
        import sys
        sys.path.insert(0, str(REPO / "host" / "capture"))
        import chip_registry
        label = chip_registry.label_for(uid)
    except Exception:
        label = None
    return f"{label} (UID {uid})" if label else f"UID {uid} (등록부에 없음)"


def family_line(fam):
    """v5 계열 판별 한 줄 (기록용)."""
    side = lambda v: {"fv": "FV", "jv": "JV", "?": "어느 쪽도 아님"}.get(v, "—")
    prog = "—" if fam["program_ms"] is None else f"{fam['program_ms']:.2f}ms → {side(fam['program'])}"
    return (f"계열    {FAMILY_NAMES[fam['family']]} — 욕조곡선 폭 {fam['width_ps']:,.0f}ps (JV ≤ {FAMILY_WIDTH_PS:,} < FV) · "
            f"교차 확인 UID → {side(fam['uid'])} · 프로그램 {prog}")


def mismatch_line(fam):
    return (f"경고    계열 불일치 — {' · '.join(fam['mismatch'])} 이(가) 폭과 다른 계열을 가리킨다. 폭을 따른다 "
            "(로그 52 [D52-27] — 재마킹 · 다른 다이 의심, 로그 56)")


def screen(uids, sectors, runs, ref, worn, r, rate_range, split_us, fam=None):
    """시연용 결과 화면 — 무엇을 쟀고 · 무엇과 비교했나 → 분포와 숫자 → 판정. fam 은 v5 계열 판별(없으면 v4.x 화면 그대로)."""
    rule = "─" * 61
    med = statistics.median(worn)
    a, b = r.get("point", r["median"])
    hi95 = max(z for _, z in r["hpd95"])
    top = min(MAX_CYCLE, max(40_000, math.ceil(hi95 / 20_000) * 20_000))   # 막대는 top/2k 글자 (1k 구간이 점 한 열)
    width, axis = top // 2000, ""
    for k in range(5):                                       # 눈금 글자를 막대의 0 · ¼ · ½ · ¾ · 끝에 맞춘다
        t = top * k // 4
        axis += " " * max(1 if k else 0, round(width * k / 4) - len(axis)) + ("0" if t == 0 else f"{t // 1000}k")
    name, span, p = grade(r["post"])
    fast = r["group"] in ("fast", "jv_fast")
    rated = f"{RATED // 10_000}만 회" if RATED % 10_000 == 0 else f"{RATED:,} 회"
    used = "1% 미만" if (a + b) / 2 < RATED / 100 else f"약 {round((a + b) / 2 / RATED * 100)}%"
    upper = f"95% 상한으로 잡아도 {math.ceil(hi95 / RATED * 100)}%" if hi95 < RATED else "95% 상한은 정격 끝"
    fresh_side = r["outside_at_map"] and r["below_first"] == r["outside_at_map"]
    out = ["── 수명 역산 " + "─" * 48,
           _row("칩", chip_label(uids)),
           *([_row("계열", f"{FAMILY_NAMES[fam['family']]} — 욕조곡선 폭 {fam['width_ps']:,.0f}ps "
                     f"({'JV' if fam['family'] == 'jv' else 'FV'} 쪽, 문턱 {FAMILY_WIDTH_PS:,}ps)")] if fam else []),
           *([_row("주의", f"계열 불일치 — {' · '.join(fam['mismatch'])} 은(는) 다른 계열 (폭을 따름, 재마킹 의심)")] if fam and fam["mismatch"] else []),
           _row("측정", f"섹터 {min(sectors)}-{max(sectors)}, 소거 시간 {runs}회 측정"),
           _row("기준 섹터", f"{REFERENCE.start}-{REFERENCE.stop - 1} 섹터, 소거 시간 {ref / 1000:.1f}ms → "
                f"{'빠른' if fast else '느린'} 무리 ({split_us / 1000:g}ms {'미만' if fast else '이상'})"),
           _row("마모 섹터", f"{WORN.start}-{WORN.stop - 1} 섹터, 소거 시간 {med / 1000:.1f}ms ({ref / 1000:.1f}ms 의 {med / ref:.2f}배)"),
           _row("교정 곡선", f"같은 무리 {len(r['chips'])}칩 (" + " · ".join(sorted(r["chips"])) + ")"
                + (f" · R={rate_range:g}" if rate_range > 1 else "")),
           rule,
           #"  확률" + " " * 7 + sparkline(r["post"], top),
           #" " * 13 + axis + "   누적 P/E",
           _row("추정 결과", f"{a:,}-{b:,} 회 (사후 {r.get('point_kind', '중앙값')} 활용)"),
           _row("68% 신뢰구간", fmt_ranges(r["hpd68"]) + " 회"),
           _row("95% 신뢰구간", fmt_ranges(r["hpd95"]) + " 회"),
           _row("정격 대비", f"{rated} 중 {used} 사용 ({upper})")]
    if fresh_side:                                            # 곡선 첫 구간보다도 아래 — 경고가 아니라 신품이라는 뜻이다
        out.append(_row("참고", "교정 첫 구간(1-1,000회)보다 덜 닳음"))
    elif r["outside_at_map"]:
        out.append(_row("주의", f"관측 {r['outside_at_map']}/{r['n_obs']} 이 가장 그럴듯한 구간의 교정 밴드 밖"
                        + (" — 전부 밖: 교정 범위 밖이거나 무리 선택이 틀렸다" if r["outside_at_map"] == r["n_obs"] else "")))
    hold = r["outside_at_map"] == r["n_obs"] and not fresh_side
    return out + [rule, _row("판정", "보류 — 관측이 교정 곡선 밖이다" if hold else f"{name} (정격의 {span}) — 확률 {p:.0%}"), rule]


# ---------- 모의 블라인드 ----------

def loco(curves, fresh, scale, split_us, cycles=LOCO_CYCLES, rate_range=1.0, model=MODEL_VERSION, rho=RHO):
    """교정 칩 하나씩 빼고 자기 p50 으로 맞힌다. 행마다 (칩, 정답, 사후 중앙값, 68%, 95%, 정답∈68, 정답∈95).
    정렬·σ_r 은 invert 가 빠진 칩 없는 rest 로 다시 낸다 (누수 없음)."""
    rows = []
    for chip in sorted(curves):
        rest = {c: v for c, v in curves.items() if c != chip}
        grp = chip_group(chip, fresh, split_us, model)
        if not any(chip_group(c, fresh, split_us, model) == grp for c in rest):
            continue
        for cyc in cycles:
            b = (cyc - 1) // 1000 * 1000 + 1
            if b not in curves[chip]:
                continue                                  # 공백 구간 (chip07 60k·80k)
            worn = [c.p50 for c in curves[chip][b].values()]
            r = invert(fresh[chip], worn, rest, fresh, scale, split_us, rate_range, model=model, rho=rho, uid=uid_of(chip),
                       family=model_family(chip, model))
            in68 = any(a <= cyc <= z for a, z in r["hpd68"])
            in95 = any(a <= cyc <= z for a, z in r["hpd95"])
            rows.append((chip, cyc, r.get("point", r["median"]), r["hpd68"], r["hpd95"], in68, in95))
    return rows


# ---------- 부속 연구 (옵션으로만 켠다 — 등록된 모델·기본 --loco 는 위 경로 그대로) ----------
#
# --loco-obs single : 빠진 칩의 관측을 구간 p50 대신 그 1k 구간 A 행에서 섹터마다 사이클 k 개(--prep-k)를 뽑은 중앙값으로 —
#                     실전 prep k 회와 같은 흔들림. seed 고정(--seed), --reps 회 반복
# --dx 5000|10000   : 두 번째 dose(로그 51 §6). 정답 x 뒤 x+1..x+Δx 의 A 행(7섹터 × Δx)에 직선을 맞춘 기울기를 관측에 더한다.
#                     교정 칩은 같은 방법의 구간별 기울기 곡선이 구성원이다. 속도 배율 r 인 칩의 Δx 실제 사이클은 곡선 위 r·Δx 이므로
#                     관측 기울기는 r × (곡선 지점 x·r 에서 창 r·Δx 의 기울기) 와 맞댄다 — 기울기가 r 을 좁히는 정보가 된다
# A 행 세션은 docs/results/data/wear_curves/wear_curves_2026-09.md 의 재현 명령과 같다

A_SESSIONS = {
    "chip01": (("1790091548", "1790212214"), ()),
    "chip02": (("1791280572", "1792520588"), ()),                      # v4.3 7장 판: 100k → 200k (2026-10-22)
    "chip03": (("1790408609", "1791990254"), ()),                      # v4.3: 100k → 200k (2026-10-15)
    "chip04": (("1790423530", "1790482991", "1790491294"), ((66654, 66671),)),
    "chip06": (("1790788847", "1791740291", "1791800419"), ()),        # v4.3: 100k → 200k (2026-10-13)
    "chip07": (("1790494073", "1790562456", "1790643103", "1792429510", "1792494559"), ()),   # v4.3 6장 판: 103.6k → 178.1k · 178.8k → 200k (2026-10-21)
    "chip09": (("1790786787", "1791904816"), ()),                      # v4.3: 100k → 200k (2026-10-14)
    "chip15": (("1791078343", "1791123800", "1792080192"), ((69109, 69109),)),   # v4.3: 100k → 200k (2026-10-16)
    "chip18": (("1790989701",), ()),
    # v4.4 (로그 52 [D52-22]) — 곡선의 --drop-cycles 와 같은 구간을 뺀다
    "chip08": (("1793893689", "1795524494"), ()),
    "chip12": (("1790852877", "1790880923"), ((3014, 3015), (3384, 3385), (4195, 4195), (6234, 6234), (6625, 6625), (6652, 6652), (7331, 7400))),
    "chip21": (("1792170748",), ()),
    "chip25": (("1795627244", "1795700791"), ()),
    # 교정이 아닌 채점용 (교정 명단은 CALIB) — chip30 표본 밖 채점(로그 52 [D52-24]) · JV chip10 · 14(v5 전 FV 교정 채점, §24)
    "chip30": (("1796300717",), ()),
    "chip10": (("1791175305",), ()),
    "chip14": (("1791089978", "1791201358", "1791204058"), ()),
    "chip33": (("1796385775",), ()),                                  # v5 JV 빠른 교정 (2026-12-05)
    "chip34": (("1796461513", "1796492953"), ()),                     # v5 JV 빠른 교정 (2026-12-06) — 40,001-42,953 은 호스트 종료로 행 없음
    "chip42": (("1797957572", "1798002920", "1798048642"), ()),       # v5 표본 밖 채점 (2026-12-24) — 60,001-68,300 은 PC 꺼짐으로 행 없음
}
LONG_GAP = 1000                            # Δx 창 안에 이만큼 이어진 결측(모든 섹터 행 없음)이 있으면 그 점은 판정에서 뺀다
SLOPE_MIN_FILL = 0.5                       # 교정 쪽 기울기 창에 행이 이 비율 아래면 그 지점의 구성원은 없는 것으로 친다
BUCKETS = ((0, 3_000, "≤3k"), (3_000, 20_000, "3-20k"), (20_000, 50_000, "20-50k"), (50_000, 100_000, "50-100k"))


class ARows:
    """칩 하나의 A 행 소거 시간 (섹터 × 사이클, µs, 결측 NaN) 과 창 기울기용 누적합."""

    @classmethod
    def load(cls, chip):
        import numpy as np
        import wear_curves as wc
        if chip not in A_SESSIONS:
            raise SystemExit(f"{chip} 의 A 행 세션이 A_SESSIONS 에 없다")
        dirs, drop = A_SESSIONS[chip]
        paths = [REPO / "data" / "wear" / d for d in dirs]
        missing = [str(p) for p in paths if not (p / "A.txt").exists()]
        if missing:
            raise SystemExit(f"{chip} 의 A 행이 없다: {', '.join(missing)}")
        rows, _ = wc.load_sessions(paths, drop)
        e = np.full((7, max(c for c, _ in rows) + 1), np.nan)
        for (c, s), (te, _tp) in rows.items():
            if s in WORN:
                e[s, c] = te
        return cls(e)

    def __init__(self, e):
        """e: (7, 최대 사이클 + 1) 소거 시간 µs, 결측 NaN. 열 0 은 쓰지 않는다."""
        import numpy as np
        self.max_cycle = e.shape[1] - 1
        self.e = e
        ok = ~np.isnan(e)
        x = np.arange(self.max_cycle + 1, dtype=float)
        z = np.zeros((7, 1))
        v = np.where(ok, e, 0.0)
        self.cs = {k: np.concatenate([z, np.cumsum(a, axis=1)], axis=1) for k, a in
                   (("n", ok * 1.0), ("x", ok * x), ("xx", ok * x * x), ("e", v), ("xe", v * x), ("ee", v * v))}
        allmiss = (~ok).all(axis=0)
        allmiss[0] = False
        self.miss_run = self._runs(allmiss)

    @staticmethod
    def _runs(mask):
        out, start = [], None
        for i, m in enumerate(mask):
            if m and start is None:
                start = i
            elif not m and start is not None:
                out.append((start, i - 1))
                start = None
        if start is not None:
            out.append((start, len(mask) - 1))
        return out

    def has_long_gap(self, a, b):
        return any(min(b, z) - max(a, s) + 1 >= LONG_GAP for s, z in self.miss_run if s <= b and z >= a)

    def window_slope(self, a, length):
        """사이클 a..a+length-1 의 7섹터 행에 직선 하나 — (기울기 µs/사이클, σ, 채운 비율) 또는 None.

        σ = max(섹터별 기울기 표준편차/√7, 회귀 표준오차, 2%·|기울기|). µs/사이클은 수치로 ms/1k 와 같다."""
        import numpy as np
        b = a + length
        if a < 1 or b - 1 > self.max_cycle or length < 2:
            return None
        w = {k: v[:, b] - v[:, a] for k, v in self.cs.items()}
        n = w["n"].sum()
        if n < SLOPE_MIN_FILL * 7 * length:
            return None
        sx, sxx, se, sxe, see = (w[k].sum() for k in ("x", "xx", "e", "xe", "ee"))
        vx = sxx - sx * sx / n
        slope = (sxe - sx * se / n) / vx
        ssr = max(see - se * se / n - slope * (sxe - sx * se / n), 0.0)
        se_reg = math.sqrt(ssr / max(n - 2, 1) / vx)
        dx = w["n"] * w["xx"] - w["x"] ** 2
        good = (w["n"] >= 2) & (dx > 0)
        per = (w["n"][good] * w["xe"][good] - w["x"][good] * w["e"][good]) / dx[good]
        spread = float(np.std(per, ddof=1)) / math.sqrt(len(per)) if len(per) > 1 else 0.0
        sigma = max(spread, se_reg, SIGMA_FLOOR * abs(slope), 1e-9)
        return slope, sigma, n / (7 * length)

    def sample_obs(self, b, k, rng):
        """1k 구간 b 에서 섹터마다 사이클 k 개를 뽑은 소거 시간 중앙값 7개 (µs)."""
        import numpy as np
        out = []
        for s in WORN:
            seg = self.e[s, b:b + 1000]
            vals = seg[~np.isnan(seg)].tolist()
            out.append(statistics.median(rng.sample(vals, min(k, len(vals)))))
        return out

    def full_cycles(self, b, length=1000):
        """구간 [b, b+length) 에서 7섹터 행이 모두 있는 사이클 목록."""
        import numpy as np
        seg = self.e[:, b:b + length]
        return [b + i for i in np.flatnonzero(~np.isnan(seg).any(axis=0))]

    def sample_rows(self, b, preps, rng):
        """v4 LOCO 관측 — 1k 구간 b 에서 사이클 preps 개를 뽑아 그 A 행(7섹터)을 그대로 (prep 순 · 섹터 순, 7·preps 개 µs).
        같은 사이클의 7섹터를 함께 쓰므로 한 prep 안의 섹터 상관이 실전처럼 들어간다."""
        cyc = self.full_cycles(b)
        return [float(self.e[s, c]) for c in rng.sample(cyc, min(preps, len(cyc))) for s in WORN]

    def prep_tables(self, preps, per_bin, rng, lo=1, hi=MAX_CYCLE):
        """ρ 측정용 — 1k 구간마다 연속 사이클 preps 개 × 7섹터 표를 per_bin 개 (시작 사이클은 무작위). 연속이라 추세는 무시할 만하다."""
        tables = []
        for b in range(lo, hi + 1, 1000):
            cyc = set(self.full_cycles(b))
            starts = [c for c in cyc if all(c + i in cyc for i in range(preps))]
            for a in rng.sample(starts, min(per_bin, len(starts))):
                tables.append([[float(self.e[s, a + i]) for s in WORN] for i in range(preps)])
        return tables


def load_arows(chips):
    """있는 칩만 A 행을 읽는다 → ({chip: ARows}, [(chip, 이유)]). 세션 미등록·파일 없음은 빼고 이유를 돌려준다."""
    out, missing = {}, []
    for c in chips:
        try:
            out[c] = ARows.load(c)
        except SystemExit as e:
            missing.append((c, str(e)))
    return out, missing


def variance_components(table):
    """P×k 표(행 prep · 열 섹터) → (ρ_s, ρ_p). 이원 랜덤효과 적률 추정 — 행 효과 몫이 같은 prep 안 상관 ρ_s,
    열 효과 몫이 같은 섹터 prep 간 상관 ρ_p. 음수 분산은 0 으로."""
    import numpy as np
    t = np.asarray(table, float)
    P, k = t.shape
    gm, rm, cm = t.mean(), t.mean(axis=1), t.mean(axis=0)
    ms_r = k * ((rm - gm) ** 2).sum() / (P - 1)
    ms_c = P * ((cm - gm) ** 2).sum() / (k - 1)
    ms_e = ((t - rm[:, None] - cm[None, :] + gm) ** 2).sum() / ((P - 1) * (k - 1))
    v_r, v_c = max((ms_r - ms_e) / k, 0.0), max((ms_c - ms_e) / P, 0.0)
    tot = v_r + v_c + ms_e
    return v_r / tot, v_c / tot


def rho_from_preps(erase, preps):
    """prep 로그 P 개의 섹터 0-6 소거 시간 → (ρ_s, ρ_p). 섹터마다 값이 정확히 P 개여야 한다."""
    if preps < 2 or any(len(erase.get(s, [])) != preps for s in WORN):
        raise SystemExit(f"prep 로그가 둘 이상이고 섹터 0-6 마다 소거 값이 {preps}개여야 한다 (prep 로그 {preps}개)")
    return variance_components([[erase[s][p] for s in WORN] for p in range(preps)])


def chip_effect_tables(curves, fresh, arows, split_us, scale, per_bin, rng, model=MODEL_VERSION):
    """ρ_chip 측정용 — 교정 칩 j 마다 자기 1k 구간 b 의 A 행 한 줄(7섹터)을, 나머지 칩들의 정렬된 혼합(공통 시계 b·r̂_j 의 구성원 p50 중앙값)과
    비교한 로그 잔차 7개를 한 표로. 구간마다 per_bin 줄. 칩 안 표로는 칩 효과가 평균에 묻혀 보이지 않으니, 칩을 하나씩 빼고 나머지와 비교해야 보인다.
    속도 r̂ 는 전체 교정에서 한 번(측정이지 블라인드가 아니다). → [(chip, [잔차 7개]), ...]"""
    tables = []
    for grp in sorted({chip_group(c, fresh, split_us, model) for c in curves}):
        chips = [c for c in sorted(curves) if chip_group(c, fresh, split_us, model) == grp]
        if len(chips) < 2:
            continue
        speeds = chip_speeds(curves, fresh, chips)
        for j in chips:
            if j not in arows:
                continue
            mem = members(curves, fresh, [c for c in chips if c != j], scale, "gauss", speeds)
            rj, div = math.exp(speeds[j]), fresh[j] if scale == "ratio" else 1.0
            for b in range(1, MAX_CYCLE + 1, 1000):
                cb = int(((b + 499) * rj - 1) // 1000) * 1000 + 1          # 공통 시계의 구간
                if b not in curves[j] or cb not in mem:
                    continue
                ref = math.log(statistics.median(m.mu for m in mem[cb]))
                vals = arows[j].sample_rows(b, per_bin, rng)
                for i in range(0, len(vals), len(WORN)):
                    tables.append((j, [math.log(v / div) - ref for v in vals[i:i + len(WORN)]]))
    return tables


def icc_oneway(tables):
    """표(집단)마다 k 개 값 → 집단 간 분산의 몫 (일원 랜덤효과 적률 추정, 음수는 0). chip_effect_tables 의 잔차에 쓰면 ρ_chip."""
    k, n = len(tables[0]), len(tables)
    means = [statistics.fmean(t) for t in tables]
    gm = statistics.fmean(means)
    ms_b = k * sum((m - gm) ** 2 for m in means) / (n - 1)
    ms_w = sum((v - m) ** 2 for t, m in zip(tables, means) for v in t) / (n * (k - 1))
    vb = max((ms_b - ms_w) / k, 0.0)
    return vb / (vb + ms_w) if vb + ms_w > 0 else 0.0


def _q(vals, p):
    v = sorted(vals)
    return v[min(len(v) - 1, int(p * len(v)))]


def posterior_dx(obs, mem, rate_range, slope_obs, slope_members, dx):
    """posterior 에 기울기 우도를 곱한 것. slope_obs = (기울기, σ) 는 눈금 적용 뒤, slope_members = [(ARows, 분모)]."""
    ll = curve_loglik(obs, mem)
    rs = [1.0] if rate_range <= 1 else [rate_range ** (-1 + 2 * i / (N_RATE - 1)) for i in range(N_RATE)]
    cache = {}
    logt = {}
    for xb in range(1, MAX_CYCLE + 1, 1000):
        c = xb + 499
        terms = []
        for r in rs:
            mb = int((c * r - 1) // 1000) * 1000 + 1
            if mb not in ll:
                continue
            key = (round(c * r), round(dx * r))
            if key not in cache:
                vals = []
                for arows, div in slope_members:
                    w = arows.window_slope(*key)
                    if w is not None:
                        vals.append((w[0] / div, w[1] / div))
                cache[key] = vals
            vals = cache[key]
            if not vals:
                continue
            ls = _logmeanexp([_logpdf(slope_obs[0], r * mu, r * s) for mu, s in vals])
            terms.append(ll[mb] + ls)
        if terms:
            logt[xb] = _logmeanexp(terms) + math.log(len(terms) / len(rs))
    m = max(logt.values())
    post = {b: math.exp(v - m) for b, v in logt.items()}
    z = sum(post.values())
    return {b: v / z for b, v in post.items()}


def loco_study(curves, fresh, scale, split_us, rate_range, obs_mode="p50", prep_k=3, seed=0, reps=20, dx=0,
               arows=None, cycles=LOCO_CYCLES, model=MODEL_VERSION, rho=RHO, support=None, prior=None, keep_post=False):
    """모의 블라인드 (부속 연구 · v4 의 등록 LOCO). 행 = dict(칩, 무리, 정답, 반복, MAP, 사후 중앙값, 68%, 95%, 포함 여부) · 뺀 점 = [(칩, 정답, 이유)].
    obs_mode: p50 = 구간 p50 7개 · single = 섹터마다 사이클 prep_k 개의 중앙값 · rows = A 행 prep_k 개 그대로(7·prep_k 개, v4 등록 방식)."""
    import random
    rows, skipped = [], []
    for chip in sorted(curves):
        rest = {c: v for c, v in curves.items() if c != chip}
        grp = chip_group(chip, fresh, split_us, model)
        cal = [c for c in rest if chip_group(c, fresh, split_us, model) == grp]
        if not cal:
            continue
        if obs_mode in ("single", "rows") and chip not in arows:
            skipped.append((chip, 0, "A 행 세션이 A_SESSIONS 에 없거나 data/wear 에 없다"))
            continue
        for cyc in cycles:
            b = (cyc - 1) // 1000 * 1000 + 1
            if b not in curves[chip]:
                continue
            slope_obs, slope_members = None, None
            if dx:
                if cyc + dx > MAX_CYCLE:
                    skipped.append((chip, cyc, f"x+Δx = {cyc + dx:,} > 100k"))
                    continue
                if arows[chip].has_long_gap(cyc + 1, cyc + dx):
                    skipped.append((chip, cyc, f"창 {cyc + 1:,}-{cyc + dx:,} 이 A 행 결측 구간에 걸림"))
                    continue
                w = arows[chip].window_slope(cyc + 1, dx)
                div = fresh[chip] if scale == "ratio" else 1.0
                slope_obs = (w[0] / div, w[1] / div)
                slope_members = [(arows[c], fresh[c] if scale == "ratio" else 1.0) for c in cal]
            n_rep = reps if obs_mode in ("single", "rows") else 1
            rng = random.Random(f"{seed}:{chip}:{cyc}")
            for rep in range(n_rep):
                if obs_mode == "single":
                    worn = arows[chip].sample_obs(b, prep_k, rng)
                elif obs_mode == "rows":
                    worn = arows[chip].sample_rows(b, prep_k, rng)
                else:
                    worn = [c.p50 for c in curves[chip][b].values()]
                if dx:
                    obs = [v / fresh[chip] for v in worn] if scale == "ratio" else list(worn)
                    mem = members(rest, fresh, cal, scale)
                    post = posterior_dx(obs, mem, RATE_RANGE[base_group(grp)] if rate_range is None else rate_range, slope_obs, slope_members, dx)
                    top, med = max(post, key=post.get), median_bin(post)
                    h68, h95 = ranges(hpd(post, 0.68)), ranges(hpd(post, 0.95))
                else:
                    r = invert(fresh[chip], worn, rest, fresh, scale, split_us, rate_range,
                               preps=prep_k if obs_mode == "rows" else 1, model=model, rho=rho, support=support, prior=prior, uid=uid_of(chip),
                               family=model_family(chip, model))
                    top, med, h68, h95 = r["map"][0], r.get("point", r["median"])[0], r["hpd68"], r["hpd95"]
                    post = r["post"]
                rows.append({"chip": chip, "group": grp, "x": cyc, "rep": rep, "map": top, "med": med, "h68": h68, "h95": h95,
                             "in68": any(a <= cyc <= z for a, z in h68), "in95": any(a <= cyc <= z for a, z in h95),
                             "slope": slope_obs[0] if slope_obs else None, **({"post": post} if keep_post and not dx else {})})
    return rows, skipped


def study_metrics(rows):
    """포함률(반복 평균) · 68% 바깥 폭 중앙값 · 바깥 폭/대표값 중앙값·90분위 · 대표값/정답 중앙값. 대표값은 사후 중앙값(v3)."""
    if not rows:
        return None
    outer = [r["h68"][-1][1] - r["h68"][0][0] + 1 for r in rows]
    medc = [r["med"] + 499.5 for r in rows]
    rel = sorted(o / m for o, m in zip(outer, medc))
    return {"n_pts": len({(r["chip"], r["x"]) for r in rows}), "n": len(rows),
            "in68": sum(r["in68"] for r in rows) / len(rows), "in95": sum(r["in95"] for r in rows) / len(rows),
            "outer": statistics.median(outer), "rel50": statistics.median(rel), "rel90": rel[min(len(rel) - 1, int(0.9 * len(rel)))],
            "med_ratio": statistics.median(m / r["x"] for m, r in zip(medc, rows))}


def print_study(rows, skipped, label):
    def line(name, sub):
        m = study_metrics(sub)
        if m is None:
            print(f"| {label} | {name} | 0 | — | — | — | — | — | — |")
            return
        print(f"| {label} | {name} | {m['n_pts']} | {m['in68']:.1%} | {m['in95']:.1%} | {m['outer']:,.0f} | "
              f"{m['rel50']:.2f} | {m['rel90']:.2f} | {m['med_ratio']:.2f} |")
    print("| 조건 | 부분 | 점 | 정답∈68 | 정답∈95 | 68% 바깥 폭 중앙값 | 바깥 폭/추정 중앙값 | 90분위 | 추정/정답 중앙값 (추정 = 사후 중앙값) |")
    print("|---|---|---|---|---|---|---|---|---|")
    line("전체", rows)
    if rows:
        m = study_metrics(rows)
        print("합격 띠 (점 수 기준 2σ · 반복은 평균): " + " · ".join(
            band_verdict(round(m[k] * m["n_pts"]), m["n_pts"], q) for k, q in (("in68", 0.68), ("in95", 0.95))))
    for g, name in (("fast", "빠른 무리"), ("slow", "느린 무리")):
        line(name, [r for r in rows if base_group(r["group"]) == g])
    bands = sorted({r["group"] for r in rows} - {"fast", "slow"})     # v4.4 — 느린 세대 띠마다 따로 (띠 판정도)
    for g in bands:
        sub = [r for r in rows if r["group"] == g]
        line(GROUP_NAMES[g], sub)
    for lo, hi, name in BUCKETS:
        line(f"x {name}", [r for r in rows if lo < r["x"] <= hi])
    for g, name in (("fast", "빠른"), ("slow", "느린")):
        line(f"{name} · x 50-100k", [r for r in rows if base_group(r["group"]) == g and 50_000 < r["x"] <= 100_000])
    for g in [g for g in ("fast", "slow") if any(base_group(r["group"]) == g for r in rows)] + bands:
        sub = [r for r in rows if (r["group"] == g if "_" in g else base_group(r["group"]) == g)]
        m = study_metrics(sub)
        print(f"  {GROUP_NAMES[g]} 띠 판정: " + " · ".join(
            band_verdict(round(m[k] * m["n_pts"]), m["n_pts"], q) for k, q in (("in68", 0.68), ("in95", 0.95))))
    for chip, cyc, why in skipped:
        print(f"  판정에서 뺀 점: {chip} x={cyc:,} — {why}")


def step_slope_counts(arows, fresh, split_us, dx, model=MODEL_VERSION):
    """칩별로 1k 구간 시작점마다 창 [b, b+Δx) 기울기 ≤ 0 인 구간 수 / 전체 (0-100k 안, 창이 서는 곳만)."""
    out = []
    for chip in sorted(arows):
        n = neg = 0
        for b in range(1, MAX_CYCLE - dx + 2, 1000):
            w = arows[chip].window_slope(b, dx)
            if w is None:
                continue
            n += 1
            neg += w[0] <= 0
        out.append((chip, chip_group(chip, fresh, split_us, model), neg, n))
    return out


def pair_speed(curves, fresh, a, b, lo=1_000, hi=MAX_CYCLE):
    """a 가 b 보다 몇 배 빨리 늙나 — a(x) 와 b(x·r) 의 로그 배율 차 제곱 평균을 r 격자(로그 0.005 간격)에서 최소화.
    곡선은 1k 구간마다 섹터 p50 의 중앙값 ÷ 신품값. → (r, rmse, 맞춘 점 수). 겹치는 점이 30 미만이면 None."""
    def cv(c):
        return {k: statistics.median(v[1] for v in secs.values()) / fresh[c] for k, secs in curves[c].items()}
    A, B = cv(a), cv(b)
    top = max(B)
    best = None
    for i in range(-300, 301):
        r = math.exp(i * 0.005)
        err = []
        for x in range(lo + 500, hi, 1000):
            if x * r > top + 999:
                continue
            ya, yb = A.get(int((x - 1) // 1000) * 1000 + 1), B.get(int((x * r - 1) // 1000) * 1000 + 1)
            if ya and yb:
                err.append((math.log(ya) - math.log(yb)) ** 2)
        if len(err) >= 30 and (best is None or sum(err) / len(err) < best[1] ** 2):
            best = (r, math.sqrt(sum(err) / len(err)), len(err))
    return best


def rate_rule(curves, fresh, split_us, model=MODEL_VERSION):
    """(참고용 — 2026-10-01 [D48-60] 에서 기본 R 로 쓰지 않기로 했다: 교정 곡선 혼합이 이미 칩 산포를 품으므로 이 값은 두 번 센다)
    R 의 규칙 (로그 48 [D48-42]·[D48-53]): 무리 안 모든 쌍(r 은 a→b · b→a 양방향 로그 평균)의 |ln r| 평균 ÷ 1.13 = 개체 표준편차 σ, R = exp(√2 · 1.96 · σ).
    → (R, σ, [(a, b, r, rmse, n)])."""
    groups = defaultdict(list)
    for c in sorted(curves):
        groups[chip_group(c, fresh, split_us, model)].append(c)
    pairs = []
    for chips in groups.values():
        for i, a in enumerate(chips):
            for b in chips[i + 1:]:
                ab, ba = pair_speed(curves, fresh, a, b), pair_speed(curves, fresh, b, a)
                if ab and ba:     # 기준 칩에 따라 겹치는 구간이 달라 비대칭이다 — 양방향 로그 평균
                    r = math.exp((math.log(ab[0]) - math.log(ba[0])) / 2)
                    pairs.append((a, b, r, max(ab[1], ba[1]), min(ab[2], ba[2])))
    sigma = statistics.mean(abs(math.log(p[2])) for p in pairs) / 1.13
    return math.exp(math.sqrt(2) * 1.96 * sigma), sigma, pairs


SYN_LEVELS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.68, 0.8, 0.9, 0.95)


def _quantile_draw(q, u):
    """분위수 21개를 CDF 로 보고 u ∈ [0, 1] 를 역변환 — 조각 안은 직선."""
    pos = u * (len(q) - 1)
    i = min(int(pos), len(q) - 2)
    return q[i] + (pos - i) * (q[i + 1] - q[i])


def synthetic(curves, fresh, scale, split_us, rate_range, prep_k, n, seed=0, loo=False, runs_fix=True, model=MODEL_VERSION, rho=RHO):
    """합성 복원 — 모델 가정대로 가짜 칩을 만들고 추론이 참값을 복원하는지 n 번. → {level: 포함률}.

    생성: 무리를 고르고 정체 칩 하나 · x ~ U(1, MAX_CYCLE)(사전과 같다) · r ~ 로그균등 [1/R, R] (R 은 교정 집합에서 모델대로) ·
    곡선 지점 M = x·r 의 그 칩 셀에서 prep 마다 섹터 0-6 을 뽑는다. v4 는 M 이 공통 시계라 정체 칩의 자기 시계 M/r̂_j 의 셀을 쓴다
    (정렬 모델이 그 칩의 셀을 공통 시계 b·r̂_j 에 두므로 — 자기 시계 그대로 쓰면 유효 속도 r·r̂_j 가 [1/R, R] 을 벗어난다). v3: N(p50, (p90-p10)/2.56). v4: 셀의 분위수 21개에서 역변환 —
    prep 공통 성분(ρ_s)과 섹터 공통 성분(ρ_p)을 가우스 코퓰러로 넣어 한 prep 의 섹터들, 같은 섹터의 prep 들이 실전처럼 상관된다.
    loo 면 정체 칩을 교정에서 빼고 추론한다. runs_fix=False 는 v3 의 우도 수정 전(prep 전부를 관측 하나로)."""
    import random
    m = MODELS[model]
    rng = random.Random(seed)
    groups = defaultdict(list)
    for c in sorted(curves):
        groups[chip_group(c, fresh, split_us, model)].append(c)
    own_speed = {g: chip_speeds(curves, fresh, cs) for g, cs in groups.items()} if m["align"] else None   # 정체 칩의 r̂_j (전체 무리에서)
    hit = defaultdict(int)
    done = 0
    while done < n:
        grp = rng.choice(sorted(groups))
        chip = rng.choice(groups[grp])
        cal = [c for c in groups[grp] if not (loo and c == chip)]
        if not cal:
            continue
        mem, _, R, _, _ = fit({c: curves[c] for c in cal}, fresh, grp, scale, split_us, model, rate_range)
        x = rng.randint(1, MAX_CYCLE)
        r = R ** rng.uniform(-1, 1) if R > 1 else 1.0
        own = x * r / math.exp(own_speed[grp][chip]) if own_speed else x * r      # 공통 시계 x·r → 정체 칩의 자기 시계
        mb = int((own - 1) // 1000) * 1000 + 1
        if mb not in curves[chip]:
            continue
        sec = curves[chip][mb]
        worn = []
        if m["cell"] == "quantile":
            rs, rp, rc = rho["sector"], rho["prep"], rho["chip"]
            w = 1 - rc
            zc = math.sqrt(rc) * rng.gauss(0, 1)                             # 칩 공통 — 섹터·prep 전부에
            zs = {s: rng.gauss(0, 1) for s in sec}                           # 섹터 공통 — prep 간 상관
            for _ in range(prep_k):
                zp = rng.gauss(0, 1)                                          # prep 공통 — 섹터 간 상관
                for s, cell in sec.items():
                    z = zc + math.sqrt(w * rs) * zp + math.sqrt(w * rp) * zs[s] + math.sqrt(max(0.0, w * (1 - rs - rp))) * rng.gauss(0, 1)
                    worn.append(_quantile_draw(cell.q, 0.5 * (1 + math.erf(z / math.sqrt(2)))))
            evidence = n_eff(len(sec), prep_k, rs, rp, rc)
        else:
            for _ in range(prep_k):
                for cell in sec.values():
                    sd = max((cell.p90 - cell.p10) / 2.5631, SIGMA_FLOOR * cell.p50)
                    worn.append(rng.gauss(cell.p50, sd))
            evidence = prep_k if runs_fix else 1
        div = fresh[chip] if scale == "ratio" else 1.0
        obs = [v / div for v in worn]
        post = posterior(obs, mem, R, evidence)
        for lv in SYN_LEVELS:
            if any(a <= x <= z for a, z in ranges(hpd(post, lv))):
                hit[lv] += 1
        done += 1
    return {lv: hit[lv] / n for lv in SYN_LEVELS}


def plot_synthetic(results, path):
    """명목 확률 대 실제 포함률 — 대각선에 붙으면 모델이 말하는 확률이 정직하다. results: [(제목, {라벨: {level: 률}})]."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = "Noto Sans CJK JP"
    style = {"기본 · prep 5회": ("#2a78d6", "-"), "기본 · prep 1회": ("#eb6834", "-"),
             "prep 독립 · prep 5회": ("#8a8984", (0, (4, 3)))}
    fig, axes = plt.subplots(1, len(results), figsize=(5.2 * len(results), 4.8), sharey=True, facecolor="#fcfcfb")
    for ax, (title, series) in zip(axes if len(results) > 1 else [axes], results):
        ax.set_facecolor("#fcfcfb")
        ax.plot([0, 1], [0, 1], color="#c3c2b7", lw=1, zorder=1)
        for label, cov in series.items():
            color, ls = style[label]
            xs = list(cov)
            ys = [cov[k] for k in xs]
            ax.plot(xs, ys, color=color, ls=ls, lw=2, marker="o", ms=4, label=label, zorder=3)
        ax.set_title(title, fontsize=11, color="#0b0b0b", loc="left")
        ax.set_xlim(0, 1.08)
        ax.set_ylim(0, 1.02)
        ax.set_xlabel("모델이 말한 확률 (최고밀도 구간)", fontsize=9, color="#52514e")
        ax.grid(color="#ebeae6", lw=0.6)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color("#c3c2b7")
        ax.tick_params(colors="#52514e", labelsize=8)
    (axes[0] if len(results) > 1 else axes).set_ylabel("참값이 구간 안에 든 비율", fontsize=9, color="#52514e")
    (axes[0] if len(results) > 1 else axes).legend(frameon=False, fontsize=8, loc="upper left")
    fig.suptitle("합성 복원 — 대각선에 붙을수록 모델이 말한 확률이 정직하다 (각 500회)", fontsize=12, color="#0b0b0b", x=0.02, ha="left")
    fig.tight_layout()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160)


def main(argv=None):
    ap = argparse.ArgumentParser(description="수명 역산 1차 모델 — prep 소거 시간 → 누적 P/E 구간")
    ap.add_argument("logs", nargs="*", help="개봉 prep 세션 로그 (여러 개면 같은 칩의 반복 prep)")
    ap.add_argument("--loco", action="store_true", help="모의 블라인드 — 교정 칩을 하나씩 빼고 맞힌다")
    ap.add_argument("--scale", choices=("ms", "ratio"), default="ratio", help="소거 시간 눈금 (기본 ratio — 교정 4칩 때 LOCO 36/46 대 19/46 으로 확정)")
    ap.add_argument("--rate-range", type=float, default=None, help=f"속도 배율 r 의 범위 R — 주면 두 무리에 같이 쓴다 (기본은 무리별 {rate_label(None)}). 1 이면 끔")
    ap.add_argument("--split-ms", type=float, default=40.0, help="빠른/느린 무리 경계, 신품 소거 ms (기본 40)")
    ap.add_argument("--curves", default=None, help="교정 표 glob (기본은 --model 의 교정 명단 CALIB)")
    ap.add_argument("--model", choices=tuple(MODELS), default=MODEL_VERSION, help=f"모델 버전 (기본 {MODEL_VERSION}) — v3.2 는 이전 모델 그대로")
    ap.add_argument("--rho-sector", type=float, default=None, help="v4: 같은 prep 안 섹터 간 상관 ρ_s (기본은 RHO 등록값)")
    ap.add_argument("--rho-prep", type=float, default=None, help="v4: 같은 섹터 prep 간 상관 ρ_p (기본은 RHO 등록값)")
    ap.add_argument("--rho-chip", type=float, default=None, help="v4: 칩 효과의 몫 ρ_chip (기본은 RHO 등록값)")
    ap.add_argument("--rho", action="store_true", help="v4 측정: 교정 칩 A 행(연속 사이클 --prep-k 개 × 7섹터 표)과, 주면 prep 로그들에서 ρ_s · ρ_p 를, "
                    "칩을 하나씩 빼고 나머지 정렬 혼합과 비교한 잔차에서 ρ_chip 을 재서 찍는다")
    ap.add_argument("--loco-obs", choices=("p50", "single", "rows"), default="p50",
                    help="모의 블라인드 관측 — p50(v3 등록 방식) · single(섹터당 사이클 --prep-k 개의 중앙값) · rows(A 행 --prep-k 개 그대로, v4 등록 방식)")
    ap.add_argument("--prep-k", type=int, default=3, help="single · rows 관측의 prep 수(사이클 수) · --rho 의 표 행 수 (기본 3)")
    ap.add_argument("--seed", type=int, default=0, help="부속 연구: 난수 seed (기본 0)")
    ap.add_argument("--reps", type=int, default=20, help="부속 연구: single 관측 반복 횟수 (기본 20)")
    ap.add_argument("--dx", type=int, choices=(0, 1000, 2000, 3000, 5000, 10000), default=0, help="부속 연구: 두 번째 dose Δx (기본 0 = 등록된 방식)")
    ap.add_argument("--study", action="store_true", help="부속 연구: 모의 블라인드를 무리·x 구간별 요약표로 (옵션을 안 켜도 요약만 낸다)")
    ap.add_argument("--rate-rule", action="store_true", help="교정 표의 무리 안 모든 쌍에서 R 을 규칙대로 계산해 찍는다")
    ap.add_argument("--synthetic", type=int, metavar="N", help="합성 복원 — 가정대로 만든 가짜 칩 N 개로 포함률을 잰다 (prep 1·5회, 수정 전후, 교정 포함·제외)")
    ap.add_argument("--prep-indep", action="store_true", help="시험용: 따로 돌린 prep 을 독립 관측으로 친다 (기본은 prep 전부를 관측 하나로 — 처음 보는 칩에서 과신하지 않는다)")
    ap.add_argument("--plot", metavar="경로", help="--synthetic 결과 그림 (PNG)")
    ap.add_argument("--width-ps", type=float, default=None, help="v5: 25MHz 폭(BER 1e-2, ps) — 로그에 스윕 분석 줄이 없을 때 (기본은 로그의 width@1e-2)")
    ap.add_argument("--out", metavar="경로", help="추정 결과를 파일로도 쓴다 — 머리말에 git_rev · 인자 · 입력 로그 sha256 · 교정 표 (블라인드 기록용)")
    args = ap.parse_args(argv)

    model = args.model
    if args.dx and MODELS[model].get("family"):              # Δx 연구는 무리별 R 상수(RATE_RANGE)를 쓰는데 JV 띠의 값이 없다
        ap.error(f"--dx 부속 연구는 {model}(계열 판별)에서 돌리지 않는다 — v4.x 로")
    curve_src = calib_paths(model) if args.curves is None else args.curves
    curves, fresh = load_curves(curve_src), load_fresh()
    split = args.split_ms * 1000
    rho = {"sector": RHO["sector"] if args.rho_sector is None else args.rho_sector,
           "prep": RHO["prep"] if args.rho_prep is None else args.rho_prep,
           "chip": RHO["chip"] if args.rho_chip is None else args.rho_chip}

    if args.rate_rule:
        R, sigma, pairs = rate_rule(curves, fresh, split, model)
        print(f"R 규칙 · {calib_label(curves)} · 경계 {args.split_ms:g}ms")
        for a, b, r, rmse, n in pairs:
            print(f"  {a} 대 {b}: r {r:.3f} (|ln r| {abs(math.log(r)):.3f}) · 맞춤 rmse {rmse:.3f} · {n}점")
        print(f"  개체 표준편차 σ {sigma:.3f} → R = exp(√2·1.96·σ) = {R:.2f}  (v1-v2 규칙 · 정렬 전)")
        by_group = {g: chip_speeds(curves, fresh, [c for c in curves if chip_group(c, fresh, split, model) == g])
                    for g in sorted({chip_group(c, fresh, split, model) for c in curves})}
        for g, sp in by_group.items():
            R4, s4, M = rate_from_speeds(by_group, g)
            print(f"  v4 {g}: 칩 속도 r̂ " + " · ".join(f"{c} {math.exp(v):.3f}" for c, v in sorted(sp.items()))
                  + f" → σ_r {s4:.3f} · M {M} · R = exp(1.96·σ_r·√(1+1/M)) = {R4:.2f}")
        return

    if args.rho:
        arows, missing = load_arows(sorted(curves))
        for chip, why in missing:
            print(f"  {chip}: A 행 없음 — {why}")
        import random
        print(f"ρ 측정 · 표 = 연속 사이클 {args.prep_k}개 × 7섹터 · 구간당 20개 · seed {args.seed}")
        print("| 칩 | 표 수 | ρ_s 중앙값 (p10-p90) | ρ_p 중앙값 (p10-p90) |\n|---|---|---|---|")
        all_s, all_p = [], []
        for chip in sorted(arows):
            comps = [variance_components(t) for t in arows[chip].prep_tables(args.prep_k, 20, random.Random(f"{args.seed}:{chip}"))]
            if not comps:
                continue
            rs, rp = [c[0] for c in comps], [c[1] for c in comps]
            all_s += rs
            all_p += rp
            print(f"| {chip} | {len(comps)} | {statistics.median(rs):.2f} ({_q(rs, 0.1):.2f}-{_q(rs, 0.9):.2f}) | "
                  f"{statistics.median(rp):.2f} ({_q(rp, 0.1):.2f}-{_q(rp, 0.9):.2f}) |")
        if all_s:
            print(f"| 전체 | {len(all_s)} | {statistics.median(all_s):.2f} ({_q(all_s, 0.1):.2f}-{_q(all_s, 0.9):.2f}) | "
                  f"{statistics.median(all_p):.2f} ({_q(all_p, 0.1):.2f}-{_q(all_p, 0.9):.2f}) |")
        if args.logs:
            erase, _ = parse_prep_logs(args.logs)
            rs, rp = rho_from_preps(erase, len(args.logs))
            print(f"prep 로그 {len(args.logs)}개 (표 하나): ρ_s {rs:.2f} · ρ_p {rp:.2f} — 마모 루프의 값과 비슷한지 본다")
        tables = chip_effect_tables(curves, fresh, arows, split, args.scale, args.prep_k, random.Random(f"{args.seed}:chip"), model)
        if tables:
            print(f"ρ_chip 측정 · 칩을 하나씩 빼고 나머지 정렬 혼합과 비교한 A 행 잔차(로그 · 7섹터) · 구간당 {args.prep_k}줄 · 눈금 {args.scale}")
            print("| 무리 | 표 수 | ρ_chip | 칩별 잔차 평균 (7섹터 평균의 중앙값) |\n|---|---|---|---|")
            for g, name in [(g, GROUP_NAMES[g]) for g in sorted({chip_group(c, fresh, split, model) for c, _ in tables})] + [(None, "전체")]:
                sub = [(c, t) for c, t in tables if g is None or chip_group(c, fresh, split, model) == g]
                if len(sub) < 2:
                    continue
                by = defaultdict(list)
                for c, t in sub:
                    by[c].append(statistics.fmean(t))
                print(f"| {name} | {len(sub)} | {icc_oneway([t for _, t in sub]):.2f} | "
                      + " · ".join(f"{c} {statistics.median(v):+.3f}" for c, v in sorted(by.items())) + " |")
        return

    if args.synthetic:
        results = []
        for title, loo in (("교정에 정체 칩 포함", False), ("정체 칩을 교정에서 뺌", True)):
            series = {}
            for label, k, fix in (("기본 · prep 5회", 5, False), ("기본 · prep 1회", 1, False), ("prep 독립 · prep 5회", 5, True)):
                if fix and MODELS[model]["evidence"] == "neff":
                    continue                                  # v4 는 n_eff 하나 — 독립/비독립 비교가 없다
                series[label] = synthetic(curves, fresh, args.scale, split, args.rate_range, k, args.synthetic, args.seed, loo, fix, model, rho)
            results.append((title, series))
        lv = SYN_LEVELS
        print(f"합성 복원 · {model} · 눈금 {args.scale} · R {rate_label(args.rate_range, model)} · N {args.synthetic} · seed {args.seed} · {calib_label(curves)}")
        print("| 조건 | " + " | ".join(f"{int(v * 100)}%" for v in lv) + " |\n|---|" + "---|" * len(lv))
        for title, series in results:
            for label, cov in series.items():
                print(f"| {title} · {label} | " + " | ".join(f"{cov[v] * 100:.0f}" for v in lv) + " |")
        if args.plot:
            plot_synthetic(results, args.plot)
        return

    if args.loco and (args.study or args.loco_obs != "p50" or args.dx):
        arows = None
        if args.loco_obs != "p50" or args.dx:
            arows, missing = load_arows(sorted(curves))
            for chip, why in missing:
                print(f"  {chip}: A 행 없음 — {why}")
            if args.dx:
                arows = {c: ARows.load(c) for c in sorted(curves)}   # Δx 는 전 칩이 있어야 한다
        label = f"{args.loco_obs}" + (f" k={args.prep_k}" if args.loco_obs != "p50" else "") + f" · Δx {args.dx:,}"
        rows, skipped = loco_study(curves, fresh, args.scale, split, args.rate_range, args.loco_obs, args.prep_k,
                                   args.seed, args.reps, args.dx, arows, model=model, rho=rho)
        print(f"모의 블라인드 · {model} · 눈금 {args.scale} · R {rate_label(args.rate_range, model)} · 관측 {label}"
              + (f" · seed {args.seed} · 반복 {args.reps}" if args.loco_obs != "p50" else ""))
        print_study(rows, skipped, label)
        if args.dx:
            print(f"창 기울기 ≤ 0 인 1k 구간 (Δx {args.dx:,}, 0-100k):")
            for chip, grp, neg, n in step_slope_counts(arows, fresh, split, args.dx, model):
                print(f"  {chip} ({grp}) {neg}/{n}")
            fast = [r for r in rows if r["group"] == "fast" and r["rep"] == 0]
            print(f"  빠른 무리 LOCO 점의 관측 기울기 ≤ 0: {sum(r['slope'] <= 0 for r in fast)}/{len(fast)}")
        return

    if args.loco:
        rows = loco(curves, fresh, args.scale, split, rate_range=args.rate_range, model=model, rho=rho)
        if not rows:
            raise SystemExit("같은 무리에 칩이 둘 이상 있어야 모의 블라인드가 된다")
        print(f"모의 블라인드 · {model} · 눈금 {args.scale} · 속도 배율 R {rate_label(args.rate_range, model)} · 경계 {args.split_ms:g}ms · {calib_label(curves)}")
        print("| 칩 | 정답 | 중앙값 | 68% | 95% | 정답∈68 | 정답∈95 |\n|---|---|---|---|---|---|---|")
        for chip, cyc, mp, h68, h95, i68, i95 in rows:
            print(f"| {chip} | {cyc:,} | {mp[0]:,}-{mp[1]:,} | {fmt_ranges(h68)} | {fmt_ranges(h95)} | "
                  f"{'O' if i68 else 'X'} | {'O' if i95 else 'X'} |")
        w68 = [sum(z - a + 1 for a, z in h68) for *_, h68, _, _, _ in rows]
        h68n, h95n = sum(r[5] for r in rows), sum(r[6] for r in rows)
        print(f"정답∈68 {h68n}/{len(rows)} · 정답∈95 {h95n}/{len(rows)} · 68% 폭 중앙값 {statistics.median(w68):,.0f} 사이클")
        print("합격 띠 (2σ): " + band_verdict(h68n, len(rows), 0.68) + " · " + band_verdict(h95n, len(rows), 0.95))
        return

    if not args.logs:
        ap.error("prep 세션 로그를 주거나 --loco")
    why = refusal_reason(args.logs, model, args.width_ps, split)
    if why:
        raise SystemExit(why)
    erase, program = parse_prep_logs(args.logs)
    ref, worn = observation(erase)
    runs = sum(1 for p in args.logs if PREP_ERASE.search(Path(p).read_text(encoding="utf-8", errors="replace")))
    uids = {m for p in args.logs for m in PREP_UID.findall(Path(p).read_text(encoding="utf-8", errors="replace"))}
    gen = MODELS[model].get("gen_split", False)
    uid = next(iter(uids)) if len(uids) == 1 else None
    fam = None
    if MODELS[model].get("family"):                          # v5 — 폭으로 계열, UID · 프로그램은 교차 확인 ([D52-26] · [D52-27])
        fam = classify_family(args.width_ps if args.width_ps is not None else log_width(args.logs), uid, program_ms(program))
    if gen and ref >= split and len(uids) != 1 and (fam is None or fam["family"] == "fv"):
        raise SystemExit(f"{model} 의 느린 무리는 UID 로 노화형 띠(완만 · 가파른)를 고른다 — 로그의 UID 가 {len(uids)}개다 (한 칩의 prep 로그만 준다)")
    r = invert(ref, worn, curves, fresh, args.scale, split, args.rate_range, runs, args.prep_indep, model, rho, uid=uid,
               family=fam["family"] if fam else None)
    v4 = MODELS[model]["evidence"] == "neff"
    used = f"{calib_label(r['chips'])}" if gen else f"교정 {r['chips']}"     # v4.3 이하는 기록 형식 그대로
    out = [f"입력 A  기준(32-127) 소거 중앙값 {ref / 1000:.1f}ms → {r['group']} 무리 ({used}) · 눈금 {args.scale} · R "
           + (f"{r['rate_range']:.2f} (σ_r {r['sigma_r']:.3f})" if v4 else f"{r['rate_range']:g}"),
           f"입력 B  마모 섹터 소거 {len(worn)}개 (prep {runs}회{' · 독립' if args.prep_indep else ''}"
           + (f" · ρ_s {rho['sector']:g} · ρ_p {rho['prep']:g} · ρ_chip {rho['chip']:g} · n_eff {r['evidence']:.2f}" if v4 else "") + "): "
           + ", ".join(f"{v / 1000:.1f}" for v in worn) + " ms",
           f"답      " + (f"평균 {r['mean'][0]:,}-{r['mean'][1]:,} · " if 'mean' in r else "") + f"중앙값 {r['median'][0]:,}-{r['median'][1]:,} · MAP {r['map'][0]:,}-{r['map'][1]:,} · 68% {fmt_ranges(r['hpd68'])} · 95% {fmt_ranges(r['hpd95'])}"]
    if r["outside_at_map"]:
        out.append(f"주의    곡선 최우 지점(r 없이) 밴드 밖 관측 {r['outside_at_map']}/{r['n_obs']}" +
                   (" — 전부 밖: 교정 범위 밖이거나 무리 선택이 틀렸다" if r["outside_at_map"] == r["n_obs"] else ""))
    if fam:
        out.insert(0, family_line(fam))
        if fam["mismatch"]:
            out.insert(1, mismatch_line(fam))
    if "bands" in r:                                         # 노화형 경계 사이 — 화면에는 안 띄우고 기록에만 ([D52-21])
        why_gap = "UID 가 노화형 경계 사이" if uid and uid.startswith(FV_UID_PREFIX) else "UID 가 FV(D1) 가 아니라 노화형을 못 읽음"
        out.append(f"띠      {why_gap} — " + " · ".join(f"{GROUP_NAMES[g]} R {v:.2f}" for g, v in r["bands"].items()) + " 사후 반반")
    print("\n".join(screen(uids, erase, runs, ref, worn, r, r["rate_range"], split, fam)))
    if args.out:                                             # 기록은 화면이 아니라 위의 줄들 — 블라인드 기록의 형식을 바꾸지 않는다
        write_record(args.out, argv, args.logs, curve_src, out, model)
        print(f"기록 → {args.out}")


def write_record(path, argv, logs, curves_glob, out, model=MODEL_VERSION):
    """추정 결과 + 재현에 필요한 것(코드 · 인자 · 입력 · 교정 표)을 한 파일에. 블라인드에서 결과 커밋이 곧 기록이다."""
    import datetime, hashlib, subprocess, sys
    def git(*a):
        return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True).stdout.strip()
    dirty = git("status", "--porcelain", "--", "host/analysis/wear_inverse.py")
    head = [f"# 생성   {datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}",
            f"# 모델   {model}",
            f"# 코드   git_rev {git('rev-parse', '--short', 'HEAD')}" + (" (wear_inverse.py 커밋 안 된 수정 있음)" if dirty else ""),
            "# 인자   " + " ".join(sys.argv[1:] if argv is None else argv),
            "# 입력"]
    head += [f"#   {hashlib.sha256(Path(p).read_bytes()).hexdigest()}  {p}" for p in logs]
    paths = curve_paths(curves_glob)
    head += [f"# 교정 표 {len(paths)}장"] + [f"#   {Path(c).resolve().relative_to(REPO)}" for c in paths]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("\n".join(head + [""] + out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
