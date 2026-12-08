# PPPoE Guard

Lightweight PPPoE watchdog and automatic recovery for OpenWrt/QWRT.

面向 OpenWrt/QWRT 的轻量级 PPPoE 连接守护插件。原生 PPPoE 优先，仅在确认异常后提供有限的恢复支持。

## 项目状态 / Status

仓库初始化中。RC3-1 是已有的候选版本基准；RC4 将重点精简恢复逻辑与 LuCI 界面。尚未完成 RC3 自动恢复真机验收，本仓库当前不提供稳定版下载。

Repository initialization in progress. RC3-1 is the existing candidate baseline; RC4 will focus on a simpler recovery path and a lightweight LuCI interface. Actual automatic recovery on hardware is not yet qualified. No stable release is available here.

## 设计原则

- 不替换或修改原生 pppd、netifd、LCP 或拨号配置。
- 原生恢复优先；人工断线、正在拨号及不确定状态不擅自干预。
- 双栈连通性探测，有限重试与防重复执行。
- 默认仅监控；真机验证后再启用自动恢复。
- 简洁 LuCI 界面，详细诊断日志按需导出。
- 不分发第三方固件或用户私人配置。

## Compatibility

Initial target: Xiaomi BE10000 modified to BE18000, Ao QWRT R26.12.06 time-fixed build. Broader OpenWrt compatibility is not yet established.

## License

MIT (independent project implementation only).

## RC4 development branch

`dev` is a work-in-progress candidate, not a release. UI consolidation and runtime simplification are implemented in dev-2; dev-3 fixes incident IDs and desktop layout; automated regression and hardware acceptance are required. Do not install development artifacts on a production router. Automatic recovery qualification remains unchanged.
