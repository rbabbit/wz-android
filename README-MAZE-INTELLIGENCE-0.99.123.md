# Maze Intelligence overlap — 0.99.123

The Maze Command Wheel picker forced `display:grid!important`, overriding the
ordinary rule that hides it when Intelligence opens. This exposed clipped build
rows, selection highlights and info buttons through the native preview aperture.

A Maze-only rule now hides the picker, with sufficient CSS priority, throughout
the existing Intelligence opening/open/closing lifecycle. It does not remove or
rebuild the picker: its selected item, stock, tier and scroll position remain in
the existing DOM and become visible again when Intelligence finishes closing.
The native preview geometry and rendering are unchanged.

Version0.99.123/code95000223. Local normal demo-ad APK and matching complete
source. The122 fallback APK/source are retained. No publication or feed change.

**No tests, emulator run or live visual verification were performed, as expressly
requested by the user.** APK compilation/signing and delivery packaging are not
runtime verification. The user must check this build on their phone before any
claim that the screenshot issue is resolved in operation or any publication.
