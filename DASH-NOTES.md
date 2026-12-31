# UniXNU-Dash 建仓说明（2027-01-01）

- 来源：复制 UniXNU-Dali @1a9738d（localhosts-A，REDMI K80 Ultra / MT6991）改名 dash 化，老大原话放行。
- 目标机型：REDMI Turbo 5 Max（dash / MT6991c / 16GB）。
- 改名：dali→dash、Dali→Dash、DALI→DASH 全仓（文件名+内容，含 patches personality、drivers/DashBootLog、scripts/make-dash-adt.py、.github/workflows/dash-xnu.yml、configs/dash_defconfig）；机型名 K80 Ultra→Turbo 5 Max。
- 参数：dram_size 0x300000000（12GB）→0x400000000（16GB，board.toml 与三个 run 脚本）；board.toml dsc=Platforms/Xiaomi/dashPkg/dash.dsc（本地 UEFI-Dali 克隆仓内已有 dashPkg）、payload 卷 DASH-XNU 24MiB、kernel_args dash-earlyboot=1。
- ADT 契约与 dash 实测吻合（DRAM 0x80000000、GICD 0x0c400000、GICR 0x0c440000、PSCI smc、watchdog 0x1c010000、pinctrl 0x1002d000），未改。
- 固件侧保留 v11 实证改动：UniXNU ConnectAll 跳过 GOP/display handle（本地 UniXNU 克隆仓 Inject.c）、GraphicsConsole 连接跳过、PMIC/SPMI 轮询禁用、headless console=none。board.toml 的 unixnu_commit/uefi_commit 为 dali 固定版本，与本地克隆版本对齐待核。
- 状态：主机侧建仓完成，**未真机合格**。README 中继承自 dali 的里程碑描述不代表 dash 已验证；dash 已实证的只有 v11 UniXNU headless 菜单+Hello。
- 校验：py_compile 全过、toml 解析全过、全词 dali 残留 0；unittest 40 项中 2 FAIL+1 ERROR+3 skipped，与模板仓 UniXNU-Dali 本机结果完全一致（缺交叉编译器等环境问题，非改名引入）。
- 下一步：老大 GitHub 账号 fork 本仓跑 dash-xnu workflow（macos-26）出 kernel Mach-O；ADT 用 dash FDT 生成；QEMU 门后打包，3B-1 刷机单独授权（只写 boot_b、回滚切 a）。
