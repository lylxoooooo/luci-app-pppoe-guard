# 原厂设计继承与实现追溯

依据此前原厂 rootfs.bin 静态分析和 Ao 目标固件静态对比。原厂脚本的实际调度入口未证实，新增代码授权未完全确认；因此独立实现，不直接复制、移植或分发原厂代码。

| 原厂参考 | PPPoE Guard 对应实现 | 取舍 |
|---|---|---|
| `/usr/sbin/pppoe-check` 多目标检测、任一可达不恢复、锁、ifup、日志 | `probe_stack`, `classify_stack`, `choose_action`, `execute_action` | 继承思想；增加双栈、TCP、健康基线、复核；不照搬 ifup（目标 ifup 含 network reload） |
| `/etc/init.d/wan_check`, `wan_check_status`, procd respawn | `/etc/init.d/pppoe-guard` | 自己实现周期调度；不声称复刻原厂实际调度 |
| `ppp.sh` 按错误类别重试 | 守护进程 `errorclass`, cooldown, attempt guard | 独立有限恢复与退避；原生重试参数不改 |
| `rp-pppoe.so` 旧会话持久化与 PADT | 无 | 属于底层 PPPoE 改进议题，不纳入独立 IPK |
| 原厂 WAN 检测程序中的公网 DNS IP | RC1/RC2 UCI 初始候选 | RC3 改为百度、淘宝、京东、腾讯网四个域名，更接近原厂脚本思路；不混同原厂其他守护程序的 DNS 地址 |
| QWRT netifd 接口状态 | `read_status`, `safe_config` | 严格识别 autostart/pending、错误类别、真实 PPP 设备；固定 WAN eth4 |
| 用户新增日志/导出诉求 | `log`, `pppoe.guard` RPC, `logs.js` | 独立设计；两层轮转、事件关联、分块固定快照 |

## 公开技术参考（仅参考接口语义，不复制代码）

- ucode socket 模块精确版本： https://raw.githubusercontent.com/jow-/ucode/1a8a0bcf/lib/socket.c — socket.create、setopt/getopt、非阻塞 connect、poll、error。
- netifd： https://github.com/openwrt/netifd — interface status / down / up；以目标固件实际运行行为为准。
- OpenWrt IPK 格式： https://github.com/openwrt/openwrt/blob/master/scripts/ipkg-build — 本项目自行使用 Python 标准库生成 gzip tar IPK。

## 目标固件身份

Factory BIN SHA256: `579f6325fdf8fcf886cbbf39ff50f06690dea82184a0280dc216f6261c3acded`。

目标 `xiaomi,be18000`、6.6.47、构建 epoch 1796569757。四个运行时关键文件的 SHA256 检查见源码 compat()。目标固件含 ucode 及 ucode-mod-socket（2024.07.11~1a8a0bcf-r3）、BusyBox、netifd、procd、LuCI、rpcd 等。最后静态核查未能证实 curl 支持 telnet，因此取消该实现，采用 socket helper；RC2 已在用户真机取得 IPv4/IPv6 socket 可达证据；RC3 新域名解析和调度仍待真机验证。

## RC2-1 修订

根据 RC1-2 真机源地址路由证据，IPv6 route get 添加 from；保持接口绑定及保守判定。没有改变小米原厂设计继承边界，不引入原厂闭源文件。

## RC3-1 修订

根据用户联通线路的初步双栈网站测试，更换默认目标为四家网站。使用 A/AAAA 动态解析、有限缓存、备用地址复核、独立站点组基线；取消 TCP53，保留 TCP443。展示历史 TCP 结果和时间，不用于恢复决策。仍不复制原厂代码、不改变底层 PPPoE，不声称完整复刻原厂调度。
