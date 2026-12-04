# family_indicators.py — 신품 측정 지표로 FV · JV 를 가르는 규칙을 「마킹을 믿을 수 있는 칩」 으로만 세우고, 나머지 칩을 판정 (로그 56)
#
# 사용: uv run python host/analysis/family_indicators.py
#
# 왜: UID 앞바이트 · 폭 · 프로그램 시간이 계열을 가른다는 규칙은 마킹을 정답으로 놓고 찾은 것이라, 그 규칙으로 마킹을 의심하면 순환이다.
#     그래서 학습 · 시험을 **측정값을 보기 전에 마킹 정보만으로** 나눈다 (결과 전 고정, 2026-12-04):
#   · 학습 FV = FV 마킹 · 날짜 코드 ≤ 1752 (Winbond PCN Z200-PCN-DM201612-01-A — FV 마지막 출하 2017-12-15)
#   · 학습 JV = JV 마킹 · 날짜 코드 ≠ 2505 (의심 로트를 통째로 시험 쪽에)
#   · 시험 = 나머지 (2505 로트 전부 · 단종 뒤 날짜 FV · 마킹 모름)
#   규칙 = 학습 두 계열 범위의 가운데 문턱. 소거는 무리(40ms)마다 따로 — 겹치면 판별 지표로 쓰지 않는다.
#   z = 그 계열 학습 칩의 평균에서 표준편차 몇 개.
# 입력: 신품 집계표(폭 · 소거 · UID) · 등록부 마킹 · 칩별 첫 전 범위 prep 로그의 섹터 32-127 프로그램 중앙값(data/, 옛 로그엔 섹터별 값이 없다)

import csv
import glob
import os
import re
import statistics as st
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SURVEY = REPO / "docs" / "results" / "data" / "newchip_survey_2026-09.csv"
REGISTRY = REPO / "docs" / "chip_registry.md"
DATA = REPO / "data"
FV_LAST_SHIP = 1752
SUSPECT_LOT = "2505"
SPLIT_MS = 40.0
PROG = re.compile(r"#PREP PROGRAM (\d+) (\d+)\s*$")


def markings():
    text = REGISTRY.read_text(encoding="utf-8")
    return {m[1]: (m[2], m[3]) for m in re.finditer(r"^\| (chip\d+) \| `(25Q64\w+)`\s*\| `(\d{4})`", text, re.M)}


def program_ms(label, uid):
    for f in sorted(glob.glob(str(DATA / "**" / f"session_{label}_{uid}_*.log"), recursive=True), key=os.path.basename):
        p = {}
        for line in open(f, encoding="utf-8", errors="replace"):
            m = PROG.search(line.strip())
            if m:
                p.setdefault(int(m[1]), int(m[2]))
        if len(p) >= 128:
            return st.median(p[s] for s in range(32, 128)) / 1e3
    return None


def load():
    mk = markings()
    chips = {}
    for r in csv.DictReader(open(SURVEY, encoding="utf-8")):
        if not r["erase_us_median"]:
            continue
        part, date = mk.get(r["label"], ("?", "?"))
        chips[r["label"]] = dict(uid=r["uid"], pre=r["uid"][:2], w=float(r["width_1e2_ps"]),
                                 e=float(r["erase_us_median"]) / 1e3, p=program_ms(r["label"], r["uid"]), part=part, date=date)
    return chips


def split(chips):
    tr_fv = sorted(k for k, d in chips.items() if "FV" in d["part"] and d["date"] != "?" and int(d["date"]) <= FV_LAST_SHIP)
    tr_jv = sorted(k for k, d in chips.items() if "JV" in d["part"] and d["date"] != SUSPECT_LOT)
    test = sorted(k for k in chips if k not in tr_fv + tr_jv)
    return tr_fv, tr_jv, test


def stats(chips, ks, f):
    v = [chips[k][f] for k in ks if chips[k][f] is not None]
    return dict(lo=min(v), hi=max(v), mean=st.mean(v), sd=st.stdev(v), n=len(v))


def rules(chips, tr_fv, tr_jv):
    out = {}
    for f in ("w", "p"):
        a, b = stats(chips, tr_fv, f), stats(chips, tr_jv, f)
        out[f] = dict(fv=a, jv=b, gap=a["lo"] - b["hi"], thr=(a["lo"] + b["hi"]) / 2)
    out["pre"] = dict(fv=sorted({chips[k]["pre"] for k in tr_fv}), jv=sorted({chips[k]["pre"] for k in tr_jv}))
    for g, fl in (("fast", lambda k: chips[k]["e"] < SPLIT_MS), ("slow", lambda k: chips[k]["e"] >= SPLIT_MS)):
        a, b = stats(chips, [k for k in tr_fv if fl(k)], "e"), stats(chips, [k for k in tr_jv if fl(k)], "e")
        out["e_" + g] = dict(fv=a, jv=b, overlap=not (a["hi"] < b["lo"] or b["hi"] < a["lo"]))
    return out


def classify(d, rl):
    pre = "FV" if d["pre"] in rl["pre"]["fv"] else "JV" if d["pre"] in rl["pre"]["jv"] else "?"
    w = "FV" if d["w"] > rl["w"]["thr"] else "JV"
    p = None if d["p"] is None else ("FV" if d["p"] > rl["p"]["thr"] else "JV")
    eg = rl["e_fast" if d["e"] < SPLIT_MS else "e_slow"]
    if eg["overlap"]:
        e = "겹침"
    else:
        lo_is_fv = eg["fv"]["hi"] < eg["jv"]["lo"]
        thr = (eg["fv"]["hi"] + eg["jv"]["lo"]) / 2 if lo_is_fv else (eg["jv"]["hi"] + eg["fv"]["lo"]) / 2
        e = ("FV" if d["e"] < thr else "JV") if lo_is_fv else ("JV" if d["e"] < thr else "FV")
    return dict(pre=pre, w=w, p=p, e=e)


def z(v, s):
    return (v - s["mean"]) / s["sd"]


def main():
    chips = load()
    tr_fv, tr_jv, test = split(chips)
    rl = rules(chips, tr_fv, tr_jv)
    num = lambda k: int(k[4:])
    print(f"학습 FV {len(tr_fv)}칩: {' · '.join(sorted(tr_fv, key=num))}")
    print(f"학습 JV {len(tr_jv)}칩: {' · '.join(sorted(tr_jv, key=num))}")
    print(f"시험 {len(test)}칩: {' · '.join(sorted(test, key=num))}\n")
    print("| 지표 | 학습 FV | 학습 JV | 분리 |\n|---|---|---|---|")
    print(f"| UID 앞바이트 | {' · '.join(rl['pre']['fv'])} ({len(tr_fv)}/{len(tr_fv)}) | {' · '.join(rl['pre']['jv'])} ({len(tr_jv)}/{len(tr_jv)}) | "
          f"{'완전 분리' if not set(rl['pre']['fv']) & set(rl['pre']['jv']) else '겹침'} |")
    for f, name, fmt in (("w", "폭 @1e-2 (ps)", "{:,.0f}"), ("p", "프로그램 32-127 중앙값 (ms)", "{:.2f}")):
        a, b = rl[f]["fv"], rl[f]["jv"]
        print(f"| {name} | {fmt.format(a['lo'])}-{fmt.format(a['hi'])} (n {a['n']}, 평균 {fmt.format(a['mean'])} · σ {fmt.format(a['sd'])}) | "
              f"{fmt.format(b['lo'])}-{fmt.format(b['hi'])} (n {b['n']}, 평균 {fmt.format(b['mean'])} · σ {fmt.format(b['sd'])}) | "
              f"간격 {fmt.format(rl[f]['gap'])} · 문턱 {fmt.format(rl[f]['thr'])} |")
    for g, name in (("e_fast", "신품 소거 · 빠른 (ms)"), ("e_slow", "신품 소거 · 느린 (ms)")):
        a, b = rl[g]["fv"], rl[g]["jv"]
        print(f"| {name} | {a['lo']:.1f}-{a['hi']:.1f} (n {a['n']}) | {b['lo']:.1f}-{b['hi']:.1f} (n {b['n']}) | "
              f"{'겹침 — 판별에 안 씀' if rl[g]['overlap'] else '분리'} |")
    print("\n| 칩 | 마킹 | UID | 폭 (FV z · JV z) | 프로그램 (FV z · JV z) | 신품 소거 | 측정 계열 |\n|---|---|---|---|---|---|---|")
    for k in sorted(test, key=num):
        d, c = chips[k], classify(chips[k], rl)
        wz = f"{d['w']:,.0f} → {c['w']} ({z(d['w'], rl['w']['fv']):+.1f} · {z(d['w'], rl['w']['jv']):+.1f})"
        pz = "—" if d["p"] is None else f"{d['p']:.2f} → {c['p']} ({z(d['p'], rl['p']['fv']):+.1f} · {z(d['p'], rl['p']['jv']):+.1f})"
        votes = [v for v in (c["pre"], c["w"], c["p"]) if v in ("FV", "JV")]
        fam = votes[0] if votes and len(set(votes)) == 1 and c["pre"] != "?" else "어긋남 · " + "/".join(v or "—" for v in (c["pre"], c["w"], c["p"]))
        mk = f"{d['part']} {d['date']}"
        print(f"| {k} | {mk} | {d['pre']} → {c['pre']} | {wz} | {pz} | {d['e']:.1f} → {c['e']} | {fam} |")


if __name__ == "__main__":
    main()
