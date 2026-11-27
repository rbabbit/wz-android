# Campaign wheel 0.99.111

User approved the paired Campaign main/menu mocks, with Return to main menu excluded from the menu wheel. Scope: Campaign Command Wheel only. Seven main actions (Menu, Build, Manufacture, Patrol, Units, All Combat, Research), five menu actions (Save game, Orders, Players, Music, Help & controls). Menu replaces main disc in identical bounds; X/Android Back restores main. Remove header Save/Menu, preserve campaign title/branding, selection, native game rules and Original UI. Preserve all earlier local APKs/source and original userdata. No publication/AAB/feed/GitHub app-code changes.

Reproduction: user's three actual Campaign screenshots show six-action main wheel, header Save/Menu and right rectangular menu. Owned temporary5562 initially lacked Campaign media; normal in-app download completed and videos are ready. No gameplay seeding. Known SwiftShader compressed-array terrain failure read from retained runbook before work.

Checklist before delivery:
- Identify Campaign mode without changing Quick Game/Maze/FFA/MP.
- Seven/five wedge geometry and full wedge hit regions agree; all labels legible, no duplicate wheels or header controls.
- X and native Back return to main repeatedly with input restored; child panel parent returns to correct wheel.
- All five Campaign menu actions open actual handlers; save/list path and close keyboard; no Return entry.
- Focused Build/Manufacture/Research/Units/All Combat/Patrol smoke and actual native selection/movement orders after returns.
- Phone/wide and compact viewport clipping checks on exact normal delivery APK.
- Narrow Campaign SwiftShader fallback: effective startup configuration survives config rewrite and visible terrain confirmed; leave real phone compression choice unchanged.
- Compile/signature, exact installed APK hash, complete matching source package after required checks.

Test setup/recovery counts inside maximum one hour from15:51:42UTC to16:51:42UTC. Finish earlier when relevant checks pass; stop at cap and report gaps unless user explicitly extends.

User added Campaign setup right-panel narrative during work: full supplied THE PROJECT / YOUR MISSION / THE CAMPAIGN / YOU ARE IN COMMAND copy, NASDA expanded at first mention, readable existing Oswald styling and scrollable content. Preserve media gate and footer; include setup top-to-bottom scroll and return checks in same original one-hour cap.

User added The_Project_Introduction.ogg: auto-play once on each opening of native Campaign setup; immediately stop/release on first touch/click (including scroll, empty surface and footer), key interaction, focus loss or detach. Reopening starts fresh. Bundle exact supplied audio; no looping/background narration. Verify native MediaPlayer state externally, not with product debug UI. Same original one-hour cap.
