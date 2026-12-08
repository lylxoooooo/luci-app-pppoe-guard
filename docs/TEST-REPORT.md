# PPPoE Guard RC3-1 测试报告

目标固件：Ao QWRT R26.12.06 时间修正版（此前获取的实际镜像及解包文件）。源码基准 RC2-1。测试均为本轮在容器实际执行；未访问用户路由器或执行 ARM64 目标二进制。

## 1. 守护进程 41/41

BusyBox ash 执行实际守护脚本，绝对路径重定位；模拟 UCI、ubus、ip、ping、ucode、nslookup、时间等。一次全量运行超时，未计为通过；随后四批分别执行并得到 9/9、13/13、12/12、7/7。全部场景名：

| 批次 | 实际通过场景 |
|---|---|
| 9/9 | healthy, stale, native, dns_outage, dns_only, dns_expired, dns_partial, cdnchange, alternate |
| 13/13 | native_normal, native_active, manual, pending, auth, noevidence, boot_offline, monitor, unqualified, mismatch, icmp_only, partial, ipv4only |
| 12/12 | routeunknown, v6unavailable, bindunknown, same_provider, logfail, retries, upfail, uncommitted, carrier, pause, dns, invalidstatus |
| 7/7 | sourcechange, sourcelost, sourceambiguous, sourcedeprecated, wrongv6route, duplicate_dns, dnsfake |

关键结果：正常联网、手动断线、认证失败、正常重拨、单协议栈异常、ICMP 受限、DNS 单独失败、部分解析失败、缓存过期、CDN 地址变化、备用地址可达、重复 DNS 地址及伪 IP 均未触发主动操作。模拟真实双栈假在线 / IPv4 单栈假在线产生一次 down/up；原生重拨停滞产生 up；完整近期缓存配合真实模拟数字探测失败也产生一次 down/up。达到次数限制、持久日志故障、不明绑定、地址变更等保护不放宽。正常轮 TCP 跳过时历史结果仍保留。所有调用是测试桩，不是实机 WAN 操作。

## 2. 日志 RPC 14/14

实际 RPC shell 在重定位环境执行，JSON helper 和 UCI 模拟。注册、状态字段允许列表、超过 1 MiB 导出快照、分块重组字节一致及最新数字地址诊断详情、拒绝非法令牌/索引、越权方法拒绝、维护暂停/解除、恢复中禁止清空、清空不解除锁、固定服务重载均通过。

## 3. 浏览器渲染

Chromium + Playwright + LuCI DOM/RPC 模拟 + 目标 Design CSS；8个域名行、每栈3列表头、ICMP/TCP 状态与时间、TCP 跳过后保留历史、过期、路径未知、未检测、桌面/手机无横向溢出、深色配色、日志筛选、浏览器实际模拟文件下载、设置页 wrapper 均通过。真实 LuCI form 与路由器 RPC 未在该测试执行。预览为混合状态测试数据，不是用户路由器当前状态。页顶调整是否完全解决固定导航遮挡需真机验证。

## 4. 安装与工程检查 8/8

测试脚本运行真实 postinst（重定位 UCI/服务模拟）：旧默认列表迁移、自定义列表保留、重复升级幂等、首次安装、离线镜像根不执行服务、确定性构建、包内父目录顺序与文件字节/权限、control 版本与依赖数量均通过。包内19个显式父目录、13个文件；15/15声明依赖在目标固件实际 opkg 软件包清单中存在。未运行目标 opkg。源文件 decision.sh 与 RC2 字节相同。

## 5. 实际验收与边界

用户此前 RC2-1 真机日志表明 IPv6 来源路由修复有效，原始 DNS IPv6 基线不足；四个网站已通过用户线路初步双栈 ICMP 及 TCP/HTTPS 筛选。此测试不是 RC3-1 实机运行。实际 nslookup、接口绑定、CDN/缓存长期行为、原生重拨、自动恢复及主题需实机验收。缓存采用固定300秒而非读取实际 TTL；只有完全失败且近期完整缓存、现有基线和实时数字探测等条件均满足才考虑恢复；失效则保守观察。返回地址过多未验证完视为未知。网站独立不意味着 CDN/运营商路径完全独立。非原子 down/up 风险仍存在。首次安装和升级默认仅监控、资格未确认。未修改用户路由器。
