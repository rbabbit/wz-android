# Android multiplayer waiting room — screenshot and source audit

2026-11-28. Design exploration only. No app implementation, APK build or publication. Five independent mock images follow the displayed order in displayed-options.json. User references:01-user-android-room.png and02-user-pc-room.png. Existing Android Home image is a materials reference only; Home/mode placement is outside scope.

## Scope and evidence

The two supplied screenshots were opened directly and retained. Implementation inspected: app/src/main/assets/multiplayer/index.html, room-ui.js, room-ui.css, session.js, plus MultiplayerActivity and native lobby view. This is a screenshot/source audit, not an interactive or end-to-end live-room audit. No public room was joined, message sent, Ready/team state changed, game started or account contacted. No keyboard or network behaviour has been empirically verified in this pass.

## Flow findings

1. Connected waiting room — functional structure, weak visual balance. Android screenshot shows room/map title, Leave, map action, chat, roster, team, spectate, options and disabled Ready reason. Chat occupies most width while player names/roles/status are squeezed into a narrow sidebar. Adopt the established olive metal/parchment materials, larger roster area and readable phone controls. Do not copy the PC blue skin or desktop-sized controls.

2. Participants and spectators — clear native data boundaries, presentation needs grouping. Screenshot identifies two players and a spectator host. PC reference demonstrates open slots, separate spectators and aligned player rows. Current renderPlayers filters unoccupied entries and blinds other players when native blind=true; it derives occupied counts from maxPlayers. Concept open-slot placeholders communicate capacity only, not known native player IDs, positions, selectable team assignments or extra join permissions. Implementation must preserve blind-room privacy and existing local/host/AI/downloading/ready states. Do not infer missing ranks, ping, colours or moderation powers from the PC UI.

3. Map and match options — existing access works by code path; not live-tested. Map is a full-room overlay using generation/hash-matched native pixel data, with blind/unavailable/error states. Options are a read-only label/value list from the host snapshot. No editing controls are exposed for joined clients. Two-page concepts can group these more clearly, but must keep actual data/permissions. No invented EMAJ minimap or rules values were used in these mocks.

4. Chat and keyboard — supported source paths, phone layout risk. Current chat supports enabled, disabled and host-only modes, UTF-8 byte limits, IME composition, native-only incoming log with no optimistic local echo and bounded120-message history. Native/visual viewport resize preserves chat/roster anchors, Back first consumes chat focus before overlays. The design must preserve typed drafts, scrolling and these Back semantics, while adding page navigation without horizontal swipes stealing vertical scrolling or text-selection gestures. Large source screenshot does not establish actual phone-keyboard usability; verify after implementation.

5. Ready/team/spectate and leave — strong source confirmation rules; retain them. Requests are permission-checked, serialized and acknowledged against the same native room generation/revision. Ready is not successful merely when a command is accepted. Downloading and host restrictions keep actions disabled with a reason; current screenshot correctly says Waiting for all player slots to fill. All mocks retain this disabled state rather than offering a false Start action. Team and spectate use allowed native permissions, and leaving retains the existing session return/confirmation path. A new page must not reset draft, pending action or Ready state.

## Design/accessibility checks for the next pass

Use actual native state for all room content. Keep all participant lists vertically scrollable, separate spectators, and use text alongside colour/status indications. Retain at least44–48CSS-pixel targets at phone scale and clear disabled/pressed/focus states. Avoid tiny PC icon clusters. Re-evaluate10-player rooms, long names/maps, bots, blind rooms, host-only chat, download/pending/disconnect states, keyboard open/close, repeated Back and generation changes on the eventual selected implementation. Static mocks cannot prove any of these behaviours or accessibility compliance.

## Five mock outputs

Five independent landscape phone concepts were generated with the built-in image-generation tool using all three actual visual references (Android room, PC room, existing Android materials). Each is one proposed design; variants explore roster/chat split, paged room setup, horizontal roster, dark chat console and full-width player ledger. No implementation assets or mode screens have been changed. Exact displayed-number mapping and prompts are retained in displayed-options.json. Choose/refine before building; do not infer selection from generation concept names.
