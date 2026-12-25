# V0 验收｜RK3568 KICKPI K1A

采集时间为 2026 年 12 月 25 日。板端信息通过 OTG/ADB 读取。V0 本次验收以当前运行系统的基线、SPI3 驱动绑定、CS0 实物波形和 DTB 回归为准。

## 实测结果

| 项目 | 结果 | 证据 |
| --- | --- | --- |
| 板卡基线 | 通过 | KICKPI K1A，Linux 5.10.160 aarch64，Ubuntu 20.04.6 LTS，根文件系统为 MMC 上的 ext4 |
| SPI 驱动 | 通过 | /dev/spidev3.0 绑定 spidev，设备树子节点 reg 为 0 |
| GPIO 片选 | 通过 | GPIO3_B5 对应 GPIO3 的 line 13。运行态的消费者为 spi3 CS0，标记为低有效 |
| 运行态设备树 | 通过 | /sys/firmware/fdt 中的 cs-gpios 引用了 GPIO3 控制器，偏移 13、低有效。导出文件 SHA-256 与板端一致 |
| CS0 物理波形 | 通过 | PulseView 截图的 D0 在采集窗口内拉低后恢复高电平，采样设置为 1 MHz |
| DTB 回归 | 6 个实板相关用例符合预期 | 运行态及正确副本通过，原始配置、错误引脚和错误极性按预期失败 |

![PulseView 上 D0 的 CS0 低有效脉冲](cs0-waveform.png)

CS 与 SCLK 的同帧采集留作可选补证。现有截图支持 CS0 的物理片选结论，SPI 时钟计数、频率和 MOSI 解码未纳入本次验收。

## DTB 回归明细

| 样本 | 预期 | 实际 | 诊断 |
| --- | --- | --- | --- |
| 板上运行态 FDT | 通过 | 通过 | 符合 SPI CS0 规则 |
| 本次导出的运行态 DTB | 通过 | 通过 | 符合 SPI CS0 规则 |
| 历史适配后 DTB | 通过 | 通过 | 符合 SPI CS0 规则 |
| 历史适配前 DTB | 失败 | 失败 | SPI 控制器缺少 cs-gpios |
| 错误引脚副本 | 失败 | 失败 | GPIO 偏移为 12，预期 13 |
| 错误极性副本 | 失败 | 失败 | GPIO 标志为 0，预期 1 |

用仓库的 [DTB 检查器](../../host/check_dtb.py)和 [K1A 配置](../../configs/k1a.json)执行上述规则。反例由运行态导出的副本在内存中构造。错误 GPIO bank 与 phandle 一致重编号另由 [离线测试](../../tests/offline/test_check_dtb.py)覆盖。原始及适配后的历史启动镜像通过本地 SHA-256 清单校验。
