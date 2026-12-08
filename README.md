# PPPoE Guard

Lightweight PPPoE watchdog and automatic recovery for OpenWrt/QWRT.

面向 OpenWrt/QWRT 的轻量级 PPPoE 连接守护插件。原生 PPPoE 优先，仅在确认异常后提供有限的恢复支持。

## 项目状态 / Status

RC4 为公开试运行候选版本，两项自动恢复默认启用。真实运营商故障恢复尚未完成验证，不是稳定版。安装前请阅读 [RC4 发布说明](docs/RC4-RELEASE.md)。

RC4 is a public trial candidate with both recovery paths enabled by default. Actual ISP outage recovery remains unvalidated; not a stable release. Read the release notes before installation.

## 设计原则

- 不替换或修改原生 pppd、netifd、LCP 或拨号配置。
- 原生恢复优先；人工断线、正在拨号及不确定状态不擅自干预。
- 双栈连通性探测，有限重试与防重复执行。
- RC4 默认自动恢复；严格固件校验、健康基线和安全门控仍适用。可切回仅监控。
- 简洁 LuCI 界面，详细诊断日志按需导出。
- 不分发第三方固件或用户私人配置。

## Compatibility

Initial target: Xiaomi BE10000 modified to BE18000, Ao QWRT R26.12.06 time-fixed build. Broader OpenWrt compatibility is not yet established.

## License

MIT (independent project implementation only).

## RC4 development branch

Development builds are not releases. Only the explicitly tagged RC4 candidate is intended for the public hardware trial. Earlier dev-2/dev-3 records are historical.
