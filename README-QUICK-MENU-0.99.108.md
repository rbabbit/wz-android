# Quick Game menu test 0.99.108

Local normal demo-ad APK only; no publication. Previous APKs, complete archives and saved app data preserved.

Quick Game Command Wheel only: Menu replaces the main wheel at the same position with Save, Music, Rewards. X or Android Back from this menu restores the main wheel. Native tier thresholds remain W3/W5/W8; all unlocked tiers have amber labels/icons, selected tier retains its wedge. Remove Intelligence parent Menu and centre HQ health on wide layouts.

Save uses the engine F7 QuickSave and IDB filesystem flush, verifies the saved Quick Game session and records a single checkpoint. Reopening the same level offers Continue saved game or Start new game; Continue sends native F8, restores the saved world/state and refreshes the new document session. The latest QuickSave is shared native storage; another mode saving over it invalidates the Quick Game continue offer rather than loading the wrong scenario. No portable multi-slot save feature is claimed.

Music uses existing map soundtrack settings and playback. Rewards shows the real existing crystal balance and stored inventory; no new Quick Game purchase/application economy was introduced. Existing other-mode menu handlers remain.

Validation: JavaScript syntax, Android compilation and retained signing identity checks. Headless Chrome component checks use the exact APK assets with a mocked Quick Game adapter: three menu items, popup suppression, repeated X/Back restoration and W3/W5/W8 availability transitions. Save component tests mock the filesystem/input: storage and identity failures must not report success; load handler retains wave, quotas and timer. These are NOT native gameplay checks.

The owned emulator5562 rejected the APK with INSTALL_FAILED_INSUFFICIENT_STORAGE. OS cache trimming did not resolve the space shortage; no repeated large transfers or destructive app/data recovery. Exact APK gameplay, real F7/F8 persistence/resume, audio playback and native Rewards dialog remain UNVERIFIED. No other emulator or physical device used. Testing capped at 25 minutes.
