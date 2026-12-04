#!/usr/bin/env python3
"""FV · JV 명령 집합 판정 — 읽기 전용(P/E 0). flash_family.elf 를 g2 비트스트림에 올려 응답을 받아 적는다.

    uv run python host/run/run_family_probe.py --chip 30          # 꽂힌 칩이 chip30 인지 대조하고 읽기
    uv run python host/run/run_family_probe.py                    # 대조 없이 읽은 UID 대로

읽는 명령(펌웨어 ps/src/flash_family.c): 9Fh · 4Bh 연결 확인 → 05h · 35h → 5Ah SFDP 256B × 3 →
3Dh(주소 000000 · 400000 · 7FF000) → 15h → 05h · 9Fh · 4Bh 다시. 단일 바이트 응답은 8회씩.
쓰기 명령은 없다. 3Dh · 15h 는 JV 에만 정의돼 있고, FV 에서 무엇이 읽힐지는 데이터시트가 정하지 않는다 —
그래서 값 하나가 아니라 학습 칩끼리의 재현성으로 판정한다(판정은 이 스크립트 밖에서).

**마모가 돌고 있으면 시작하지 않는다** — 보드를 다시 프로그래밍하면 마모 엔진이 죽는다.
원본: data/family/session_<라벨>_<UID>_<시각>.log 와 같은 이름의 .json (파싱 결과).
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "host" / "capture"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chip_registry                                        # noqa: E402

FAM_ELF = REPO / "build" / "vitis_fam" / "flash_family" / "build" / "flash_family.elf"
OUT_DIR = REPO / "data" / "family"
TIMEOUT_S = 60


def parse_fam(lines):
    """#FAM 줄들 → dict. 펌웨어 출력 형식이 바뀌면 여기와 test_family_probe.py 를 같이 고친다."""
    r = {"blk": {}, "sfdp": [], "done": False, "fail": None}
    for line in lines:
        i = line.find("#FAM")
        if i < 0:
            continue
        tok = line[i:].split()
        if len(tok) < 2:
            continue
        key = tok[1]
        if key == "ERROR" or "[FAIL]" in line:
            r["fail"] = line[i:]
        elif key in ("PRE", "POST") and len(tok) >= 8 and tok[2] == "JEDEC":
            r[key.lower()] = {"jedec": " ".join(tok[3:6]), "uid": chip_registry.normalize_uid(tok[7])}
        elif key in ("SR1", "SR2", "SR3", "SR1_POST"):
            r[key.lower()] = tok[2:]
        elif key == "BLK":
            r["blk"][tok[2]] = tok[3:]
        elif key == "SFDP":
            r["sfdp"].extend(tok[3:])
        elif key == "SFDP_STABLE":
            r["sfdp_stable"] = tok[2] == "yes"
        elif key == "DONE":
            r["done"] = True
    return r


def summary(r):
    def rep(v):                                 # 8회가 같으면 값 하나, 다르면 전부
        return v[0] if v and len(set(v)) == 1 else "/".join(v or ["-"])
    sf = r["sfdp"]
    sig = bytes(int(x, 16) for x in sf[:4]).decode("ascii", "replace") if len(sf) >= 4 else "-"
    out = [f"UID {r.get('pre', {}).get('uid', '-')} · JEDEC {r.get('pre', {}).get('jedec', '-')}",
           f"SR1 {rep(r.get('sr1'))} · SR2 {rep(r.get('sr2'))} · SR3(15h) {rep(r.get('sr3'))} · SR1 뒤 {rep(r.get('sr1_post'))}",
           "3Dh " + " · ".join(f"{a} {rep(v)}" for a, v in r["blk"].items()),
           f"SFDP 서명 '{sig}' · {len(sf)}B · 3회 같음 {r.get('sfdp_stable')}",
           f"끝 대조 {'같음' if r.get('pre') == r.get('post') else '다름'}"]
    return out


def wear_running():
    p = subprocess.run(["pgrep", "-f", "[r]un_wear.py"], capture_output=True, text=True)
    return p.stdout.strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--chip", metavar="NN", help="꽂힌 칩 라벨 (30 · chip30). 주면 읽은 UID 와 대조")
    ap.add_argument("--port", default="/dev/ttyUSB1")
    ap.add_argument("--baud", type=int, default=921600)
    a = ap.parse_args()

    from run_sweep_chip import Abort, Drained, Session, PROGRAM_G2, norm_chip, run_xsct   # noqa: E402
    import serial                                                                         # noqa: E402

    running = wear_running()
    if running:
        raise SystemExit(f"마모가 돌고 있다 — 보드를 건드리지 않는다:\n{running}")
    if not FAM_ELF.exists():
        raise SystemExit(f"missing {FAM_ELF} — vitis -s ps/scripts/build_flash_family.py 먼저")
    os.environ["UART_BAUD"] = str(a.baud)       # program_g2.tcl 이 ELF 의 g_uart_baud 를 이 값으로 덮어쓴다

    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    ses = Session(f"family_{ts}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ses.path = OUT_DIR / ses.path.name
    lines = []
    try:
        with serial.Serial(a.port, a.baud, timeout=2) as ser:
            ser.reset_input_buffer()
            src = Drained(ser, run_xsct([PROGRAM_G2, FAM_ELF], ses, "프로그래밍 (g2_jedec + flash_family)", ser=ser))
            deadline = datetime.now(timezone.utc).timestamp() + TIMEOUT_S
            while datetime.now(timezone.utc).timestamp() < deadline:
                raw = src.readline().decode(errors="replace").strip()
                i = raw.find("#FAM")
                if i < 0:
                    continue
                ses.log(raw[i:])
                lines.append(raw[i:])
                if raw[i:].startswith("#FAM DONE") or "ERROR" in raw or "[FAIL]" in raw:
                    break
    except Abort as e:
        raise SystemExit(f"중단: {e}")

    r = parse_fam(lines)
    uid = r.get("pre", {}).get("uid")
    label = chip_registry.label_for(uid) if uid else None
    name = f"session_{label or 'unknown'}_{uid or 'nouid'}_{ts}"
    ses.path = ses.path.rename(OUT_DIR / f"{name}.log")
    (OUT_DIR / f"{name}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    for s in summary(r):
        ses.log(s)
    if a.chip and norm_chip(a.chip) != label:
        raise SystemExit(f"칩 대조 실패 — 읽은 UID {uid} 는 {label or '등록부에 없는 칩'}, 기대 {norm_chip(a.chip)}")
    if r["fail"] or not r["done"]:
        raise SystemExit(f"불완전: {r['fail'] or f'{TIMEOUT_S}s 안에 #FAM DONE 없음'} — {ses.path}")
    print(f"== done: {ses.path}")


if __name__ == "__main__":
    main()
