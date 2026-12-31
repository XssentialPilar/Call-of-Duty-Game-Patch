# CoD1 button artwork

[Controls.ai](Controls.ai) is the Illustrator master with one layer per controller and a final layer for the chord separator. The shapes and outlines are editable. The design reference in `original` comes from the existing BO1 NEXO prompt pages, which credit Kenney Input Prompts 1.5A (CC0). The game uses the exports under `finished`.

The game builds from the checked-in PNGs. Adobe applications are required only to change the design.

## DualShock material and control variants

The DualShock 3 row uses matte graphite caps, a convex rubber stick and separate Select and Start shapes. Both DualShock 4 revisions use darker satin caps, a raised stick rim and the SHARE and OPTIONS keys. Check the face symbols, shoulders, stick clicks and directional keys together against both sky and shadow. The DualSense rows keep their separate Create and Options artwork.

## Adobe workflow

1. Make an output folder for the master and intermediate files. Use a new folder for a new revision.
2. In Illustrator 2025, run [Controls.jsx](Controls.jsx) with the ExtendScript global `PAD_OUTPUT` set to that folder. The script uses Arial Bold and Franklin Gothic Demi Condensed, converts legends to outlines, centres painted bounds, checks the clear area and exports `Controls.ai` and a transparent 4096 × 4608 PNG. For hand edits, save the edited master and export the whole artboard at 200% with transparency and antialiasing to `Controls2x.png`.
3. In Photoshop 2027, run [Export.jsx](Export.jsx) with the same `PAD_OUTPUT` and `PAD_FINAL` pointing to this directory’s `finished` folder. The script renders the smaller levels separately from the 128-pixel sheet. The preview matte is applied only after all transparent files are saved.
4. Run [Proof.jsx](Proof.jsx) in Photoshop with the same two globals for a layered PSD and a labelled PNG. These proof files stay outside the game.
5. Run the [normal build](../../docs/BUILD.md). The packer reads BGRA bytes from the exports and changes row order for TGA. All artwork, filtering and resampling are done in Adobe. The renderer picks the closest size on a logarithmic scale and centres the square on physical pixel boundaries.

## Layout checks

Each row has 16 physical controls. The first four are south, east, west and north. Button positions remain consistent even when a different controller prints a different letter at that position. The full-size grid is 2048 × 2304, including the separator row. Keep at least nine empty pixels on every side at 128 pixels. Opposite transparent margins may differ by at most one pixel.

The build checks for repeated buttons within a row, malformed dimensions, cell overlap, incorrect UV selection and changes to exported pixel values. Native menu checks cover the three layouts, all language slots, the face-button preview, the guide and the mission/server prompt. Small text, unusual display scaling and the appearance of a specific game font still warrant an in-game review.
