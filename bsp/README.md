# BSP 构建、启动与恢复

选择确切支持 KICKPI K1A 的厂商 SDK。先构建原版并保存 SDK 版本、内核 commit、工具链版本、defconfig、板级 DTS 路径、镜像构建命令、完整日志和产物 SHA-256。模块、内核和构建目录须匹配；厂商 SDK 放在仓库外或本目录被忽略的 `vendor-sdk/`。

SPI3 改动需保留正确的 SCLK/MOSI/MISO pinctrl，将 CS0 对应为 `cs-gpios = <&gpio3 RK_PB5 GPIO_ACTIVE_LOW>;`，核对既有 SPI child 的 `reg = <0>` 和驱动匹配，并释放占用 GPIO3_B5 的原 LED 消费者。实际 SDK 确认后在此记录适用的 defconfig 与 DTS 补丁。

按厂商流程准备独立 TF **启动** 介质，先验证未修改的镜像。记录早期串口日志、运行态 DTB、`findmnt` 与 `lsblk`，分别确认启动链和根文件系统的位置。正常关机拔卡后确认原系统可启动。测试版 DTS 的回归从离线副本和独立介质开始。

厂商资料见 [KICKPI Linux SDK](https://doc.kickpi.cn/Products/SDK-Compilation/RK356x-RK3588/Linux_SDK/) 和 [镜像安装与 TF 启动说明](https://doc.kickpi.cn/Products/Rockchip-Image-Installing/RK356x-RK3588-Image-Installation/)。
