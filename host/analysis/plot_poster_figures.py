# plot_poster_figures.py — 졸업 포스터(2026-12-07) 그림 둘 (docs/results/reports/포스터_초안_2026-12.md §3)
#
# 사용: uv run python host/analysis/plot_poster_figures.py [-o build/poster]   → 승격: docs/results/plots/ 로 복사 (PNG · SVG)
#
# 그림 A poster_two_indicators_2026-12.{png,svg} — 위 = v5 교정 17칩의 소거 시간 ÷ 신품(1k 구간, 섹터 0-6 p50 중앙값),
#        아래 = 같은 칩들의 25MHz 욕조 폭 변화(첫 마모 체크포인트 대비 — 대개 100, chip14 는 1000 · ps). 색 = v5 의 무리 · 노화형 띠
# 그림 B poster_width_family_2026-12.{png,svg} — 명령 판정한 30칩의 신품 25MHz 폭(집계표), 줄 = IC 마킹(FV · JV), 색 · 모양 = 데이터시트 명령 판별
#        (FV · JV · 미상), 세로선 = v5 계열 경계 39,112ps. 경계를 넘은 JV 마킹 칩에 번호. chip12(마킹 지워짐) 제외
# 색은 dataviz 기본 범주 팔레트 1-4번(검증: 인접 CVD ΔE 11.8 · 3색 전쌍 통과), 대비 3:1 미만 색은 직접 라벨로 보완

import argparse
import csv
import glob
import json
import statistics as st
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                              # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import family_indicators as fi                              # noqa: E402
import wear_inverse as wi                                   # noqa: E402

REPO = Path(__file__).resolve().parents[2]
WEAR = REPO / "docs" / "results" / "data" / "wear"
FAMILY = REPO / "data" / "family"

plt.rcParams["font.family"] = "Noto Sans CJK KR"
plt.rcParams["svg.fonttype"] = "none"                    # SVG 의 글자를 도형이 아니라 텍스트로 — 포스터 도구에서 문구를 고칠 수 있게
INK, INK2, MUTED, GRID = "#191919", "#666666", "#9c9c9c", "#e6e6e6"
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
BANDS = (("fast", "빠른 FV", BLUE), ("slow_old", "느린 FV · 완만 노화형", ORANGE),
         ("slow_new", "느린 FV · 가파른 노화형", AQUA), ("jv_fast", "빠른 JV", YELLOW))
VERDICT = {"fv": (ORANGE, "s", "FV"), "jv": (BLUE, "o", "JV"), "third": (AQUA, "D", "미상")}   # 그림 B 색 · 모양 = 명령 판별
LABEL_OFF = {"chip31": (-46, -16), "chip30": (-62, 30), "chip36": (-6, 22), "chip38": (6, 20), "chip37": (10, -18)}   # 그림 B 라벨 자리 (점 대비 pt)
REPRO_3SIGMA = 42
A_SIZE = (8.5, 4.82)                                         # 포스터 실험 결과 ① 칸(15.03 × 8.54 in)을 1.77배로 채운다 — 그림 B · C 와 같은 배율
C_SIZE = (8.38, 3.07)                                        # 이론 ③ 그림 2 칸(14.83 × 5.44 in)
C_SWEEP = "sweep_chip32_DF603D0357252F26_20261206T050254Z.csv"   # 그림 C — chip32 12/6 신품 newchip 25MHz 스윕 (실측)                                            # 폭 측정 재현성 3σ (ps) — project_context §3.3


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=INK2, labelsize=10)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def save(fig, out, name):
    """PNG(600 dpi — A0 포스터 칸에 1.77배로 놓여도 300 dpi 이상) · SVG(텍스트 유지) 둘 다."""
    fig.savefig(out / f"{name}.png", dpi=600)
    fig.savefig(out / f"{name}.svg")


def endurance(chip):
    pat = "wear_pilot_chip01_*.csv" if chip == "chip01" else f"wear_endurance_{chip}_*.csv"
    path = sorted(WEAR.glob(pat))[0]
    out = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if r["width_1e2_ps"] and r["mhz"] == "25":
            out.setdefault(int(r["cycle"]), float(r["width_1e2_ps"]))     # 같은 cycle 이 여럿이면 마모 체크포인트(첫 행)
    if chip == "chip07":                                                # 약 50k 뒤 계측 사건(USB 접촉) — 폭 기준이 바뀜, 수치 문서 §2
        out = {k: v for k, v in out.items() if k <= 50_000}
    return out


def fig_a(out):
    fresh, curves = wi.load_fresh(), wi.load_curves(wi.calib_paths("v5"))
    group = {c: wi.chip_group(c, fresh, 40_000, "v5") for c in curves}
    fig, (top, bot) = plt.subplots(2, 1, figsize=A_SIZE, sharex=True, gridspec_kw={"height_ratios": [3, 2], "hspace": 0.3})
    for key, name, color in BANDS:
        members = sorted(k for k in curves if group[k] == key)
        top.plot([], [], color=color, lw=2.4, label=f"{name} ({len(members)}개)")      # 범례 견본 — 선 굵기만 키운다
        for c in members:
            bins = sorted(b for b in curves[c] if b <= 99_001)
            x = [(b + 499.5) / 1000 for b in bins]
            y = [st.median(cell.p50 for cell in curves[c][b].values()) / fresh[c] for b in bins]
            top.plot(x, y, color=color, lw=1.6, alpha=0.9, solid_capstyle="round")
            w = endurance(c)
            cyc = sorted(k for k in w if 100 <= k <= 100_000)
            bot.plot([k / 1000 for k in cyc], [w[k] - w[cyc[0]] for k in cyc], color=color, lw=1.6, alpha=0.9,
                     marker="o", ms=3.5, solid_capstyle="round")
    style(top)
    style(bot)
    top.set_ylabel("신품 대비 소거 시간 (배)", color=INK2, fontsize=11)
    top.set_ylim(0.9, 4.2)
    top.set_title("마모 횟수에 따른 소거 시간 변화", color=INK, fontsize=13, loc="left", fontweight="bold")
    bot.axhspan(-REPRO_3SIGMA, REPRO_3SIGMA, color="#f0f0f0", zorder=0)
    bot.axhline(0, color=MUTED, lw=1)
    bot.text(1, REPRO_3SIGMA + 2, f"측정 재현성 ±{REPRO_3SIGMA} ps (3σ)", color=INK2, fontsize=9.5, va="bottom")
    bot.set_ylim(-100, 100)
    bot.set_ylabel("폭 변화 (ps)", color=INK2, fontsize=11)
    bot.set_xlabel("누적 P/E 사이클 (천 회)", color=INK2, fontsize=11)
    bot.set_title("마모 횟수에 따른 유효 윈도우 폭 변화", color=INK, fontsize=13, loc="left", fontweight="bold")
    bot.set_xlim(0, 100)
    top.legend(loc="upper left", frameon=False, fontsize=9.5, labelcolor=INK, handlelength=1.6, labelspacing=0.4)
    fig.subplots_adjust(left=0.085, right=0.985, top=0.94, bottom=0.11)
    save(fig, out, "poster_two_indicators_2026-12")
    plt.close(fig)


def probes():
    """data/family 의 명령 판정 — 칩마다 마지막 유효 실행(JEDEC EF 40 17 · 끝까지). 형 = JV(SR3 60) · FV(SFDP 가 FV 기준과 같음) · 제3."""
    best = {}
    for f in sorted(FAMILY.glob("*.json")):
        d = json.load(open(f))
        if d.get("done") and d.get("pre", {}).get("jedec") == "EF 40 17":
            best[f.name.split("_")[1]] = d
    fv_sfdp = best["chip01"]["sfdp"]
    kind = {}
    for c, d in best.items():
        if d["sr3"][0] == "60":
            kind[c] = "jv"
        else:
            kind[c] = "fv" if d["sfdp"] == fv_sfdp else "third"
    return kind


def fig_b(out):
    kind, width, mk = probes(), wi.load_widths(), fi.markings()
    rows = (("FV 마킹", 1.0), ("JV 마킹", 0.0))
    fig, ax = plt.subplots(figsize=(8, 3.6))
    for c in sorted(k for k in kind if k in mk):                 # 마킹이 지워진 chip12 는 줄이 없어 뺀다
        part = mk[c][0]
        y0 = dict(rows)["JV 마킹" if "JV" in part else "FV 마킹"]
        jitter = (int(c[4:]) % 5 - 2) * 0.06
        color, m = VERDICT[kind[c]][:2]
        ax.scatter(width[c], y0 + jitter, s=70, color=color, marker=m, edgecolor="white", lw=1.2, zorder=3)
        if "JV" in part and width[c] > wi.FAMILY_WIDTH_PS:
            dx, dy = LABEL_OFF.get(c, (8, -4))
            ax.annotate(f"chip{c[4:]}", (width[c], y0 + jitter), xytext=(dx, dy), textcoords="offset points",
                        fontsize=9, color=INK, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.axvline(wi.FAMILY_WIDTH_PS, color=INK, lw=1.2, ls=(0, (4, 3)))
    ax.text(wi.FAMILY_WIDTH_PS, 1.42, f"JV ←  경계 {wi.FAMILY_WIDTH_PS:,} ps  → FV", ha="center", color=INK, fontsize=10,
            bbox=dict(facecolor="white", edgecolor="none", pad=2))
    style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_yticks([y for _, y in rows], [n for n, _ in rows], fontsize=11, color=INK)
    ax.set_ylim(-0.4, 1.55)
    ax.set_xlim(38_600, 39_900)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlabel("신품 유효 윈도우 폭 (25 MHz, ps)", color=INK2, fontsize=11)
    ax.set_title("마킹별 신품 유효 윈도우 폭", color=INK, fontsize=13, loc="left", fontweight="bold")
    marks = [plt.Line2D([], [], ls="", marker=m, ms=7, color=col, label=lab) for col, m, lab in VERDICT.values()]
    ax.legend(handles=marks, loc="upper left", bbox_to_anchor=(0.0, 0.97), ncol=1, frameon=False, fontsize=7,
              labelcolor=INK, handletextpad=0.3, labelspacing=0.3, markerscale=0.65, title="고유 명령어로 판별한 다이",
              title_fontsize=7, alignment="left")
    fig.text(0.01, 0.01, "IC 표면 마킹(세로축)과 고유 명령어로 판별한 실제 다이(색)를 신품 유효 윈도우 폭(가로축) 위에 겹친 것 — W25Q64 29칩",
             color=INK2, fontsize=8.5)
    fig.subplots_adjust(left=0.12, right=0.97, top=0.9, bottom=0.2)
    save(fig, out, "poster_width_family_2026-12")
    plt.close(fig)
    return kind, width, mk


def fig_c(out):
    """그림 C(포스터 그림 2) — 실측 BER 욕조곡선, 끊긴 축: 가운데 바닥(BER 0)은 잘라 내고 양쪽 벽을 ±250ps 로 키운다.
    chip32 신품 25MHz 스윕. 위상 원점은 임의라 bathtub_analysis 와 같이 저 BER 구간을 가운데로 돌리고, 가장자리(BER 1e-2)도 그 함수 그대로."""
    import numpy as np
    from matplotlib.patches import ConnectionPatch
    import bathtub_analysis as ba
    path = REPO / "data" / C_SWEEP
    phis, n, b, errs, rwe, sq, meta = ba.load_sweep(path)
    roll, rolled = ba.circular_recenter(errs / (n * b), [errs] + ([sq] if sq is not None else []))
    errs = rolled[0]
    if sq is not None:
        sq = rolled[1]
    res, ber, center, fits = ba.analyze(phis, n, b, errs, sq)
    left, right = res["_edges_adopted"]
    floor = 1 / (n * b) / 2                                    # 0 인 점은 측정 하한 아래 — 로그 축 바닥에 그린다
    span = 250
    fig, (a1, a2) = plt.subplots(1, 2, figsize=C_SIZE, sharey=True, gridspec_kw={"wspace": 0.12})
    for ax, mid in ((a1, left), (a2, right)):
        m = (phis > mid - span - 20) & (phis < mid + span + 20)
        ax.plot(phis[m], np.maximum(ber[m], floor), color=INK, lw=1.6, marker="o", ms=2.6)
        ax.axhline(1e-2, color=MUTED, lw=1, ls=(0, (4, 3)))
        ax.set_xlim(mid - span, mid + span)
        style(ax)
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
        ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(200))
    a2.spines["left"].set_visible(False)
    a2.tick_params(axis="y", length=0)
    a1.set_yscale("log")
    a1.set_ylim(floor / 1.6, 0.8)
    a1.set_yticks([floor, 1e-4, 1e-2, 0.5], ["0", r"$10^{-4}$", r"$10^{-2}$", "0.5"])
    a1.minorticks_off()
    a2.minorticks_off()
    for ax, x in ((a1, 1), (a2, 0)):                          # 끊긴 축 표시
        ax.text(x, -0.02, "//", transform=ax.transAxes, ha="center", va="top", color=INK2, fontsize=11)
    a1.text(left - span + 15, 1.4e-2, r"기준선 BER $10^{-2}$", color=INK2, fontsize=9, va="bottom")
    a1.text(left + 60, 3e-4, "왼쪽 벽", color=INK2, fontsize=9.5)
    a2.text(right - 60, 3e-4, "오른쪽 벽", color=INK2, fontsize=9.5, ha="right")
    fig.add_artist(ConnectionPatch((left, 1e-2), (right, 1e-2), "data", "data", axesA=a1, axesB=a2,
                                   arrowstyle="<->", color=BLUE, lw=1.6, mutation_scale=14))
    fig.text(0.535, 0.62, f"유효 윈도우 폭 {right - left:,.0f} ps", ha="center", color=INK, fontsize=10.5,
             bbox=dict(facecolor="white", edgecolor="none", pad=2))
    a1.set_ylabel("비트 오류율 (BER)", color=INK2, fontsize=10)
    fig.supxlabel("읽기 샘플링 시점 (ps · 25 MHz 한 비트 = 40,000 ps)", color=INK2, fontsize=10, y=0.02)
    fig.subplots_adjust(left=0.1, right=0.985, top=0.96, bottom=0.2)
    save(fig, out, "poster_bathtub_chip32_2026-12")
    plt.close(fig)
    return right - left


def main():
    ap = argparse.ArgumentParser(description="졸업 포스터 그림 A · B")
    ap.add_argument("-o", "--out", default=str(REPO / "build" / "poster"))
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)
    fig_a(out)
    kind, width, mk = fig_b(out)
    print(f"그림 C 유효 윈도우 폭 {fig_c(out):,.1f} ps")
    for c in sorted(kind, key=lambda k: width[k]):
        print(f"{c} {mk.get(c, ('?', '?'))[0]:<12} {kind[c]:<5} {width[c]:,.1f}")
    print(f"→ {out}")


if __name__ == "__main__":
    main()
