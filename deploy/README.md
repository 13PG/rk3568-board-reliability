# 部署

完成 `boardcheck` 后，在独立测试系统部署 systemd oneshot 服务。服务启动时执行只读自检，将报告写入 `/var/lib/boardcheck/`。先手动运行并检查退出状态和 journal，再启用开机执行。SPI 激励、人工操作、压力与解绑用例由独立测试入口显式执行。
