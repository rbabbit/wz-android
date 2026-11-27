# 0.99.88 menu artwork

Approved references: the fifteen original 1672×941 PNGs retained in `qa/war-table-09985/approved`. The accepted responsive .87 Home artwork and layout remain the Home implementation.

The fourteen `wt_reference_*_088.png` files are unchanged copies of the corresponding approved subpage mocks. `ReferenceArt088` uses measured source rectangles for printed page headings, Back plates and Campaign/Maze illustrations. These are original reference pixels, including their lettering. Dynamic game text remains real native text. The Guide research primer, Hub decorative photos and Rewards Cannon Fortress blueprint use measured original reference rectangles.

Four blank shared raster materials were generated from isolated approved reference crops using the built-in image-generation tool. Each edit removed lettering/icons only, preserving the cream or orange plate, four screws, orange bottom stripe, or layered dossier paper and clip. Alpha padding bounds are recorded in `asset-bounds.json` and applied by the native and WebView material renderers. Generated files are copied into `app/src/main/res/drawable-nodpi`, so the app does not depend on the Codex generation directory.

| Material | Built-in generated output |
|---|---|
| Cream control | `01a2134e-1ace-7cd0-b5ea-a24f61aff13e/exec-b50b8d0c-f5ae-44be-820d-f068b80fa178.png` |
| Orange control | `01a2134f-50fd-7ea3-abaa-fb67ed30ae05/exec-74763c1d-30d1-44d8-8ccd-0914a29fbc99.png` |
| Dossier paper | `01a21350-3977-78c0-b402-50ce83b6b221/exec-ec1eb933-da4b-440d-8bd5-ef046920909b.png` |
| Dark footer control | `01a2134e-1ace-7cd0-b5ea-a24f61aff13e/exec-1edd9073-c026-4e24-8076-4d37cd082610.png` |
| Clean metal desk layer | `01a2127e-05f9-76a2-887b-30c21142d35d/exec-b289b80b-cae1-4d70-9d7f-58a3dc64d397.png` |

The clean desk edit used `home_responsive_desk_087.png` and removed the map, photographs, cup, pencil, clips and straps while retaining the same overhead worn olive metal and rim. It prevents props in the original Campaign/Maze illustrations appearing twice. It is used by subpages; accepted Home keeps its own original clean Home backdrop.

Native headings use the bundled Oswald face; paragraph text uses Courier Prime from the official Google Fonts repository. The font and OFL are bundled under assets. New native icons copy original Phosphor path data into Android VectorDrawables, with source URLs in `additional-icons.json`; the existing MIT notice remains in the legal catalogue.

Live map previews preserve actual map geometry and coloured starting-position markers, with a menu-only sepia treatment. They differ from the illustrative battlefield art in the mocks. Live rooms, matches, saves, wallet values, map names, locks and level counts use actual app data. No illustrative room or save values are presented as real state.
