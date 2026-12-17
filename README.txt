GIFT BOX  /  Fitted pair of inserts
All measurements are millimetres. Choose either standalone CAD file.

CUSTOM SIZE
Measure the gift including its own lid. Enter outside width X, depth Y and upright height Z. Defaults are 65 x 65 x 18. Minimum gift is 24 x 24 x 4. Keep at least 12 mm of border. Check the bed size for large gifts.
Border (Padding in OpenSCAD) reserves 20 on each side at the closest wave. Closed height targets 50 excluding the bow and grows to accommodate tall gifts. The body height rounds to a 0.20 first layer and 0.12 subsequent layers. Pocket clearance is per side. The upper pocket has extra clearance for lateral movement of the two inserts.
Use the Open, Upper fitted, Section and Exploded views to check the stack. The ivory gift and black velvet are preview items only.

PYTHONSCAD 1.2.2
Open gift-box.py and show the parameter panel. Edit Gift XYZ in 02 Sizing. F5 previews. Set F6 export to All or Inserts and press F6. Look for gift-exports beside the saved script, or set an absolute writable Output folder. Use a fresh folder for each size. Use gift-box-base.3mf and gift-box-lid.3mf for grouped parts. The -native alternatives contain the same shapes. The generated files need slicer settings. The prebuilt H2D folder applies only to the example.

OPENSCAD
Open gift-box.scad. Edit GiftXYZ in Customizer or source. F5 previews. Select one printable Part at a time, F6 render, then export STL or 3MF.
  base and base_ribbon together form the bottom
  cap and ribbon together form the lid
  inlay is optional if text is enabled
  ribbon_plate and bow_pair are separate white jobs
  lower_insert and upper_insert are separate white jobs
Import aligned parts of each two-colour object together as one multipart object. Keep their common origin and assign filament by part. Turn AutoPosition off to use the manual ribbon offsets. Check placement if combining text with the cross. Use assembled only for viewing.

DEFAULT H2D EXAMPLE
Print the five numbered jobs at 100%. Optional files are alternatives or spares. Check 0.4 nozzle, 0.12 layers, 0.20 first layer, Arachne, two walls, normal slicing, supports off and correct filament assignments in Bambu Studio. The 3MF files contain geometry and settings hints, no sliced toolpaths. Inspect the wall paths before printing. Use 8% gyroid and six top layers as a starting point for the deep lower tray.
01 and 02 use a red shell and white inlay. The lid prints outside face down. Glue four long strips on the base flats below the lip and four short ones on the lid flats. Join the bow halves flat side to flat side and glue over the cross.
04 and 05 print white, flat backs on the bed, pockets facing up. Use both new inserts as a matched set. The previous single insert sits too high. Place the lower insert inside the base and seat the gift in its 12 deep recess. The upper insert covers the remaining 6. Center one 51 x 55 black velvet pad inside the upper recess, away from both finger holes. Invert it over the gift. Leave the lower insert bare white. The design allows 1 total for velvet and adhesive, 0.4 above the gift and 0.32 between the upper insert and lid. For a different size see the CAD console for the pad cut. Set Velvet or Upper velvet to zero if omitted and regenerate both inserts.
Dry-fit before gluing. CAD geometry checked, physical fit and slicer behaviour untested.
