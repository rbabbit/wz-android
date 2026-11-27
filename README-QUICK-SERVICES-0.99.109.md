# Quick Game services 0.99.109

Local normal demo-ad APK. No publication, GitHub or update-feed changes. Older APK/source preserved.

Saved Games footer opens a separate Quick Game archive list with load/delete. Save captures the native QuickSave folder, validates the actual saved Quick Game session/wave and stores the existing atomic/checksummed private ZIP archive. Loading launches the matching level and hydrates the archived native files before F8. Other modes keep separate stores. Native wave timing/quota rules unchanged.

Music accepts quick-towers mode and uses its actual map soundtrack, existing ON/OFF preference and playback. The old mode-validation exception produced Music unavailable. Quick Game wheel music controls use Oswald/amber styling.

Rewards opens the existing shop. Purchases go to stored inventory for supported Waves/Survival/Challenge modes, as the user explicitly selected. Stored count shown; Quick Game does not equip or apply these boosts. Existing economy/prices and other mode handlers unchanged.

Fixture: owned5562 only. Original userdata preserved and separately backed up before attempted expansion; Windows image tooling rejected large raw conversion. Temporary clean userdata was used on the same owned AVD to install the exact normal APK. Original app data was not wiped. Exact APK installed successfully; footer Saved Games and empty list screens observed. Fresh fixture WebView134 lacks SharedArrayBuffer, blocking native launch. A newer cached WebView provider was found; further native tests require the requested time extension. This is a fixture failure, not a Quick Game gameplay defect. No native save/load, audio playback or stored-purchase pass claimed yet.
