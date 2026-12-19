shader_type spatial;
render_mode cull_back;
uniform float uPhase; uniform float uAmp; uniform float uBend; uniform float uLimp; uniform float uT; uniform float uShim;
uniform vec3 uLook = vec3(0.0,0.0,1.0);
uniform vec3 uOut = vec3(0.0,0.0,1.0);
uniform vec3 uCenter = vec3(0.0);
uniform float uDark = 0.0;
uniform float uRimW = 0.35;   // the rim-glow weight, so each term in EMISSION can be removed on the shipped path and measured
uniform float uEyeEmit = 0.02;   // the catchlight's emission scale ON THE SHIPPED PATH - see the census in LANE-RECORD
uniform float uIrisDebug = 0.0;   // 1 paints the whole eye sphere MAGENTA so its silhouette can be LOCATED rather than computed. The rim
                                 // check needs the sphere's true projected radius, and computing it from the pupil radius assumes a perspective the
                                 // protruding sphere does not have - at 0.99..1.0 of the COMPUTED radius the rim band was still reading 0.139 above
                                 // baseline, which is not a halo but a band that had slipped inside the iris.
uniform float uEyeFlat = 0.30;   // THE EYE'S DEPTH SCALE, now 0.30 - the lens. 1.0 restores the sphere. The sphere's radius is 0.0707 against a body half-width of 0.041 at the
                               // eye's station, so it is 1.7 times wider than the head is deep and NO ey_z can embed it - at any centre it protrudes by
                               // most of a radius. Flattening z turns it into a lens clipped by the skin, which is the reference's reading, and it
                               // leaves the angular pattern alone because vL is taken from the sphere BEFORE the flattening.
uniform float uIrisFres = 0.0;   // THE IRIS'S FRESNEL RIM, 0 = shipped. The iris's outer band is edge-on where diffuse falls away, which is why
                                  // neither the albedo (clipped at k=1.2) nor emission as it stands (7 per cent) can lift it. Gated by ANGLE to the iris
                                  // so it cannot brighten the sclera at the sphere's silhouette and put a halo where the sphere meets the head.
uniform float uIrisLum = 1.0;
uniform float uIrisDesat = 0.0;   // HOW MUCH OF THE IRIS'S SATURATION IS REMOVED, 0 = shipped. Added for the three-point sweep (Dec 15 08:1x)
uniform float uEyeVal = 0.0; uniform float uEyeCut = 1.05; uniform float uEyeRough = 0.05; uniform float uEyeSpec = 0.6; uniform float uEyeSpecP = 1.0; uniform float uEyeArc = 1.5; uniform float uEyeArcC = 0.0;   // the eye's value structure: a bright sclera ring against a near-black head
varying vec3 vL;
uniform float uChain[14];
float spine(float s, float ph, float amp, float bend){
	float t = clamp((s+0.48)/0.96, 0.0, 1.0);
	float x = t*13.0; int i = min(int(floor(x)), 12); float fr = smoothstep(0.0,1.0,x-float(i));
	return mix(uChain[i], uChain[i+1], fr);
}
void vertex(){
	vL = normalize(VERTEX);
	vec3 V = uCenter + VERTEX;
	float s = V.x; float h = 0.02;
	float f0 = spine(s, uPhase, uAmp, uBend);
	float slope = (spine(s+h, uPhase, uAmp, uBend) - spine(s-h, uPhase, uAmp, uBend)) / (2.0*h);
	float ca = inversesqrt(1.0 + slope*slope); float sa = slope*ca;
	float t = clamp((s+0.48)/0.96, 0.0, 1.0);
	float head = 1.0 - smoothstep(0.05, 0.3, t);
	float br = 0.5 + 0.5*sin(uT*5.0);
	float zo = uCenter.z + VERTEX.z * uEyeFlat;
	zo *= 1.0 + head*br*0.05*(1.0+uLimp);
	VERTEX = vec3(s - zo*sa, V.y*(1.0 + head*br*0.035*(1.0+uLimp)), f0 + zo*ca);
}
void fragment(){
	vec3 pdir = normalize(uOut + 0.6*(uLook - uOut*dot(uLook,uOut)));
	float ang = acos(clamp(dot(vL, pdir), -1.0, 1.0));
	vec3 sclera = vec3(0.16,0.12,0.08);
	// THE IRIS COLOUR IS THE REFERENCE'S (Dec 14 16:2x). Measured through the fingerprint instrument, the reference's iris in f_024 is
	// (0.7121, 0.4500, 0.2561) and ours rendered (0.6488, 0.4141, 0.1365) - darker on every channel and most of all in blue, so ours was
	// a saturated orange where the reference's is a paler amber. The albedo is set from the render ratio the old pair showed (rendered /
	// albedo was 0.763 R, 0.753 G, 0.979 B on the outer colour): 0.712/0.763 = 0.93, 0.450/0.753 = 0.60, 0.256/0.979 = 0.26.
	// PREDICTION before the render: the three channels land within 0.02 of (0.712, 0.450, 0.256).
	// THE IRIS FIELD'S EXTENT AND ITS RAMP, BOTH FROM THE REFERENCE'S OWN RADIAL PROFILE (Dec 15 01:3x).
	// The reference frame f_024 was scaled to our magnification by the measured body-area ratio 1.2155 (largest body-coloured
	// component in each frame: 27650 px against 18715 px, agreeing with the 1.2072 that the bodyPx field gives to within 0.7 per
	// cent) and read through the same amber gate as fingerprint.py's eyeRad. Its eye is: a dark pupil 17 x 9 px, an amber field
	// 29 x 16 px, and NO dark rim outside the amber - the amber runs out to the eye's own silhouette and then the body starts.
	// Ours was: a pupil 6 x 6, an amber field 9 x 8, and a dark rim that took 113 of the eye's 201 px face - the amber stopped at
	// ang 0.72, which is 0.66 of the eye's radius in projection, so 44 per cent of the face was sclera the reference does not have.
	// The ramp was also inverted against the reference: the reference's amber is brightest at mid radius and only desaturates at the
	// outer edge, while ours darkened from ang 0.25 outward, which put the pale end exactly where the reference has none.
	// THE CEILING OF THIS KNOB, stated so the next unit is not mistaken for a failure: the sphere's silhouette is 7.34 px in
	// projection, calibrated from the old amber edge (4.5 px at sin(0.67) = 0.621). The amber can therefore reach at most 7.3 px
	// and the reference's 7.55 px is OUT OF REACH until the eye's width grows. This unit's target is eyeRad 4.11 -> 6.9 +- 0.3 px.
	// PREDICTION, before the render: amber bbox 9 x 8 -> 14 x 14 px, amber area 49 -> ~150 px, eyeRad 4.11 -> 6.9, the iris ring
	// the instrument samples (0.6..0.9 of the blob) moves outward but stays on the bright end of the ramp so irisRGB holds inside
	// the reference bands, the eye's silhouette does not move so front and bodyPx are unchanged to the digit, and bodyMed may rise
	// slightly because the eye sits in the top right corner of its box.
	// THE FIRST RENDER OF THIS UNIT MISSED ITS OWN PREDICTION AND THE MISS IS THE USEFUL PART (Dec 15 01:4x). Predicted eyeRad 6.9,
	// measured 6.206; predicted irisRGB held inside the reference bands, measured (0.7483, 0.5035, 0.2731) against the reference's
	// (0.7121, 0.4500, 0.2561) - BRIGHTER, not darker. One cause for both: the ramp's dark end sat at ang 1.05..1.30, which is INSIDE the
	// filled field, so the amber gate's R > 0.45 floor cut the blob at 6.2 px while the shader drew the iris out to 7.0, and the sampled
	// ring, freed of the dark end, read the bright albedo itself. THE COLOUR BAND WAS FITTED AT ONE SAMPLE RADIUS AND IS NOT INVARIANT TO
	// THE IRIS'S SIZE - the old match was a match of the old ramp's midpoint, not of the iris's colour.
	// SO BOTH NUMBERS ARE RE-DERIVED FROM THE REFERENCE, not nudged to fit: the pale end is held to the eye's own edge and darkens only
	// in the last 0.14 rad, which is where the reference's amber desaturates, and the albedo is set from this render's measured ratio
	// (rendered/albedo was 0.804 R, 0.840 G, 0.968 B): 0.712/0.804 = 0.885, 0.450/0.840 = 0.536, 0.256/0.968 = 0.264.
	// PREDICTION, before this render: irisRGB lands within 0.02 of (0.712, 0.450, 0.256), eyeRad 6.206 -> 7.15 +- 0.15 which is 95 per
	// cent of the reference's 7.55, and eyePupil stays where the bigger iris put it.
	// RESULT, AND THE SECOND MISS OF THIS UNIT: irisRGB (0.7425, 0.4766, 0.2760) - R and G over the reference, B exactly on the band's
	// edge - and eyeRad BIT-IDENTICAL at 6.206 for a boundary moved from 1.20..1.32 to 1.42..1.54. THE IRIS'S ANGULAR BOUNDARY IS A
	// NO-OP PAST THE OCCLUSION LINE: the eye is a sphere seated with its centre just outside the flank, so the visible face ends where
	// the body surface cuts the sphere, not where the shader stops drawing iris. 6.21 px is how much of this sphere stands proud of the
	// flank. The knob for the eye's SIZE is therefore the sphere's radius, not this angle - the same shape as a parameter set on a
	// material no mesh draws, and the frame was bit-identical while the shader changed, which is what that looks like.
	// A THIRD COUPLING, and it changes what the size field means: eyeRad MOVES WITH THE IRIS'S ALBEDO, because it is the area of pixels
	// passing a fixed RGB gate, not a geometric extent - 6.206 px at albedo 0.885, 5.47 px at 0.708, 6.077 px at 0.832. So it is only
	// comparable to the reference's 7.55 px AT MATCHED COLOUR, which is why the colour was solved before the size is judged.
	// THE COLOUR, SOLVED RATHER THAN NUDGED: two renders with the ramp held fixed, albedo 0.885 -> 0.7425 and 0.708 -> 0.6403 on R,
	// give a per-channel affine relation (R k 0.5774 e 0.2315, G k 0.6056 e 0.1520, B k 0.7189 e 0.0862) and the albedo that lands on
	// the reference's own (0.7121, 0.4500, 0.2561) is (0.832, 0.492, 0.236). Measured after the render: (0.7203, 0.4511, 0.2549), which
	// is +0.008 / +0.001 / -0.001. The emission term is why the relation has an offset and a plain ratio would not have closed it.
	// THE RAMP INVERSION WAS TRIED AND REVERTED (Dec 15 04:0x). The radial profile said the difference is INSIDE the iris - the reference
	// holds red flat at 0.68..0.70 while green and blue rise outward (0.35 -> 0.49, 0.13 -> 0.37), and ours ran red DOWNWARD 0.79 -> 0.60 -
	// and the OUTER iris already matched (ours 0.677/0.453/0.309 against the reference's 0.681/0.462/0.342), which is exactly why an
	// endpoint-tuned ramp would have found nothing to do.
	// The albedo for that profile was solved from the per-channel affine relation measured earlier and set to span the amber's own angular
	// extent. PREDICTION: inner band 0.68/0.35/0.13, outer 0.70/0.49/0.37, irisOuter 0.681/0.462/0.342. MEASURED: irisOuter
	// 0.673/0.398/0.243 - G and B went the WRONG WAY, and the two red channels fell out of band the other side (irisG 0.397 against the
	// reference's 0.450, irisB 0.190 against 0.256).
	// WHY: the affine relation (R k 0.5774 e 0.2315, G k 0.6056 e 0.1520, B k 0.7189 e 0.0862) was solved at the ring the old field
	// samples, on a surface facing the camera. The iris's outer band is nearly EDGE-ON, where the diffuse term falls and the emission term
	// emit_tint*0.12*emit_face dominates, so albedo maps to rendered colour through a different relation there. Applying one relation across
	// a gradient that changes surface angle is the same mistake as fitting a colour at one radius, one radius further out.
	// Reverted to the ramp that measured closest. The next attempt calibrates the relation AT EACH BAND rather than once.
	// THE RAMP WAS SPANNED TO THE AMBER'S WHOLE EXTENT AND REVERTED (Dec 15 04:2x), and the miss is the useful part. The ramp used to
	// span only 1.36..1.50 rad, the last sliver, so the inner iris was one flat colour and both inner bands read about 0.78 against the
	// reference's 0.678 and 0.662. Spanning it 0.61..1.45 with the inner end set from the per-band calibration (0.661, 0.288, 0.014) and
	// the OUTER end left exactly as it was, so that the outer bands would not move:
	//   PREDICTED band 0.2..0.4 to 0.68/0.35/0.13 and band 0.8..1.0 to barely move.
	//   MEASURED  irisR 0.6869, irisG 0.3566, irisB 0.1210 - the inner band landed, and irisOuter fell from 0.677/0.453/0.309 to
	//   0.611/0.357/0.189, i.e. the OUTER half darkened badly. The prediction was wrong about the part I thought was safe.
	// WHY, AND WHAT IT CHANGES ABOUT THE ORDER: the ramp is ONE function across the whole iris, so its mid-radius value moves whenever either
	// end moves. irisOuter samples the outer HALF, not the outer sliver, so it sits mid-ramp and follows the inner end down. The inner bands
	// cannot be fixed by the ramp while the outer half is set by a term the ramp does not control - the outer iris is emission-dominated
	// (albedo slope -0.08 at 64 degrees), so the ORDER IS THE OTHER WAY ROUND: fix the outer bands at the emission lever first, then
	// re-calibrate the ramp for the inner bands against an outer half that is already correct.
	// THE RAMP THAT HITS THE BAND TARGETS WAS BUILT AND REVERTED (Dec 15 04:4x), and what it hit instead is a conflict in the
	// instrument. Two renders:
	//   ramp rising outward to albedo (1.000, 0.726, 0.463) with the rim supplement uRimW 1.00: irisR 0.7305, INSIDE its band for the
	//     first time in this lane, but irisOuter 0.747/0.576/0.428 against the reference's 0.681/0.462/0.342 - overshot by
	//     +0.07/+0.11/+0.09 - and irisB 0.2907 above its band. The supplement at 1.00 added far more than the 0.05 the calibration
	//     predicted from the rim term's measured 0.027 at weight 0.35.
	//   same ramp, supplement back to 0.35: THE EYE IS NOT MEASURABLE AT ALL. Every eye field comes back NOT FOUND, because the amber
	//     blob's own acceptance rejects it: fingerprint.py requires the 0.6..0.9 ring to be BELOW 0.60 luminance, and an iris that hits
	//     the reference's band targets at every radius is brighter than that at the ring the instrument samples.
	// SO THE BAND TARGETS AND THE INSTRUMENT'S OWN GATE ARE IN CONFLICT: an iris bright enough to match the reference's outer bands is
	// too bright to be accepted as an amber blob. Either the reference's bands are being read on a blob that would fail the same gate
	// (they are not - its ring reads 0.47..0.50), or our iris is bright at a radius the reference's is not, which the bands cannot see
	// because they are means over four coarse annuli. That is the next question and it is a measurement, not a lever.
	// REVERTED to the ramp that measures. uRimW stays at 0.35 and the FT_RIMW hook stays, since the decomposition needed it.
	// THE FINE-PROFILE RAMP WAS BUILT, MEASURED AND REVERTED (Dec 15 04:5x), and it sets a conflict rather than a fix.
	// THE FINE PROFILE, mean luminance in bins of the blob's own outer radius - the answer to the question the last unit could not:
	//   bin          0.3-0.4  0.4-0.5  0.5-0.6  0.6-0.7  0.7-0.8  0.8-0.9  0.9-1.0   ring(0.6..0.9 of eq radius)
	//   reference     0.456    0.501    0.483    0.518    0.500    0.532    0.549     0.498
	//   ours(before)  0.548    0.584    0.573    0.480    0.427    0.410     -        0.558
	// The reference RISES OUTWARD; ours PEAKED IN THE MIDDLE, and the instrument's ring lands at 0.3..0.45 of r_max on both subjects, which
	// is exactly where ours peaked. That is why pushing the outer bands brightened the sampled ring past the 0.60 gate.
	// THE RAMP THAT FITS THE PROFILE (albedo 0.400..0.680, rising outward) MEASURED:
	//   irisR 0.6946 INSIDE band, irisG 0.4456 INSIDE band - both reference-anchored channels green for the first time - irisB 0.2819
	//   (0.006 over), instrument ring 0.501 against the reference's 0.498, bands 0.398 | 0.491 | 0.384 | 0.405 against the reference's
	//   0.423 | 0.491 | 0.510 | 0.542. Inner two bands matched; outer two still 0.13 short.
	// AND THE FRAME SAYS NO. The amber blob SHRANK from 73 px to 43 and r_max from 9.67 to 7.67, and the crop shows a thin brown ring where
	// there was a fuller amber field - against a reference whose field is 29 x 16 px to our 15 x 13. A darker iris passes the colour bands
	// and SHRINKS THE FIELD, and the field's extent is the frame-level property: ours is already only half the reference's width.
	// SO THE TWO ACCEPTANCES CONFLICT: the colour bands want a darker iris, the amber extent wants a brighter one, because the amber gate is
	// a brightness AND saturation threshold - an iris tuned to the reference's COLOUR stops qualifying as amber at its own edge. That is a
	// question about the gate, not about the ramp, and it is the next unit. Reverted to the ramp that measures fullest.
	// THE IRIS IS NEUTRAL, AND THE CONSTANTS ARE THE REFERENCE'S OWN SAMPLES (Dec 15 11:1x). Sampled at the authored position, pupil radius 10.0:
	// pupil core 0.008/0.004/0.012, just outside 0.086/0.086/0.106, ring 1.05-1.2 0.314/0.300/0.318, ring 1.2-1.4 0.575/0.510/0.512, ring
	// 1.4-1.6 0.659/0.567/0.543, skin 1.8-2.2 0.757/0.616/0.533. NOTHING IN THE REFERENCE'S IRIS IS ORANGE - the warmest thing in that whole
	// sequence is the SKIN. The old pair (0.832,0.492,0.236) and (0.62,0.34,0.16) was wrong in HUE, not in value, and this also means the first
	// material attempt was right about hue and failed only on luminance.
	// The two stops are the reference's dark collar and its pale ring in albedo terms; the render maps albedo through diffuse and a lighting term,
	// so they are set from the sampled targets rather than guessed.
	// PREDICTION before the render: saturation 0.303 / 0.360 / 0.398 -> about 0.04 / 0.06 / 0.12, iris amber fraction 41.5 per cent -> about
	// 3 per cent, luminance within 0.04 of where it is now.
	// THE COLLAR IS DARKER THAN THE RING BY A MEASURED AMOUNT (Dec 15 11:3x). The lens lifted the inner band to 0.452 against the reference's 0.267,
	// so the collar stop drops from 0.330 to 0.195 - the ratio 0.267/0.452 applied to it. The reference's own sequence is pupil 0.008, collar 0.314,
	// pale ring 0.575, skin 0.653, so the collar is roughly HALF the pale ring and a fifth of nothing. The pale stop is untouched, because the outer
	// bands already bracket the reference at 0.527 and 0.655 against 0.508 and 0.572.
	// PREDICTION before the render: inner band 0.452 -> about 0.27, the two outer bands within 0.02 of where they are.
	// THE RING'S LUMINANCE IS THE LAST MEASURED DIFFERENCE IN THE EYE (Dec 15 12:1x). Measured INSIDE the magenta mask, the ring's band reads 0.303
	// against the reference's 0.488, with contrast over the pupil 0.288 against 0.467. Its AREA is close - 478 px against 564 - so the ring is not
	// missing or narrow, it is DARK. The collar stop is what fills the band, so it rises from 0.195 to 0.550.
	// PREDICTION before the render: ring luminance 0.303 -> about 0.42, contrast 0.288 -> about 0.40, ring area and pupil area unchanged.
	// THE RING IS DARKER THAN THE SKIN, AND BY HOW MUCH IS THE TARGET (Dec 15 12:2x). Main asked whether the reference's ring is brighter than
	// its skin, because a band that must out-brighten its surroundings is a different kind of change. Measured through one code path: the reference's
	// ring is 0.488 against its skin's 0.649, so it is DARKER BY 0.161 - a ratio of 0.75 - and it does NOT have to out-brighten anything. Ours is
	// 0.377 against 0.687, darker by 0.310, a ratio of 0.55: TOO DARK, not too dim in absolute terms.
	// The collar stop goes 0.550 -> 0.700 to close the 0.054 gap measured inside the mask, at the 0.37 slope the two collar points give.
	// PREDICTION before the render: ring luminance inside the mask 0.434 -> about 0.49, ring-minus-skin -0.310 -> about -0.17.
	// THE RING IS WARM CREAM, NOT A GREY WASHER (Dec 15 12:3x). The reference's own ring saturates 0.059 at 1.2-1.4 pupil radii and 0.127 at
	// 1.4-1.6, so the warmth lives at the OUTER edge and the ring gets warmer outward, not uniformly. Our collar stop was neutral at
	// 0.700/0.640/0.640 and read as a grey washer. It becomes 0.730/0.640/0.545 - same luminance to within 0.01, with the blue pulled down - and the
	// pale stop 0.640/0.570/0.570 becomes 0.680/0.585/0.520 so the outer edge carries the warmth the reference puts there.
	// PREDICTION before the render: ring saturation 0.052 -> about 0.11, ring luminance 0.489 -> within 0.02 of where it is.
	// THE RING IS WARM CREAM, NOT A GREY WASHER (Dec 15 12:3x). The reference's own ring saturates 0.059 at 1.2-1.4 pupil radii and 0.127 at
	// 1.4-1.6, so the warmth lives at the OUTER edge and the ring gets warmer outward, not uniformly. Our collar stop was neutral at
	// 0.700/0.640/0.640 and read as a grey washer. It becomes 0.730/0.640/0.545 - same luminance to within 0.01, with the blue pulled down - and the
	// pale stop 0.640/0.570/0.570 becomes 0.680/0.585/0.520 so the outer edge carries the warmth the reference puts there.
	// PREDICTION before the render: ring saturation 0.052 -> about 0.11, ring luminance 0.489 -> within 0.02 of where it is.
	// MEASURED: saturation 0.054 -> 0.124, luminance 0.489 -> 0.492. Both predictions met.
	// ATTEMPTED AND REVERTED in the same unit: running the mix the other way (0.600/0.550/0.505 inward to 0.760/0.660/0.550 outward) to reproduce the
	// reference's rising saturation-by-band profile made BOTH numbers worse - saturation fell to 0.048-0.069 and luminance to 0.268-0.431 across the bands,
	// which is the opposite of the direction the albedo moved. An albedo change that large moving luminance the wrong way means the rim is not governed by
	// albedo there at all: the sphere's own N.L falloff is what sets the outer ring's value, so the profile cannot be fixed in this mix. Recorded as a miss;
	// the ramp belongs to the ring-boundary unit where the falloff itself is in scope.
	vec3 iris = mix(vec3(0.730, 0.640, 0.545), vec3(0.680, 0.585, 0.520), smoothstep(0.95, 1.45, ang));
	// THE LUMINANCE SWEEP (Dec 15 09:1x). Two material attempts landed between 0.25 and 0.44 rendered while the reference spans 0.267 to 0.572,
	// and the albedo changes that produced them also moved the ramp's shape, so no slope could be read from them. This lever moves brightness
	// ONLY, holding the ramp and the hue fixed, so the question "does the albedo control rendered luminance, and how far" gets an answer before
	// the material is built a third time. The sweep is capped at 1.2 because 0.832 * 1.2 = 0.998 - past that the red channel CLIPS and a clipped
	// channel reports insensitivity whatever drives it.
	iris *= uIrisLum;
	// DESATURATION IS SWEPT, NOT GUESSED (Dec 15 08:1x). The rendered saturation runs 0.36 next to the pupil against the reference's 0.07, and
	// falls outward where the reference's rises, so the question is whether the ALBEDO controls rendered saturation at all. Blending toward the
	// albedo's own luminance keeps the BRIGHTNESS where the amber gate needs it while removing only the channel spread, which is the variable
	// the sweep is about. Brightness was the wrong sweep: darkening the iris shrinks the amber blob and the gate stops qualifying, which would
	// confound the answer with the measurement.
	iris = mix(iris, vec3(dot(iris, vec3(0.299, 0.587, 0.114))), uIrisDesat);
	vec3 col = mix(sclera, iris, 1.0 - smoothstep(1.42, 1.54, ang));
	// THE PUPIL'S SHARE IS MEASURED BUT NOT SHIPPED YET (Dec 15 02:0x). With the face filled, our pupil was about 3 px across in a
	// 15 px amber field, 22 per cent of it; the reference's own measurement is a pupil 17 x 9 px inside an amber field 29 x 16 px, so 59
	// per cent. Moving this boundary from 0.19..0.235 rad to 0.58..0.64 was rendered and REVERTED, not because it was wrong on the frame
	// but because the guard cannot certify it: with the albedo untouched it read irisRGB 0.7203 -> 0.7569 and eyeRad 6.08 -> 3.29. eyeRad
	// is the square root of the amber blob's AREA, so a pupil growing inside that blob shrinks it without the iris moving, and the iris
	// ring is sampled at 0.6..0.9 of that blob's radius from its centroid, so the same change moves the sampled radius onto the annulus's
	// brightest inner edge. Two fields that move when only the PUPIL changes are not measures of the iris. The pupil unit waits on a pupil
	// field in tools/fingerprint.py - an addition to the instrument, not a redefinition of these two.
	// THE PUPIL AND THE CATCHLIGHT, ONE OBJECT, FOUR NUMBERS (Dec 15 03:0x). Measured before the render: pupil 1 x 2 px, share 0.067 of
	// the amber field; catchlight NONE inside the pupil (it sits on the iris) and +0.45 of luminance above the iris's own mean against the
	// reference's +0.08. Reference at our magnification: pupil 17 x 9 in a 29 px field, share 0.586; catchlight 4 x 2 = 0.235 of the pupil.
	// The cap was sin(acos(0.93)) = 0.367 of the eye's radius; the reference's 0.207 of the eye's WIDTH is a cap of 0.207 of the radius, so
	// cos 0.978 -> smoothstep(0.975, 0.995). The emission multiplier 1.4 is what puts the highlight 0.45 above the iris; the reference's
	// +0.08 needs about a sixth of it.
	// PREDICTION, before the render: share 0.067 -> 0.55..0.62, bbox 1x2 -> about 9 x 9 (round, so the HEIGHT will overshoot the
	// reference's 9 by half - that is the elongation unit, not this one), catchlight 0.15..0.25 of the pupil, margin +0.06..+0.10.
	col = mix(col, vec3(0.015,0.012,0.012), 1.0 - smoothstep(0.58, 0.64, ang));
	col = mix(col, col*0.3, uDark*0.3);
	// THE EYE HAS TO READ AGAINST A NEAR-BLACK HEAD (Dec 13 14:0x). A dark eye on a black head has nothing to read against,
	// so the catchlight was the only contrast and a catchlight alone is a speck. This lifts the sclera and the iris on the
	// dark fish so the eye is legible as a SHAPE - a bright ring around a dark pupil - rather than as a highlight.
	// A BRIGHT ANNULUS, NOT A BRIGHT CENTRE (Dec 13 14:2x). The reference's eye measured on f_030 is a pale gold RING about
	// 13 per cent of its diameter thick around a DARK interior, with a small dark pupil - the ring is what reads, not the
	// centre and not the catchlight. The first version of this term brightened the centre (small ang) and drew a pale blob.
	// THE SOCKET AND THE MEASURED FACE (Dec 13 14:4x). Measured off the reference at f_030: a dark glossy dome carrying a
	// narrow gold rim 0.11 of its diameter thick around a dark interior 0.59 of it across, with the dome dark again outside
	// the rim. The shipped structure is the inverse - a small dark pupil inside a large orange iris - so under uEyeVal the
	// whole face is replaced, not tinted. Everything past 1.05 rad is discarded, which makes the eye a shallow cap seated in
	// the head: a cap has no back to present, so from behind the head shows through instead of an eyeball.
	vec3 emit_tint = iris;
	float emit_face = 1.0 - smoothstep(0.62, 0.72, ang);
	if (uEyeVal > 0.5) {
		if (ang > uEyeCut) discard;
		float band = smoothstep(0.60, 0.66, ang) * (1.0 - smoothstep(0.90, 0.96, ang));
		// THE GOLD IS AN ARC, NOT A RING (Dec 13 17:1x). The reference's gold runs from about ten o'clock to four o'clock and
		// stops, thickest where the light meets the leading edge and absent at the back. A closed ring around a disc reads as
		// an iris drawn on a cartoon eye; a partial arc reads as a real iris catching the light. The band is limited in
		// AZIMUTH around the pupil axis, measured from the direction facing the camera, so the gold falls away toward the
		// back of the eye rather than closing on itself.
		vec3 e1 = normalize(VIEW - pdir * dot(VIEW, pdir));
		vec3 e2 = cross(pdir, e1);
		vec3 dt = vL - pdir * dot(vL, pdir);
		float phi = atan(dot(dt, e2), dot(dt, e1));
		// smoothstep with edge0 > edge1 is UNDEFINED in GLSL, and the first version of this line relied on the reversed edges
		// to make a falling ramp. It worked at phase 0 and returned no gold at all at phase -1.1, which is what undefined
		// behaviour looks like. Written the right way round: a rising ramp subtracted from one.
		band *= 1.0 - smoothstep(uEyeArc * 0.65, uEyeArc, abs(phi - uEyeArcC));
		// THE ARC HAS A LEADING EDGE (Dec 13 17:4x). The reference's gold goes almost white where the light meets the leading
		// edge and falls away along the arc; ours was uniform matte. At the size this fish appears on screen the brightest
		// pixel in the eye is what reads, so the arc carries its own gradient from near-white at its centre to the dark gold
		// at its ends.
		float lead = 1.0 - smoothstep(0.0, uEyeArc, abs(phi - uEyeArcC));
		vec3 goldCol = mix(vec3(0.52, 0.42, 0.28), vec3(1.00, 0.97, 0.90), pow(lead, 1.5));
		col = mix(vec3(0.035, 0.030, 0.030), goldCol, band);
		emit_tint = vec3(0.52, 0.42, 0.28);
		emit_face = band;
	}
	// emissive rim and wet catchlights that stay in view space
	float fr = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5);
	vec3 n = normalize(NORMAL);
	float c1 = smoothstep(0.975, 0.995, dot(n, normalize(vec3(-0.35, 0.5, 0.8))));
	float c2 = smoothstep(0.97, 0.99, dot(n, normalize(vec3(0.4, -0.35, 0.85))))*0.5;
	float tw = 0.9 + 0.1*sin(uT*2.0 + uShim);
	float seed = uShim - uT;
	float ph = fract((uT + seed*2.3) / 6.0);
	float blink = smoothstep(0.0, 0.012, ph) * (1.0 - smoothstep(0.02, 0.045, ph));
	blink = max(blink, 0.0);
	float lid = smoothstep(0.5 - blink*1.6 - 0.05, 0.5 - blink*1.6 + 0.05, vL.y*0.5 + 0.5 - 0.0);
	vec3 skin = mix(vec3(0.88,0.68,0.58), vec3(0.05,0.05,0.08), uDark);
	col = mix(col, skin, lid*step(0.001, blink));
	ALBEDO = mix(col, vec3(1.0, 0.0, 1.0), uIrisDebug);
	// RIM IS SET EXPLICITLY TO ZERO (Dec 15 11:4x). Main asked for the rim tested alone, because the eye sets ROUGHNESS and SPECULAR for itself
	// and sets RIM only for the BODY, which is the shape of an unexplained additive constant. This line makes that a measurement rather than an
	// assumption: if the frame is byte-identical with it, the rim contributes nothing and is excluded; if it moves, the term is found. Godot
	// defaults RIM to 0, so the expected result is no change - and an expected result still has to be checked, which is this lane's whole method.
	RIM = 0.0; RIM_TINT = 0.0;
	// ROUGHNESS DOES NOT DARKEN THE INTERIOR, IT BRIGHTENS IT (Dec 13 15:1x). Swept 0.05 to 0.45 and the interior's mean
	// luma went 0.220, 0.239, 0.330, 0.418 - a broad specular lobe spreads the bright tank over the whole disc instead of
	// concentrating it. So the pale interior is not a mirror problem. The blown pixels are the CATCHLIGHTS, and they are
	// EMISSION (c1*tw + c2)*1.4, which no roughness can touch. uEyeSpec scales that emission so it can be tested.
	// ONE BLUE SHEEN, NOT TWO WHITE BLOBS (Dec 13 17:3x). The reference's eye carries a single small blue sheen on the dome;
	// ours carries two white speculars, which at viewing distance is the difference between a wet eye and a cartoon eye. Under
	// uEyeVal the second catchlight is dropped and the first is tinted toward the water, so there is one sheen and it belongs
	// to the tank rather than to the material.
	float blob2 = 1.0 - step(0.5, uEyeVal);
	vec3 catchCol = mix(vec3(1.0), vec3(0.62, 0.72, 0.90), step(0.5, uEyeVal));
	// THE IRIS RIM (Dec 15 10:1x). ang maps to pupil radii as sin(ang)/sin(0.61), so the band the reference lights at 0.572 - 1.4 to 1.6 pupil
	// radii - sits at ang 0.93 to 1.16, where N.V is 0.54 to 0.40. A squared fresnel there gives 0.21 to 0.36, while at the inner band's ang 0.61 it
	// gives 0.03: THE TERM IS ALREADY THE SHAPE THE REFERENCE HAS, bright at the outer iris and nearly absent next to the pupil.
	// The mask cuts it off at 1.36..1.44 rad so nothing lands on the sclera, which is Main's caution made mechanical.
	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	// THE GATE HAD TO MOVE, AND THE RIM CHECK IS WHAT CAUGHT IT (Dec 15 10:2x). At 1.36..1.44 the rim band - the luminance just inside the
	// sphere's own silhouette - ROSE by 0.051 / 0.083 / 0.114 at S = 0.8 / 1.2 / 1.6, which is Main's halo, measured. The cause is geometry: the
	// silhouette sits at asin(0.97) = 1.33 rad, INSIDE the old gate, where the fresnel is already 0.58. The measured iris ends at 1.16 rad - that is
	// 1.6 pupil radii - so a gate at 1.20..1.30 keeps every band the reference actually has and excludes the silhouette entirely.
	float irisMask = 1.0 - smoothstep(1.20, 1.30, ang);
	vec3 irisRim = vec3(0.85, 0.72, 0.58) * fres * uIrisFres * irisMask;
	EMISSION = irisRim + (vec3(1.0,0.8,0.55)*fr*uRimW + catchCol*(c1*tw + c2*blob2)*mix(uEyeEmit, uEyeSpec, step(0.5, uEyeVal)) + emit_tint*0.12*emit_face) * (1.0 - lid*step(0.001, blink)*0.7);
	// THE INTERIOR RENDERS PALE (Dec 13 15:0x). The albedo under the face is already 0.035, but at ROUGHNESS 0.05 with
	// SPECULAR 1.0 the eye is a mirror, and a mirror pointed at a bright tank reflects the tank - which is why the matched
	// crop showed a pale interior where the reference has a dark dome with one small sheen. uEyeRough lets that be tested
	// without touching the shipped material, which never sets uEyeVal and so keeps ROUGHNESS 0.05.
	// THE SHIPPED PATH NOW HONOURS ITS OWN ROUGHNESS (Dec 15 03:1x). uEyeRough and uEyeSpecP existed but were only honoured when
	// uEyeVal was set, which the shipped build never sets, so the uniforms were dead on the path that ships and the material was a
	// fixed mirror at ROUGHNESS 0.05 SPECULAR 1.0. The defaults are the same two numbers, so this changes nothing by itself and is
	// proved by the frame hash staying put at the default; it is what makes the catchlight's contrast measurable as a function of
	// roughness, which is the point: the margin over the iris mean is +0.351 against the reference's +0.08 and cutting the emission
	// 5.6x only moved it 0.45 -> 0.35, so the bright pixel is the mirror, not the catchlight.
	ROUGHNESS = uEyeRough; SPECULAR = uEyeSpecP;
}
