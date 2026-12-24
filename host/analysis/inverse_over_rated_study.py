# inverse_over_rated_study.py — FV 칩이 정격 100k 를 넘었을 확률 P(x > 100k) 을 낼 수 있는가 (칩을 하나씩 빼고 채점)
#
# 사용: uv run python host/analysis/inverse_over_rated_study.py [--reps 20] [--out build/inverse/over_rated/study.md]
#
# 모델: v4.4 (v5 의 FV 경로와 같다) 그대로, x 의 지지만 1-200k · 평평한 사전으로 넓힌다. 점수 P = 사후에서 x > 100k 의 몫.
# 관측: 등록 LOCO 와 같다 — A 행 rows P5 × reps, seed 「0:<칩>:<x>」, 그 칩을 뺀 교정
# 정답 지점: 50k - 200k 10k 간격 (+ 1k · 10k · 30k 는 참고). 100k 까지만 닳은 칩은 100k 까지
#
# 채점 기준 (2026-12-24, 결과를 보기 전에 고정. 단 교정 곡선의 1k 중앙값과 10/20 지지 200k 시험 — 정답 ≤ 100k — 은 이미 봤다):
#   판정 띠: 빠른 무리 · 느린 완만 노화형 — 띠마다 따로 채점하고 둘 다 통과해야 합격. 비율은 칩별로 낸 뒤 칩 평균(칩이 표본이다)
#   느린 가파른 노화형은 판정 밖: 100k 너머 곡선이 chip21 하나라 그 칩을 빼면 교정에 정격 너머가 없다 — 참고로만 찍는다
#   C1 오경보: 정답 50-80k 에서 P ≥ 0.5 인 비율 ≤ 10%   (낮은 x 는 쉬워서 비율을 희석하므로 넣지 않는다)
#   C2 검출:   정답 120-200k 에서 P ≥ 0.5 인 비율 ≥ 70%
#   C3 확률의 질: 같은 두 구간의 Brier(두 구간 같은 무게) ≤ 0.16 (늘 0.5 라고 답하면 0.25)
#   90-110k 는 경계라 채점하지 않고 보여만 준다. 결과를 본 뒤 문턱 0.5 · 사전 · ρ · R · 교정 명단을 손대지 않는다
#   모두 합격 → 「정격 초과 확률」 을 붙일 후보 · C1 만 합격 → 「넘었다」 는 답만 믿을 수 있음 · C1 불합격 → 쓰지 않는다

import argparse
import random
import statistics as st
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wear_inverse as wi  # noqa: E402

MODEL, SUPPORT, RATED, PREP_K = "v4.4", 200_000, 100_000, 5
POINTS = (1_000, 10_000, 30_000, *range(50_000, 200_001, 10_000))
JUDGED = ("fast", "slow_old")
NEG, POS = (50_000, 80_000), (120_000, 200_000)


def one_chip(args):
    chip, reps = args
    curves, fresh = wi.load_curves(wi.calib_paths(MODEL)), wi.load_fresh()
    rest = {c: v for c, v in curves.items() if c != chip}
    grp, ar, rows = wi.chip_group(chip, fresh, 40_000, MODEL), wi.ARows.load(chip), []
    for x in POINTS:
        b = x - 999
        if b not in curves[chip] or not ar.full_cycles(b):
            continue
        rng = random.Random(f"0:{chip}:{x}")
        for _ in range(reps):
            worn = ar.sample_rows(b, PREP_K, rng)
            r = wi.invert(fresh[chip], worn, rest, fresh, "ratio", 40_000, None, preps=PREP_K, model=MODEL,
                          support=SUPPORT, uid=wi.uid_of(chip))
            rows.append({"chip": chip, "group": grp, "x": x, "p": sum(p for q, p in r["post"].items() if q > RATED),
                         "ratio": st.median(worn) / fresh[chip]})
    return rows


def judge(rows):
    """띠 하나 → 칩 평균 (오경보, 검출, Brier)."""
    def per_chip(span, f):
        by = {}
        for r in rows:
            if span[0] <= r["x"] <= span[1]:
                by.setdefault(r["chip"], []).append(f(r))
        return {c: st.fmean(v) for c, v in by.items()}
    fa, hit = per_chip(NEG, lambda r: r["p"] >= 0.5), per_chip(POS, lambda r: r["p"] >= 0.5)
    brier = (st.fmean(per_chip(NEG, lambda r: r["p"] ** 2).values()) + st.fmean(per_chip(POS, lambda r: (1 - r["p"]) ** 2).values())) / 2
    return fa, hit, brier


def render(rows):
    out = []
    for g in sorted({r["group"] for r in rows}):
        sub = [r for r in rows if r["group"] == g]
        chips = sorted({r["chip"] for r in sub})
        out += [f"\n## {wi.GROUP_NAMES[g]}{'' if g in JUDGED else ' (판정 밖 — 참고)'}", "",
                "| 정답 x | " + " | ".join(f"{c} P 중앙값 (P≥0.5)" for c in chips) + " |", "|---|" + "---|" * len(chips)]
        for x in POINTS:
            cells = []
            for c in chips:
                v = [r["p"] for r in sub if r["chip"] == c and r["x"] == x]
                cells.append(f"{st.median(v):.2f} ({st.fmean(p >= 0.5 for p in v):.0%})" if v else "—")
            out.append(f"| {x:,} | " + " | ".join(cells) + " |")
        if g in JUDGED:
            fa, hit, br = judge(sub)
            a, h = st.fmean(fa.values()), st.fmean(hit.values())
            fmt = lambda d: " · ".join(f"{c} {v:.0%}" for c, v in d.items())  # noqa: E731
            out += ["", f"- C1 오경보 {a:.1%} (≤ 10%) → {'합격' if a <= 0.10 else '불합격'} — {fmt(fa)}",
                    f"- C2 검출 {h:.1%} (≥ 70%) → {'합격' if h >= 0.70 else '불합격'} — {fmt(hit)}",
                    f"- C3 Brier {br:.3f} (≤ 0.16) → {'합격' if br <= 0.16 else '불합격'}"]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="FV 칩의 정격 100k 초과 확률 — 칩을 하나씩 빼고 채점")
    ap.add_argument("--reps", type=int, default=20)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    chips = sorted(wi.load_curves(wi.calib_paths(MODEL)))
    with ProcessPoolExecutor(8) as ex:
        rows = [r for part in ex.map(one_chip, [(c, a.reps) for c in chips]) for r in part]
    md = render(rows)
    print(md)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(md + "\n", encoding="utf-8")
        import csv
        with a.out.with_suffix(".csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    main()
