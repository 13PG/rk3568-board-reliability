# 板卡基线

在板端收集以下只读信息，记录采集日期、板卡型号和 PCB 版本。使用 ADB 时通过 `adb -s <serial>` 选择目标设备，分享日志时删去序列号。

```bash
uname -a
cat /etc/os-release
tr -d '\000' </proc/device-tree/model
printf '\n'
findmnt -no SOURCE,FSTYPE /
lsblk -o NAME,SIZE,MODEL,MOUNTPOINT
cat /proc/cmdline
ls -l /dev/spidev3.0
readlink -f /sys/bus/spi/devices/spi3.0/driver
dmesg | tail -n 100
```

将运行中的 `/sys/firmware/fdt` 保存为普通 DTB 文件，由主机生成 SHA-256，记录 DTB 校验结果、GPIO 控制器标签、偏移和消费者。GPIO 字符设备的编号随系统变化，以 GPIO 控制器标签、设备树路径和 `gpioinfo` 为准。若系统没有暴露运行态 FDT，则可用 `dtc -I fs -O dts /proc/device-tree` 导出运行树供人工核对。

| 项目 | 手册历史记录 | 本次采集 |
| --- | --- | --- |
| 板卡与 SoC | KICKPI K1A / RK3568B2 | KICKPI K1A / RK3568 |
| 内核及架构 | Linux 5.10.160 / aarch64 | Linux 5.10.160 / aarch64 |
| SPI 节点 | /dev/spidev3.0 | /dev/spidev3.0，绑定 spidev |
| SPI3 CS0 | GPIO3_B5 / line 13 / 低有效 | GPIO3_B5，line 13，低有效 |
| 根文件系统 | 待查 | MMC 上的 ext4 |
| 运行态 DTB SHA-256 | 待查 | 板上与导出副本一致 |

采集结果与波形见 [V0 验收记录](../evidence/v0/)。
