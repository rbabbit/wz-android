# Warzone 2100 Android 0.99.125

This release includes all changes since 0.99.119.

- Multiplayer waiting room: more space for chat, parchment/olive styling, five changing original artwork backgrounds, compact Map/Options icons, and the map name next to the logo. Ready and Leave stay visible on mobile.
- Slots: replaces TA/TB team controls with a clear Slots section showing Slot1, Slot2, etc. The small themed picker scrolls by touch and respects host restrictions. Decorative red/orange underlines no longer overlap the controls.
- Multiplayer interactions: native Quick Chat categories, typed chat/Send, retained drafts, slot movement, spectating and the collapsible player list. Host permissions remain authoritative.
- Game browser: player name, Hide empty and Refresh moved into the footer. Refresh requests a fresh room list. Hide empty displays confirmed positive advertised occupancy; unknown counts remain available with the filter off. Advertised occupancy may include AI.
- Multiplayer gameplay: Campaign-style main/menu wheels, cleaner header and retained map title. The extra minimap frame is removed across the shared Command Wheel UI; native radar and North remain.
- Maze Escort: compact tier/defence controls, touch scrolling and corrected Intelligence/build-picker overlap. Crystal Skirmish: structure-loading corrections.
- Settings: Music and In-game UI are together; redundant Exit/In-game UI home buttons removed. Original home game-mode artwork and layout retained.

APK: Warzone-2100-Android-0.99.125.apk
Version code: 95000225
SHA-256: 91d5e260f0e152bfb81fd941f53bfd9cc556a6dc27ecccb9f935b4ae9e66c149

This is the exact normal demo-ad APK delivered for testing, signed with the retained identity. Focused emulator/private-host checks covered room interactions, slot movement/locks, scrolling, Refresh/Hide empty and the live MP wheel. The last125 room-only change passed21 focused checks. Physical phones and all maps/modes were not comprehensively retested. See the included per-change QA records for precise limits.

Complete matching source is supplied as a ZIP on SourceForge and as two numbered binary parts on GitHub (individual GitHub assets must remain under2GB). On GitHub, download both source parts and Join-Source.ps1 into one folder; run the script to verify/recreate the complete ZIP. Automatic GitHub source downloads may contain existing Git LFS pointers. SHA256SUMS.txt gives the complete archive and individual part hashes.

Previous versions are retained. No Google Play/AAB release is included.
