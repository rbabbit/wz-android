# QA fixture correction

The first Campaign chrome assertion incorrectly scanned the entire accessibility tree. MainActivity retains the Home view behind its opaque Campaign page, so the hierarchy included Home-only footer controls although the captured Campaign image showed none. The actual screenshot was inspected. The resumed driver limits subpage assertions to the active WarTableScene; no product change was made for this fixture error.

Normal update installation was rejected with INSTALL_FAILED_INSUFFICIENT_STORAGE. The same-signer Android keep-data reinstall retained appId10229. Existing Towers saves dated25Nov12:54 and16:51 were observed afterward. No app-data clear, save deletion, wallet edit, seeded unit, purchase or public room join was used.


Further display/install checks produced Android input-focus ANR dialogs. This is real observed emulator behaviour, not a passing check. Normal force-stop/relaunch restored responsive input in the earlier candidate. Its root cause has not been established; no source fix for that ANR is claimed. A fresh UI dump now uses a unique output path and does not read the older retained hierarchy. A portrait tablet override left the activity letterboxed and did not stabilise, so that fixture was stopped; a directly configured landscape tablet viewport is used for the final check.
