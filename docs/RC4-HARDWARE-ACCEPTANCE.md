# RC4 dev-2 真机验收 / Hardware acceptance

> Historical dev-2 monitor-only procedure. For public RC4 automatic trial settings, see [RC4 release notes](RC4-RELEASE.md).

## 当前候选构建

- Source commit: [1041fed](https://github.com/lylxoooooo/luci-app-pppoe-guard/commit/1041fed31120b20a4b3a81b3e9a37f5e176eafaa)
- [GitHub Actions run 48067469850](https://github.com/lylxoooooo/luci-app-pppoe-guard/actions/runs/48067469850): success.
- Artifact: `pppoe-guard-rc4-development-ipk` (temporary Actions artifact, not a Release).
- IPK: `luci-app-pppoe-guard_1.0.0~rc4~dev-2_all.ipk`
- SHA256: `f72894788611fd27a491725410e7ee9e3891f35b5c1761831c6275f6c9302220`

CI passed 46 daemon mock scenarios, 8 packaging/migration checks, 14 RPC checks, JavaScript/shell syntax checks, and the mocked Chromium UI/download test. Repeated builds were byte-identical on the CI runner. This does not certify real ucode socket behavior, the target LuCI runtime, actual opkg installation or automatic recovery on hardware.

## 1. Read-only preflight

Target: the audited Ao QWRT R26.12.06 time-fixed build on xiaomi,be18000, kernel 6.6.47, build epoch 1796569757. Other firmware is not qualified for automatic recovery. Work from a local wired LAN during a maintenance window. Keep the current working IPK and a copy of the existing plugin configuration outside the router before upgrading. Do not publish WAN status dumps, network configuration or unreviewed logs.

```sh
cat /tmp/sysinfo/board_name
uname -r
cat /etc/sbe-build-epoch
opkg list-installed | grep '^luci-app-pppoe-guard '
for p in luci-base rpcd procd uci ubus jsonfilter jshn busybox ucode ucode-mod-socket ip-full flock coreutils-timeout coreutils-base64 ppp-mod-pppoe; do
  opkg status "$p" | grep -q '^Status: .* installed$' || echo "MISSING: $p"
done
df -h /overlay /tmp
```

If the target differs or any prerequisite is missing, stop and review; do not bypass dependencies or the firmware check. Download and unpack the artifact on a computer. Transfer the IPK and SHA256SUMS to /tmp, then verify locally:

```sh
cd /tmp
sha256sum -c SHA256SUMS
```

## 2. Monitor-only acceptance

Only install on the intended test router with a rollback package ready. Do not enable automatic recovery or hardware qualification at this stage.

```sh
opkg install '/tmp/luci-app-pppoe-guard_1.0.0~rc4~dev-2_all.ipk'
uci -q get pppoe-guard.main.mode
uci -q get pppoe-guard.main.qualified
```

Expected: `monitor` and `0`. Installation does not request a WAN restart; it starts the guard and reloads rpcd. If mode/qualification differ, stop the guard and investigate. Upgrades preserve existing settings except for the explicit migration of old shipped numeric targets and the monitor/qualification reset. The shorter timing defaults are for fresh installation; review the advanced tab if needed.

Verify the single LuCI page, PPPoE session continuity, IPv4/IPv6 connectivity and log export. Check that recovery count does not increase and no ACTION intent appears during monitor-only operation. Observe ordinary native reconnection, ideally the natural ISP session expiry rather than deliberately interrupting a working connection. Record actual probe duration and resource usage; the mock clock is not a performance measurement.

## 3. Controlled recovery acceptance (not yet approved)

After reviewing monitor-only evidence, validate source/interface binding and actual target ucode behavior, manual WAN down, active native dialing, partial-stack loss, DNS-only loss, both outage paths, and retry/cooldown behavior in a controlled test environment. A test on a production WAN is not implied. Do not intentionally induce a fault without a recovery path and explicit test approval. Two essential success criteria: request native WAN up only on genuine stalled redial, and recover genuinely stale online sessions without touching a reachable connection.

## 4. Rollback

If the candidate misbehaves, stop only the guard:

```sh
/etc/init.d/pppoe-guard stop
```

Remove the candidate and restore the previously saved package/configuration only in a planned maintenance window. Do not use forced dependency overrides. Restore monitor-only mode and qualification 0 before starting the previous version. Export logs locally first if available, then review/redact before sharing. The guard must never modify native PPPoE configuration.

No stable release, production automatic-recovery approval, or measured recovery-speed claim until hardware acceptance is complete.
