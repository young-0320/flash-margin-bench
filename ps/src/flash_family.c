/*
 * flash_family.c — 읽기 전용 계열 판정 (FV 대 JV 의 명령 집합 차이). P/E 를 쓰지 않는다.
 *
 * 왜 있나: 마킹은 JV 인데 UID · 폭 · 프로그램 시간이 FV 를 가리키는 칩(chip30 · 31 · 37 · 38)이 있다.
 * 측정 지표는 마킹으로 세운 규칙이라 순환 논리가 남는다. 다이 설계에 새겨진 명령 집합은 다시 찍은
 * 마킹으로 바뀌지 않으므로, 데이터시트가 정한 FV · JV 차이를 직접 읽어 본다.
 *   - 5Ah SFDP: 두 계열 모두 정의(FV rev L §6.2.35 · 날짜 코드 1124 이후, JV rev C). 내용은 앱노트 소관 —
 *     FV 는 QPI 가 있고 JV 는 없으므로 4-4-4 지원 칸이 다를 것으로 본다(측정으로 확인)
 *   - 3Dh Read Block Lock: JV 에만 있다. 전원 직후 잠금 비트 기본값 1
 *   - 15h Read Status Register-3: JV 에만 있다(FV 는 SR1 · SR2 뿐). DRV 기본값 11
 * FV 에 없는 명령을 주면 칩이 DO 를 놓을 것으로 보지만 데이터시트는 이를 정하지 않는다. g2 비트스트림의
 * MISO 에는 풀 설정이 없어 그때 읽히는 값은 보장되지 않는다 — 그래서 같은 명령을 N_REP 번 읽어 재현성을 본다.
 *
 * 이 앱은 플래시에 쓰기 명령을 한 바이트도 내보내지 않는다 (소거 · 프로그램 · WREN · 상태 쓰기 · QPI 진입 없음).
 * 내보내는 명령은 9Fh · 4Bh · 05h · 35h · 5Ah · 3Dh · 15h 뿐이다.
 *
 * 빌드:       vitis -s ps/scripts/build_flash_family.py      (G2 XSA 재사용, Vivado 재빌드 없음)
 * 프로그래밍: xsct ps/scripts/program_g2.tcl build/vitis_fam/flash_family/build/flash_family.elf
 * 소비자:     host/run/run_family_probe.py
 * flash_id.c 를 고치지 않고 따로 둔 이유: flash_id.elf 는 마모 체크포인트 스윕의 세션 1 이 쓴다.
 */

#include "flash_io.h"
#include "xil_printf.h"

#define N_REP       8u              /* 단일 바이트 응답의 반복 읽기 횟수 */
#define SFDP_LEN    256u
#define SFDP_REP    3u

/* 3Dh 를 읽을 주소 — JV 의 개별 잠금은 첫 · 끝 블록은 4KB 섹터, 그 사이는 64KB 블록 단위다 */
static const u32 lock_addr[] = { 0x000000u, 0x400000u, 0x7FF000u };

static u8 tx[5 + SFDP_LEN], rx[5 + SFDP_LEN];

/* [cmd][주소 3바이트?][더미?] 뒤 1바이트를 N_REP 번 읽어 찍는다. 0=성공 */
static int read_byte_rep(const char *name, u8 cmd, int with_addr, u32 addr)
{
    u32 hdr = with_addr ? 4u : 1u;
    xil_printf("#FAM %s", name);
    if (with_addr) xil_printf(" %06x", addr);
    for (u32 k = 0; k < N_REP; k++) {
        tx[0] = cmd;
        if (with_addr) { tx[1] = (u8)(addr >> 16); tx[2] = (u8)(addr >> 8); tx[3] = (u8)addr; }
        tx[hdr] = 0;
        if (flash_xfer(tx, rx, hdr + 1)) { xil_printf("\r\n#FAM ERROR spi transfer (%s)\r\n", name); return -1; }
        xil_printf(" %02x", rx[hdr]);
    }
    xil_printf("\r\n");
    return 0;
}

/* JEDEC + UID — 시작과 끝에 두 번. 끝의 것은 정의 밖 명령 뒤에도 칩이 그대로인지 본다 */
static int link_check(const char *tag)
{
    u8 id[3], uid[UID_LEN];
    int rc = flash_jedec_check(id);
    if (rc < 0) { xil_printf("#FAM ERROR spi transfer (jedec %s)\r\n", tag); return -1; }
    xil_printf("#FAM %s JEDEC %02x %02x %02x", tag, id[0], id[1], id[2]);
    if (rc) { xil_printf(" [FAIL] 기대 밖 ID — 무칩 · 오배선 · 간헐 접촉\r\n"); return -1; }
    rc = flash_read_uid(uid);
    if (rc) { xil_printf(" [FAIL] uid %s\r\n", rc == -1 ? "transfer" : "3회 불일치"); return -1; }
    xil_printf(" UID ");
    for (u32 i = 0; i < UID_LEN; i++) xil_printf("%02X", uid[i]);
    xil_printf("\r\n");
    return 0;
}

static int read_sfdp(void)
{
    static u8 first[SFDP_LEN];
    int stable = 1;
    for (u32 k = 0; k < SFDP_REP; k++) {
        tx[0] = 0x5A; tx[1] = tx[2] = tx[3] = 0; tx[4] = 0;     /* 주소 000000 + 더미 8클럭 */
        for (u32 i = 5; i < 5 + SFDP_LEN; i++) tx[i] = 0;
        if (flash_xfer(tx, rx, 5 + SFDP_LEN)) { xil_printf("#FAM ERROR spi transfer (sfdp)\r\n"); return -1; }
        for (u32 i = 0; i < SFDP_LEN; i++) {
            if (k == 0) first[i] = rx[5 + i];
            else if (first[i] != rx[5 + i]) stable = 0;
        }
    }
    for (u32 off = 0; off < SFDP_LEN; off += 32) {
        xil_printf("#FAM SFDP %02x", off);
        for (u32 i = 0; i < 32; i++) xil_printf(" %02x", first[off + i]);
        xil_printf("\r\n");
    }
    xil_printf("#FAM SFDP_STABLE %s (%d회)\r\n", stable ? "yes" : "no", SFDP_REP);
    return 0;
}

int main(void)
{
    uart_set_baud();                        /* UART 921600 — 첫 출력 전에 (전 앱 공통) */

    if (flash_spi_init()) {
        xil_printf("#FAM ERROR spi init\r\n");
        return 1;
    }
    xil_printf("\r\n#FAM BEGIN — 읽기 전용 계열 판정 (9F 4B 05 35 5A 3D 15, 쓰기 없음)\r\n");

    if (link_check("PRE")) return 1;
    if (read_byte_rep("SR1", 0x05, 0, 0)) return 1;              /* 둘 다 정의 — 연결 대조용 */
    if (read_byte_rep("SR2", 0x35, 0, 0)) return 1;
    if (read_sfdp()) return 1;                                   /* 둘 다 정의 */
    for (u32 i = 0; i < sizeof lock_addr / sizeof lock_addr[0]; i++)
        if (read_byte_rep("BLK", 0x3D, 1, lock_addr[i])) return 1;   /* JV 만 정의 */
    if (read_byte_rep("SR3", 0x15, 0, 0)) return 1;              /* JV 만 정의 */
    if (read_byte_rep("SR1_POST", 0x05, 0, 0)) return 1;
    if (link_check("POST")) return 1;

    xil_printf("#FAM DONE\r\n");
    while (1) ;   /* 결과를 UART 에 남긴 채 정지 */
    return 0;
}
