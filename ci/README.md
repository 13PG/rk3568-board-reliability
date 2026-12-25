# 持续集成

GitHub Actions 执行合成 DTB 校验用例，使用 GCC 构建主机版和 AArch64 版 `spi_pulse`，并检查交叉编译产物为 AArch64 Linux ELF。每次运行保存测试报告，成功时发布 AArch64 工具和 SHA-256。厂商 SDK 的内核模块构建与板端验收使用匹配的本地环境。
