# Startup repair143

Scope: fix reported Towers/Campaign launch regression; audit all shared game launchers and check startup on the delivery APK. Include the previously deferred obsolete Vanilla preference fallback in this next version. Local delivery only; new publication requires authorization for this build.

Reproduced exact published142 Greenhaven hang with no native frames. Console: TypeError this.setStatus is not a function. VTOL prepare loses the Module receiver while forwarding monitorRunDependencies. The retained initializer is forwarded the same unsafe way. FFA/Challenge/Duel/Survival have their own correctly bound monitor wrapper; Towers/Campaign use the original directly. Quick and Maze share the Towers launcher. MP initialization is separate.

Checks: original callbacks from all six HTML launchers retain Module receiver, arguments and return values; native initialization and filesystem adapter still run. Preserve engines/data and native game state. Exact APK startup/screens for Towers, Campaign, Quick, Maze, Survival, Duel, FFA and Challenge; private MP smoke if needed for its separate initialization. No research/production/wave suites. Preferences: unset and removed/invalid styles choose Command Wheel, explicit Original remains selectable. Preserve saves/media/owned states and earlier APKs; owned5562 only.
