# Reported issues and focused checks

- Reproduced Rewards > Defences crash: RewardCatalog.get("") in render after setCategory clears selectedId. Check all four categories repeatedly and preview selection.
- Reproduced black update dialog with dark body/actions. Check checking/result, Check again, Close and reopen.
- Repeated brand/title/Back/photos and footer reserve screen height. Remove shared subpage chrome and reserved height; keep Home intact. Check main/nested pages, compact phone and tablet, system Back and keyboard returns.
- Move Maps Saves/Refresh into body; retain gameplay actions.
- Guide primer constrained by max-height leaves blank width; use natural responsive aspect ratio.
- Empty save selection panel wastes width; collapse it when no valid saves exist.

Baseline release .88 APK and complete source preserved. Owned emulator5562 only. Maximum 900 seconds of testing; stage accounting in test-budget.json. No publication.

Compact1280x720 capture exposed the old minimum body scale pushing Play partially below the viewport. Fit structural body height to actual visible slot extent and keep scrolling inside genuine readers/lists. Recheck compact Play controls on the final APK.
