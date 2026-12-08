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
