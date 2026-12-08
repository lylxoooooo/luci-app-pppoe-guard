# PPPoE Guard

Lightweight PPPoE watchdog and automatic recovery for OpenWrt/QWRT.

面向 OpenWrt/QWRT 的轻量级 PPPoE 连接守护插件。原生 PPPoE 优先，仅在确认异常后提供有限的恢复支持。

## 当前版本 / Current release

**[PPPoE Guard 1.0.0 RC4](https://github.com/lylxoooooo/luci-app-pppoe-guard/releases/tag/v1.0.0-rc4)** · 2026-12-09（UTC+8）· Pre-release

首个公开发布的完整功能 RC 版本。两项自动恢复默认开启，项目进入实际使用与维护阶段。真实运营商故障恢复仍待真机验证，不是稳定版。

The first public full-feature RC enables both automatic recovery paths by default. Real ISP outage recovery remains unvalidated; this is a release candidate, not a stable release.

- [下载 IPK / Download IPK](https://github.com/lylxoooooo/luci-app-pppoe-guard/releases/download/v1.0.0-rc4/luci-app-pppoe-guard_1.0.0.rc4_all.ipk)
- [SHA256SUMS](https://github.com/lylxoooooo/luci-app-pppoe-guard/releases/download/v1.0.0-rc4/SHA256SUMS)
- [发布说明 / Release notes](https://github.com/lylxoooooo/luci-app-pppoe-guard/blob/v1.0.0-rc4/docs/RC4-RELEASE.md)
- [RC4 源码 / Source](https://github.com/lylxoooooo/luci-app-pppoe-guard/tree/v1.0.0-rc4)
- [CI 构建及测试结果](https://github.com/lylxoooooo/luci-app-pppoe-guard/actions/runs/48100689048)

## 功能 / Features

- **原生重拨异常兜底**：原生 PPPoE 恢复优先，仅在明确链路退出、原生拨号停滞等条件同时满足时请求 WAN 上线。
- **PPPoE 假在线恢复**：会话在线但多服务商连通性检测连续失败，经安全检查后执行针对 WAN 的 down/up。
- IPv4 / IPv6 双栈检测，正常时以 ICMP 为主，必要时增加 TCP/443 探测。
- 人工断线保护、原生拨号保护、固件兼容性校验、有限重试与冷却机制。
- 单页面 LuCI 管理界面，支持移动端、深色模式及完整日志一键导出。
- 支持离线 IPK 安装，不替换原生拨号组件。

## 默认配置 / Defaults

| 项目 | RC4 默认值 |
| --- | --- |
| 守护服务 / 开机启动 | 开启 |
| 运行模式 | 自动恢复 |
| 自动恢复授权 | 开启 |
| 原生重拨异常兜底 / 假在线恢复 | 均开启 |
| 启动保护 / 上线保护 | 60 秒 / 30 秒 |
| 原生重拨等待 | 60 秒 |
| 检测间隔 / 单次探测超时 | 15 秒 / 2 秒 |
| 连续失败轮数 | 2 |
| 冷却基数 / 单次故障最大恢复次数 | 300 秒 / 1 次 |

从开发版升级将开启两项恢复功能并设定最大尝试次数为 1；保留已有服务总开关、开机启动选项、其他时间参数及自定义检测目标。旧版原装数字地址列表按迁移规则更新。可在 LuCI 切回仅监控。

## 适配范围 / Compatibility

当前自动恢复仅支持经过固件指纹核对的目标：

- Xiaomi BE10000 改 BE18000（`xiaomi,be18000`）
- Ao QWRT R26.12.06 time-fixed
- Linux 6.6.47，build epoch `1796569757`
- 原生 PPPoE 相关四项文件 SHA256 均匹配，且 WAN 物理接口为 `eth4`

其他固件的自动恢复不受支持。即使在匹配固件上，也必须满足运行时健康基线和安全门控，才能执行恢复。无需也不应绕过兼容性检查。

## 安装 / Installation

请在本地有线 LAN 环境操作，事先备份旧安装包和插件配置，并确保能够人工恢复 WAN。本 RC 默认启用自动恢复，若不接受试运行风险，请勿安装。

下载 IPK 与 SHA256SUMS，上传至路由器同一目录。GitHub Release 将文件名中的 `~` 转为 `.`，校验前先恢复原文件名：

```sh
cd /tmp
mv luci-app-pppoe-guard_1.0.0.rc4_all.ipk 'luci-app-pppoe-guard_1.0.0~rc4_all.ipk'
sha256sum -c SHA256SUMS && opkg install './luci-app-pppoe-guard_1.0.0~rc4_all.ipk'
```

安装不会主动重拨 WAN。完成启动保护与健康基线后，可用以下命令检查状态：

```sh
cat /tmp/pppoe-guard/status
```

如需停止插件（不主动重拨 WAN）：

```sh
/etc/init.d/pppoe-guard stop
```

WAN down/up 并非原子操作，上线失败可能需要人工恢复。不要强制覆盖软件依赖。

## 测试及维护 / Validation & maintenance

| 验收项目 | 状态 |
| --- | --- |
| 守护进程模拟场景 | 46/46 通过 |
| 安装包与迁移测试 | 8/8 通过 |
| RPC 测试 | 14/14 通过 |
| 浏览器界面、可重复构建及校验 | 通过 |
| dev-2 初步真机监控验收 | 完成 |
| RC4 真实故障自动恢复验收 | 待实际运行验证 |

项目以真实运行证据为依据维护，不修改原生 pppd、netifd、LCP 或网络配置，不为假想故障增加不必要的复杂度。

发布包以 `v1.0.0-rc4` 标签为准；`main` 为已发布 RC4 的维护基线，`dev` 用于必要的后续修复。单纯 README / docs 修改不触发完整 CI；代码变更仍执行完整回归测试。同一分支的新 CI 可取消过时运行。日常 CI 仅具备只读仓库权限，不自动发布；新的 Release 须另行明确授权。旧候选 `release/rc4` 保留历史，不再参与 CI 或发布。

## License

[MIT](LICENSE)（仅独立实现部分 / independent project implementation only）。
