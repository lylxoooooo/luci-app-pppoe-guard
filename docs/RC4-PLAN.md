# RC4 Lightweight development plan

## Milestone 1: single-page LuCI
- Compact service state and IPv4/IPv6 connectivity, recovery count.
- Native LuCI settings on the same page; advanced parameters and targets in inactive tabs.
- No raw diagnostics, per-host tables or automatic log fetching.
- Complete bounded log download on explicit request.
- Preserve firmware, session, manual disconnect, recovery trial and retry safeguards. This stage does not modify recovery decisions.
- Development package version is distinct from RC3; do not release it.

## Milestone 2: runtime simplification
- Native PPPoE first, no LCP or netifd changes; no scheduled forced reconnect.
- Use the four validated website domains; normal ICMP evidence, bounded TCP/443 confirmation only as necessary.
- Keep source/interface binding, distinguish unknown from failure, require sufficient recent independent evidence before acting.
- Reduce redundant cache and per-target state handling without interpreting DNS failure as WAN failure.
- Preserve manual disconnect, active dialing, auth error, logging, cooldown, lock and retry protections.
- Measure full-cycle latency and resource use; choose timing defaults from tests, not assumptions about factory scheduling.
- Verify ordinary native recovery, both outage modes, DNS/CDN changes, partial stack failure, configuration changes, upgrades and real hardware behavior.

No release until CI and hardware qualification. Historical RC3 source checksums and reports describe the imported baseline, not the dev branch.

## Milestone 2 implementation (dev-2)

- Compact per-stack readiness evidence; remove per-target historical counters, timestamps and periodic TCP checks.
- Normal qualified rounds use ICMP. On no positive evidence, run TCP/443. Both healthy and suspect evidence remain bound to WAN.
- Second consecutive failed round is the final fresh confirmation. Recheck WAN session, source, DNS cache age, configuration and manual-disconnect state before and after durable intent logging. Stale results block recovery.
- Keep prior native-link-exit evidence, no active pppd, cooldown, retry budget and journal semantics.
- Fresh-install defaults: startup 60s, settle 30s, native grace 60s, interval 15s, two failed rounds. Keep existing settings on upgrade and reset to monitor. These are candidate values, not measured factory timings.
- Added regression scenarios for transient loss, single-site failure, manual-disconnect race and each independent recovery switch. Normal healthy probe count and absence of a third full fault round are checked by the fixture.
- Existing mock suite and package/browser tests must pass. No measured real-world recovery latency or hardware qualification yet.

## Milestone 3 (dev-3)

- Fix the missing shell PID expansion in stale-online incident IDs; add recovery-intent format assertions to the existing mock scenarios.
- Widen desktop content to 1280px and compact desktop spacing; test actual desktop width and retain mobile overflow and dark-theme checks.
- Bump package, daemon and RPC version consistently. No change to probe, decision, WAN action or upgrade qualification policies. CI and controlled hardware qualification remain required; historical dev-2 artifact records remain unchanged.
