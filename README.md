# Tech@Home Climate V1.0.0 — Stable source baseline

Independent, read-only Home Assistant integration for HVAC monitoring by system rather than room. No service calls to source equipment. Stable source promotion approved by the maintainer on 2026-12-14.

## Installation
Download the source archive of branch `main`, copy `custom_components/techathome_climate` to `/config/custom_components/techathome_climate`, restart HA, then add Tech@Home Climate in Settings → Devices & services.

Create native labels such as Piso Radiante, Ventiloconvectores and Ar Condicionado and assign them directly to the respective climate entities (not devices). In the integration's options, choose Add system, enter name, label, icon, active-count option and display order. Repeat and select Save changes. Changes are staged until saved and cause a configuration-entry reload. Use Edit or Remove to manage systems. No fixed system names or area assignment required. System IDs are UUIDs; label IDs survive label rename. Reassign a new label if an original label is deleted. Do not label master/group climate entities alongside their constituent zones. Entities carrying labels of multiple configured systems are excluded from all affected systems and flagged as conflicts.

## Home Card contract
One sensor per metric per system. Entity IDs are based on immutable system UUID, not display name. Discover by attributes rather than guessing IDs:
- scope: system:<uuid>, system_id, system_name, icon, order, show_active_count
- tone: neutral, heat, cool, idle, fan, dry, error
- members, conflicts, label_id, label_missing
- status sensor: Portuguese summary, including unknown activity/partial availability and conflicts.

Metrics: total, enabled, active, heating, cooling, drying, fan, defrosting, preheating, idle, off, unavailable, unknown_action, mode, status, availability_percentage. Binary active is true for confirmed activity, false if no activity and all zones known, unknown if no confirmed activity and incomplete evidence. Mode reflects enabled zones only (mixed if different); off if any off and no enabled zones; otherwise unknown. Total counts eligible non-conflicting zones. Enabled includes active, idle and unknown_action; total equals enabled + off + unavailable. Active is reported HVAC activity, not independently measured energy use. Off overrides stale action. Missing action is not interpreted as heating/cooling. Empty systems remain visible in HA; Home Card should hide them if no configuration error. Sort by order then name.

## Validation
See LAB_TEST_PLAN.md. Run python -m unittest discover -s tests -v (pure model). HA installation, options setup, heat/idle/off transitions, cooling, dynamic discovery and Home Card V0.2.4 were confirmed in LAB. Full lifecycle, restart, conflict and HACS installation checks remain unverified. See [acceptance report](LAB_VALIDATION_1.0.0.md). The minimum HA version in hacs.json is a proposed LAB baseline (2026.11.0), not a verified compatibility range.
