# Warzone Android language resources

`warzone-upstream/*.po`, `warzone-upstream-guide/*.po` and the retained `warzone-upstream-i18n.cpp` come from the existing Warzone source at `/home/punkech/wz-blueprint-20261107/source`. Original translator credits and PO headers are retained. These are Warzone project translations, under the upstream project's applicable GPL licensing; see the bundled original Warzone notices/source licence.

`warzone-languages.json` records the native language identifiers separately from catalog filenames. They are not interchangeable: for example `cs_CZ` uses `cs`, and `ko_KR` uses `ko`. The retained Serbian PO filename is `sr_CS`.

`mobile-labels.tsv` and `mobile-navigation.tsv` are additional Android-interface translations. They cover the same catalog set, rather than adding French alone. These supplemental translations have not received native-speaker review.

Run `python tools/build-language-catalogs.py` to regenerate the offline JSON resources. Native engines and their MO files are not rebuilt or changed. Empty and fuzzy upstream translations use English fallback. Native component/catalog IDs, save keys and network messages must never be translated in place.
