
### THE DEPLOY PATH IS ALIVE AGAIN, AND THE EXPORT IS ONE COMMAND (Dec 18 12:5x, from the tilth lane)

The build comp-restore-fixed (4498083, main.gd sha256 5ce0fa5b, the fixed one - NOT comp-restore's a47f81be) is exported and
served: https://aeiouvcode.github.io/kin-living-pond/goldfish-godot-proc/index.html, build dd82b1d, main at 364dbb5. The
pale fish's result from it is CLAMP-LIMITED, not spring-limited: band 0.09 inside a 0.15 half-extent, so the clamp answers
part of the test.

WHAT MAKES THIS POSSIBLE FROM A SANDBOX, so the next person does not re-derive it:
- The Godot 4.3 export templates are installed at ~/.local/share/godot/export_templates/4.3.stable (1.7 GB, from the
  checksum-matched 4.3-stable release archive). They were not there this morning. The export is one command:
  `godot --headless --path . --export-release Web out/index.html` (the out directory must exist first - the exporter does
  not create it and says "Target folder does not exist").
- The push token is the vault item "aeiouvcode backup token", not the path deploy.sh expects; that script is still dead.
- LAND ON THE LIVE index.html SHELL AND SWAP ONLY THE BUILD NAMES. The served page carries a11y work the raw export does
  not: the no-cache meta, the pinch-zoom-allowed viewport, and touch-action scoped to the canvas. Exporting over it reverts
  all three. Copy the live index.html, sed g<old> -> g<new>, and correct the fileSizes in GODOT_CONFIG to the bytes actually
  shipped.
- CHECK THE HARDCODED LABEL. The page carries `build <sha>` as literal text that no rename touches; on this landing it still
  said 1a78340 while the page loaded dd82b1d, so the file and the claim disagreed until it was fixed in 364dbb5.
- The pck is 253,056 bytes against the old build's 1,169,232 and that is correct: fish.json and fish_moor.json are excluded
  from the export because main.gd only loads them when model_mesh is null, and the procedural path always sets it.

A VISUAL NOTE FOR THE BACKDROP, from Main on the served frame, recorded before the next export rather than after: the
blossoms are at SUBJECT SCALE - each about a third of the frame width, edge to edge, no water visible, and a fish about the
same apparent size as one blossom. The frame reads as a floral pattern with fish in front of it rather than a pond containing
fish. The fix is not fewer blossoms but a SCALE RANGE, some much larger and closer and some much smaller and further, so the
field carries its own depth cues; a single size across a field is what flattens it. Not called a defect on one frame - the
composition panel is the measurement that decides it - but it is the kind of thing a critic notices in the first second.
