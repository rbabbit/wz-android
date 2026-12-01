# Local health/menu test

Real-app test update, version code 95000255. Existing 1x–5x unit sizing, including trucks and VTOLs, is retained. No gameplay stats or collision changes.

Top health bars default to two-second alerts when a visible unit enters medium or low health. Selection and further damage within the same band do not extend an alert. Healthy bars stay hidden. The saved **Always show health bars** switch enables persistent bars; turn it off to restore timed alerts. Available in Home Settings and each game's Menu > Help & controls settings. In-game changes apply without restarting the game.

Bottom weapon reload bars, muzzle flashes and firing logic are retained. Selected research cards use light text on a dark surface with an orange outline and orange power costs. The shared Command Wheel stylesheet also corrects selected menu button contrast.

All four retained native variants are relinked with only their display object replaced. Shared steering, MP networking, Maze convoy/400-tile support, unit scale objects, data tables, outputs and transport hooks are retained. No GitHub, VPS/feed, SourceForge or Play publication.

Focused evidence and limitations are in `work/health-menu-146/VERIFICATION.json`. Preserve prior APKs, saves and source archives. A later public update must use a version code above 95000255.
