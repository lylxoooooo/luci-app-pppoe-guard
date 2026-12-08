# PPPoE Guard 1.0.0 RC4

首个公开 RC：完整自动恢复功能默认启用，用于受支持固件的真实网络试运行。非稳定版，真实运营商故障恢复仍待验证。

- 原生重拨异常兜底、PPPoE 假在线恢复均开启；原生 PPPoE 优先。
- 安装或从开发版升级时启用 auto/qualified/native/stale，首次故障最多尝试一次；保留已有 enabled/autostart、检测目标及其他时间参数。
- 仅匹配 xiaomi,be18000、Ao QWRT R26.12.06 time-fixed、内核 6.6.47、build epoch 1796569757 和四项原生文件哈希才允许恢复。仍需运行时健康基线、出口绑定、状态及日志保护。
- 安装不会主动重拨。请在本地有线 LAN 操作，备份旧包和配置。若不接受自动恢复风险，请不要安装此 RC；可在 LuCI 切回仅监控或执行 `/etc/init.d/pppoe-guard stop`。down/up 非原子操作，失败可能需要人工恢复。
- 不修改 pppd、netifd、LCP 或网络配置。
- 精简探测、1280px 桌面布局、事件编号修复、一键导出日志。

CI 通过后才发布；模拟测试不是实际故障恢复验收。dev-2 在目标路由器完成初步监控验收，RC4 自动恢复仍待自然故障验证。

下载 IPK 与 SHA256SUMS，在同一目录运行 `sha256sum -c SHA256SUMS` 后离线安装。无需强制依赖覆盖。
