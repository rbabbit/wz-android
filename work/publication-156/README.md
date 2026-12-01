# Warzone 2100 Android 0.99.156

This release fixes construction lines stopping after the first building. Lines use the native building geometry, and blocked line sites stay available for Retry while later valid sites can continue. Selecting a building hides the catalogue; accepting a site or line brings it back with the same category, scroll position and constructor group. Constructor confirmation, Back and cancellation are guarded against late replies.

Includes the accumulated interface updates since144: native model previews, building clearance, larger build cards with saved menu-picture sizes1–10, the full-screen Settings layout, research layout refinements and unit controls. Quick Game and Maze keep their own native placement quotas and controls.

The exact signed APK was tested in the owned emulator through real FFA/Towers line completion, compact/wide menus, constructor confirmation, movement/Stop, Quick Game quota changes and Maze placement/convoy movement. No units or progression were seeded. Live multiplayer remains unverified because the earlier private desktop4.7 fixture had CRC synchronization failures; no claim of full multiplayer verification is made. Full missions and public networking were not replayed.

Existing cached game data is reused. Saved lines already queued with the old spacing keep their original coordinates and should be cancelled and replanned.

## Downloads and source

- [Signed APK on SourceForge](https://sourceforge.net/projects/warzone2100-andriod/files/0.99.156/Warzone-2100-Android-0.99.156.apk/download)
- [Signed APK on the VPS](https://wz2100.uk/downloads/warzone/warzone2100-andriod.apk)
- [GitHub release](https://github.com/rbabbit/wz-android/releases/tag/v0.99.156)
- [Matching source code on GitHub](https://github.com/rbabbit/wz-android/tree/v0.99.156)

The large complete source ZIP is not uploaded for this release; use the GitHub source link above. No Google Play submission is included.

APK: Warzone-2100-Android-0.99.156.apk  
Version code:95000265  
Size:294177606 bytes  
SHA-256: `46f1961fc353b06382f23a40a9153d545a77b38bcda97a3fb21927a5ee8d0b72`
