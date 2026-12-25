# RK3568 Linux BSP 适配与驱动可靠性验证平台

面向 KICKPI K1A / RK3568B2 的板级适配与回归验证项目。项目以 SPI3 片选为第一个验证对象，检查设备树中控制器、GPIO、极性与子设备的对应关系，再用逻辑分析仪验证开发板上的 CS、SCLK 与 MOSI。

## 当前进展

| 阶段 | 交付与状态 |
| --- | --- |
| V0 板卡基线与 SPI | 已收尾。K1A 基线、驱动绑定、CS0 波形和 DTB 回归通过。CS 与 SCLK 同帧采集为可选补证。见 [V0 验收记录](evidence/v0/) |
| V1 BSP 构建与恢复 | 待确认 K1A 厂商 SDK、构建产物及独立 TF 启动和恢复 |
| V2 GPIO IRQ 驱动 | 已记录驱动接口和生命周期设计，待实现内核模块与 C++ 采集 |
| V3 可靠性验证 | 待执行真实边沿、队列溢出、解绑与性能测试 |
| V4 真板回归与部署 | 已提供主机 CI，待实现 boardcheck、HIL 和 systemd 部署 |
| V5–V6 扩展 | 规划 IIO 缓冲或 RKNN 兼容性，以及可选的 rootfs 与升级恢复实验 |

手册记录的历史基线是 Linux 5.10.160（aarch64）、`/dev/spidev3.0`、GPIO3_B5（物理第 29 针）作为 SPI3 CS0。使用前以当前板型、运行态设备树和实际接线为准。

## 主机验证

在 Linux 安装 Python 3、pytest、device-tree-compiler 和 C 编译器。从仓库根目录执行以下命令。

```bash
python3 -m pytest -q tests/offline
mkdir -p build
cc -std=c11 -O2 -Wall -Wextra -Werror tools/spi_pulse.c -o build/spi_pulse
```

用自己的运行态 DTB 副本验证 K1A 配置。

```bash
python3 host/check_dtb.py /path/to/running.dtb --config configs/k1a.json
```

检查器退出码为 `0` 表示满足配置，`1` 表示设备树与规则不符，`2` 表示输入或工具出错。切换 SDK 时先核对配置中的节点路径。CI 在 Linux 上另行构建 AArch64 用户态工具，其结果属于离线验证。逻辑分析仪采集流程见 [SPI 验证指南](docs/spi-validation.md)。

## 目录

| 路径 | 内容 |
| --- | --- |
| [baseline/](baseline/) | 板型、内核、启动介质及运行态 DTB 的记录方法 |
| [bsp/](bsp/) | SDK、DTS 适配、镜像与恢复流程 |
| [kernel/](kernel/) · [include/](include/) · [app/](app/) | GPIO IRQ 驱动、UAPI 和 C++ 程序的设计与实现计划 |
| [tools/](tools/) | SPI 片选激励 |
| [configs/](configs/) · [host/](host/) | K1A DTB 校验规则与主机检查器 |
| [tests/](tests/) · [ci/](ci/) | 合成 DTB 用例、真板验收清单和主机构建 |
| [deploy/](deploy/) | systemd 部署条件 |
| [evidence/](evidence/) · [docs/](docs/) | 证据保存约定、验证与排查指南 |

实施计划依据《RK3568 Linux BSP 适配与驱动可靠性验证平台｜完整实施手册 V2.0》整理。
