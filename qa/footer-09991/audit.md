# Footer implementation checklist

Before edits: inspected the actual 0.99.90 Campaign screen in owned emulator5562 (`before-campaign.png`), the approved single mock, shared scene layout and all page Back callbacks. Source/Gradle snapshots retained here; the complete0.99.90 APK/source remain the fallback.

- Existing subpage rail is28dp high and content already leaves40dp below it. Preserve both dimensions and every page's content bounds.
- Add a compact dark-metal Back face inside that rail, warm ivory label and centred STRATEGY BY DESIGN text. Keep the rest of the rail free.
- Reconnect the page's existing Back callback, including nested Guide/Hub/About, missions, saves and mode-return paths.
- Check every shared page's appearance and footer navigation on the exact APK; spot-check compact phone and tablet proportions. Check keyboard/Back return. Keep testing below900seconds, including audit/install/recovery.
- Home keeps its existing navigation footer; settings/update dialogs keep their current controls. Gameplay HUD and engines are outside this footer-only change.
