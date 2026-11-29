Source/screenshot-confirmed language issues before edits:
- Native translated names coexist with hardcoded English app controls/descriptions.
- Android Home/setup/dialogs and mode-specific HTML need the same language source.
- Offline startup recreates config and drops language; MP uses a separate config.
- Keep catalog identity, gameplay/protocol strings and user/native names untouched.
- Reuse all upstream locales with their own missing-translation fallback, not French-only.
Checks: catalog/locale parity, source syntax, focused language-switch rendering, APK compilation/signature. No broad gameplay suite.
