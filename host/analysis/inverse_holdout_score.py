# inverse_holdout_score.py — 교정에 없는 칩 하나를 고정한 모델로 채점 (표본 밖) — chip30 · v4.4(로그 52 [D52-24] · §24), JV chip10 · 14 를 FV 교정으로(§24)
#
# 사용: uv run python host/analysis/inverse_holdout_score.py chip30 --model v4.4
#       uv run python host/analysis/inverse_holdout_score.py chip10 --model v4.3        # v4.4 는 JV 를 거절하므로 같은 빠른 띠의 v4.3 경로로
#
# 방법 (등록 LOCO 와 같은 관측 — 결과 전 고정):
#   · 교정 = 그 모델의 명단(CALIB) 그대로. 칩이 명단에 있으면 멈춘다(표본 밖이 아니다)
#   · 정답 지점 = LOCO 의 12점(1k · 3k · 10k-100k). 관측 = 그 1k 구간 A 행에서 사이클 5개(rows P5) × 20회, seed 「0:<칩>:<x>」
#   · 지표 = 등록 LOCO 와 같은 study_metrics + 배율 오차 중앙값 exp|ln(추정/정답)| · 「2배 넘게 틀림」(추정/정답 > 2 또는 < 0.5) 비율.
#     합격 띠는 점 수 기준 2σ(band_verdict) — 12점이면 68% 5-11 · 95% 10-12
#   · 칩의 A 행 세션은 wear_inverse.A_SESSIONS 에 있어야 한다

import argparse
import math
import random
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wear_inverse as wi  # noqa: E402

SPLIT = 40_000
PREP_K = 5
REPS = 20


def score(chip, model):
    cal = wi.load_curves(wi.calib_paths(model))
    if chip in cal:
        raise SystemExit(f"{chip} 는 {model} 교정 명단에 있다 — 표본 밖 채점이 아니다")
    fresh = wi.load_fresh()
    ar = wi.ARows.load(chip)
    rows = []
    for cyc in wi.LOCO_CYCLES:
        b = (cyc - 1) // 1000 * 1000 + 1
        rng = random.Random(f"0:{chip}:{cyc}")
        for rep in range(REPS):
            worn = ar.sample_rows(b, PREP_K, rng)
            r = wi.invert(fresh[chip], worn, cal, fresh, "ratio", SPLIT, None, preps=PREP_K, model=model, rho=wi.RHO,
                          uid=wi.uid_of(chip), family=wi.model_family(chip, model))
            rows.append({"chip": chip, "group": r.get("group", "?"), "x": cyc, "rep": rep, "map": r["map"][0],
                         "med": r.get("point", r["median"])[0], "h68": r["hpd68"], "h95": r["hpd95"],
                         "in68": any(a <= cyc <= z for a, z in r["hpd68"]), "in95": any(a <= cyc <= z for a, z in r["hpd95"])})
    return cal, rows


def report(chip, model, cal, rows):
    m = wi.study_metrics(rows)
    ratio = [(r["med"] + 499.5) / r["x"] for r in rows]
    err = math.exp(st.median(abs(math.log(v)) for v in ratio))
    bad2 = sum(v > 2 or v < 0.5 for v in ratio) / len(ratio)
    print(f"{chip} · {model} · {wi.calib_label(cal)} · rows P{PREP_K} × {REPS} · seed 0")
    print(f"전체 {m['n_pts']}점: ∈68 {m['in68']:.1%} · ∈95 {m['in95']:.1%} · 68% 바깥 폭 중앙값 {m['outer']:,.0f} · "
          f"추정/정답 중앙값 {m['med_ratio']:.2f} · 오차 {err:.2f}배 · 2배 넘게 틀림 {bad2:.1%}")
    print("  " + " · ".join(wi.band_verdict(round(m[k] * m["n_pts"]), m["n_pts"], q) for k, q in (("in68", 0.68), ("in95", 0.95))))
    print("| 정답 x | ∈68 | ∈95 | 추정 중앙값 | 68% 구간 (가운데 반복) | 95% 구간 (가운데 반복) |")
    print("|---|---|---|---|---|---|")
    for cyc in wi.LOCO_CYCLES:
        sub = [r for r in rows if r["x"] == cyc]
        mid = sorted(sub, key=lambda r: r["med"])[len(sub) // 2]
        span = lambda h: f"{h[0][0]:,}-{h[-1][1]:,}"
        print(f"| {cyc:,} | {sum(r['in68'] for r in sub) / len(sub):.0%} | {sum(r['in95'] for r in sub) / len(sub):.0%} | "
              f"{st.median(r['med'] + 499.5 for r in sub):,.0f} | {span(mid['h68'])} | {span(mid['h95'])} |")


def main():
    ap = argparse.ArgumentParser(description="교정에 없는 칩 하나를 고정한 모델로 채점 (표본 밖)")
    ap.add_argument("chip")
    ap.add_argument("--model", default=wi.MODEL_VERSION, choices=sorted(wi.CALIB))
    a = ap.parse_args()
    cal, rows = score(a.chip, a.model)
    report(a.chip, a.model, cal, rows)


if __name__ == "__main__":
    main()
