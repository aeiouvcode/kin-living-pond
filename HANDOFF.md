# HANDOFF - goldfish-godot-proc

## STATE AT 2026-12-15 12:3x IST, branch deep2

**READ THIS FIRST. The scheduled wake prompt carries an older HEAD (3847bd4) and older numbers. This file and LANE-RECORD.md are authoritative.**

### The eye, which is where the work is

The shipped eye is a FLATTENED LENS at depth scale uEyeFlat 0.30, centre z 0.125, with a neutral collar, a pupil that measures right, and 48 radial
segments. Everything below is measured INSIDE the magenta eye mask (uIrisDebug=1 paints the sphere magenta so its silhouette is located rather than
computed), at the authored position, and compared against the reference at matched scale - the two frames agree on body area at 0.94, so they are
comparable to within 6 per cent.

  field                    ours    reference   note
  visible eye area         771 px  869 px      412x915 vs 960x720
  pupil area               239 px  305 px      threshold-limited, see below
  ring area                532 px  564 px
  ring luminance           0.489   0.488       ON TARGET
  ring contrast over pupil 0.416   0.467
  ring / skin ratio        0.55    0.75        ours too dark relative to its surroundings
  pupil equivalent radius  ~9.5 px 9.9 px      right to 4 per cent

### THE RULE THAT COST THE MOST TO LEARN

**A REGION DEFINED BY GEOMETRY AROUND A LANDMARK IS NOT THE OBJECT.** An annulus at so many pupil radii is a shape that may contain mostly something
else, and it reports that something else with complete confidence. At z 0.095 the three "eye" annuli contained 22, 8 and 2 pixels of eye - the rest was
SKIN - and every colour number measured there was the skin's. Build the mask first, then measure inside it.

Corollary, learned twice in one night: **when two instruments disagree, the one whose assumptions match the object is right.** A 90th percentile of
the radius of dark pixels is only a radius for a COMPLETE disc; ours is clipped, so it read 13.6 px where the equivalent-area radius was 9.5 and the
pupil was right all along. Equivalent-area radius inside the mask is the definition now.

### What is DONE and should not be redone

- The lens geometry: the proud sphere is gone, the eye reads as an almond clipped by the skin.
- The depth sweep: z 0.095 -> 298 px visible eye, 0.107 -> 536, 0.125 -> 762, 0.145 -> 783. Steep then saturating; 0.125 sits on the shoulder.
- The hue: the iris is NEUTRAL, sampled from the reference (pupil 0.008/0.004/0.012, collar 0.314/0.300/0.318, pale ring 0.575/0.510/0.512,
  skin 0.757/0.616/0.533). NOTHING in the reference's iris is orange; the warmest thing in that sequence is the skin.
- The ring's luminance, 0.489 against 0.488.
- Segments 24 -> 48.

### What is NOT done

- The ring is NEUTRAL where the reference's is warm cream. The reference's own ring saturates 0.059 at 1.2-1.4 pupil radii and 0.127 at 1.4-1.6, so the
  warmth is at the OUTER edge.
- The skin is flat and cold: the reference's head carries a warm peach gradient, a specular sheen and visible texture. Untouched and unclaimed.
- The pupil is flat black with a hard edge and one dot; the reference has a soft gradient into the ring and a broader sheen.
- A white speck above the eye reads as a blemish.
- The DETECTOR REBUILD. The amber gate now fails on a neutral iris, so irisR/G/B, eyePupil, eyeRad, eyePupilW/H/Share all report NOT MEASURABLE. The
  field needs: the amber requirement replaced (the reference's iris is 2.5 per cent amber against our 28.7 - the gate was being satisfied by a BODY),
  a SIZE PRIOR from the model's own geometry, and a SPECK-ON-GRADIENT control, which is the frame's own failure mode that no synthetic represented.
  tools/test_eye_geo.py carries SIX controls and the shipped instrument passes FOUR; E and F fail by design until the rebuild.

### Guard

`sh tools/check.sh` FAILS on the eight amber-gated eye fields as NOT MEASURABLE. That is the expected consequence of the neutral iris, not a
regression. bodyMed is back in band at 0.752. Do not re-base bands in the same commit as a material or geometry change.

### Deploy

Nothing is deployed. The live build is untouched and is many hours behind. HANDOFF's deploy section is unchanged: it needs a token that does not exist
in this sandbox.
