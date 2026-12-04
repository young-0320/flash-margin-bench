"""flash_family.c 출력 형식 ↔ run_family_probe.parse_fam 맞물림 — 보드 없이.

펌웨어를 gcc 로 호스트에서 컴파일하고 flash_io 를 가짜 칩(JV 형 · FV 형)으로 바꿔 끼운다.
가짜 칩의 응답 값은 판정의 정답이 아니다(FV 에서 무엇이 읽힐지는 실칩만 안다) — 여기서 보는 것은
① 펌웨어가 쓰기 명령을 하나도 내보내지 않는가 ② 출력 줄을 호스트가 빠짐없이 읽는가 둘이다.
"""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "host" / "run"))
sys.path.insert(0, str(REPO / "host" / "capture"))
import run_family_probe as rfp  # noqa: E402

READ_ONLY = {0x9F, 0x4B, 0x05, 0x35, 0x5A, 0x3D, 0x15}

STUB_TYPES = "#include <stdint.h>\ntypedef uint8_t u8; typedef uint32_t u32;\n"
STUB_PRINTF = "#include <stdio.h>\n#define xil_printf(...) (printf(__VA_ARGS__), fflush(stdout))\n"
STUB_IO = r"""
#include <stdio.h>
#include <stdlib.h>
#include "flash_io.h"
static int jv(void) { return getenv("FAM_JV") != NULL; }
void uart_set_baud(void) {}
int flash_spi_init(void) { return 0; }
int flash_jedec_check(u8 id[3]) { id[0] = 0xEF; id[1] = 0x40; id[2] = 0x17; return 0; }
int flash_read_uid(u8 out[UID_LEN]) { for (u32 i = 0; i < UID_LEN; i++) out[i] = jv() ? 0xDF : 0xD1; return 0; }
int flash_xfer(u8 *t, u8 *r, u32 len)
{
    fprintf(stderr, "CMD %02x\n", t[0]);
    for (u32 i = 0; i < len; i++) r[i] = 0xFF;          /* FV 형: 정의 밖 명령은 DO 를 놓는다고 가정 */
    switch (t[0]) {
    case 0x05: r[1] = 0x00; break;
    case 0x35: r[1] = 0x02; break;
    case 0x5A: { const u8 s[] = "SFDP"; for (u32 i = 0; i + 5 < len; i++) r[5 + i] = i < 4 ? s[i] : (u8)i; break; }
    case 0x3D: if (jv()) r[4] = 0x01; break;
    case 0x15: if (jv()) r[1] = 0x60; break;
    }
    return 0;
}
"""


@pytest.fixture(scope="module")
def binary(tmp_path_factory):
    if not shutil.which("gcc"):
        pytest.skip("gcc 없음")
    d = tmp_path_factory.mktemp("fam")
    (d / "xil_types.h").write_text(STUB_TYPES)
    (d / "xil_printf.h").write_text(STUB_PRINTF)
    (d / "stub_io.c").write_text(STUB_IO)
    exe = d / "fam"
    subprocess.run(["gcc", "-std=c99", "-Wall", "-Werror", "-I", str(d), "-I", str(REPO / "ps" / "src"),
                    str(REPO / "ps" / "src" / "flash_family.c"), str(d / "stub_io.c"), "-o", str(exe)],
                   check=True)
    return exe


def run(exe, jv):
    env = {"FAM_JV": "1"} if jv else {}
    try:                                    # 펌웨어는 끝에서 while(1) 로 선다 — 시간 제한으로 끊는다
        p = subprocess.run([str(exe)], capture_output=True, text=True, timeout=2, env=env)
        out, err = p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        out, err = (e.stdout or b"").decode(), (e.stderr or b"").decode()
    return out.splitlines(), [int(x.split()[1], 16) for x in err.splitlines() if x.startswith("CMD")]


@pytest.mark.parametrize("jv", [False, True])
def test_firmware_sends_only_read_commands(binary, jv):
    _, cmds = run(binary, jv)
    assert cmds and set(cmds) <= READ_ONLY


@pytest.mark.parametrize("jv,sr3,blk", [(False, "ff", "ff"), (True, "60", "01")])
def test_host_parses_every_firmware_line(binary, jv, sr3, blk):
    lines, _ = run(binary, jv)
    r = rfp.parse_fam(lines)
    assert r["done"] and r["fail"] is None
    assert r["pre"] == r["post"] and r["pre"]["jedec"] == "ef 40 17"
    assert r["sr1"] == ["00"] * 8 and r["sr2"] == ["02"] * 8 and r["sr1_post"] == ["00"] * 8
    assert r["sr3"] == [sr3] * 8
    assert set(r["blk"]) == {"000000", "400000", "7ff000"} and all(v == [blk] * 8 for v in r["blk"].values())
    assert len(r["sfdp"]) == 256 and bytes(int(x, 16) for x in r["sfdp"][:4]) == b"SFDP" and r["sfdp_stable"]
    assert any("SFDP" in s for s in rfp.summary(r))


def test_parse_marks_failure_line():
    r = rfp.parse_fam(["#FAM BEGIN", "#FAM PRE JEDEC ff ff ff [FAIL] 기대 밖 ID"])
    assert r["fail"] and not r["done"]
