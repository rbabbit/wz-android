# Retained authoring references

`compact-production/build.py` and `compact-preview/data_adapter.py` are the current original authoring recipes, retained for review. Paths resolve relative to the original site's compact-preview, library, stage2, stage3 and compact-production directories. Those original source catalogues and templates are not reconstructed by this small Git directory; do not treat these two files as a standalone portable build.

The production r2 package was frozen from the verified previous website package and only three explicit metadata documents were replaced. Byte-exact outputs are in `../public/hub-data.json`, `../public/data/release.json`, and `../public/records/sources/index.html`. The complete deployable tree is the pinned r2 ZIP and file manifest.

`release-overrides/release.json` and `release-overrides/hub-data.json` preserve the current authored JSON inputs. The large source-record input is represented by its full canonical published document at `../public/records/sources/index.html`; `override-inputs.json` pins both authored and published hashes. Formatting/line endings differ between authored overrides and package outputs, while the release JSON values agree. No app/game data, screenshots or catalog rules were regenerated for the download-version update.
