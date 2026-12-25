# GPIO IRQ 驱动

规划实现 `board_event.c`，通过 platform driver 匹配测试 DTS，使用线程化 IRQ 读取 GPIO，提供 `/dev/board-event0` 给用户态。确认事件输入 GPIO 的空闲状态、电压、偏置及物理接线后再为它配置 DTS。

FIFO 满时丢弃新事件并累计溢出。首版允许单次打开，使用 mutex 串行化同一描述符上的读操作，spinlock 保护 FIFO、统计和停止状态。先 peek 并在锁外复制到用户态，复制成功再 pop。阻塞读由等待队列唤醒；空队列的非阻塞读返回 EAGAIN。解绑后允许读完 FIFO，然后返回 EOF，poll 可同时报告可读和 HUP。

私有对象需要独立的引用计数。解绑时先阻止新打开，再标记停止、唤醒等待者、同步注销 IRQ，最后释放 probe 引用。打开的描述符保留 FIFO 对象，读、poll 和统计查询路径只访问该对象。构建模块时使用与测试板对应的内核构建树、配置和工具链，经 [真板测试](../tests/hil/) 验收。
