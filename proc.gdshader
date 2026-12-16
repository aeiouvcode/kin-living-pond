shader_type spatial;
// ROTATE EVERY COLOUR INPUT, NOT THE OUTPUT (Dec 15 13:0x). A spatial fragment has no outColor, so the only way to
// rotate the composed result is to rotate all of its factors: the tint and the backlight here, and the ambient colour in
// main.gd. Every term is then a product of rotated factors, so the composed output is the rotation of the original and
// the shadow/lit split is preserved rather than dragged. Applied BEFORE the pale lift, so nothing in the rotation ever
// sees a value above 1 and the clamp that broke the hue-matrix attempt never engages.

vec3 rgb2hsv_local(vec3 c) {
	vec4 K = vec4(0.0, -1.0/3.0, 2.0/3.0, -1.0);
	vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g));
	vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
	float d = q.x - min(q.w, q.y);
	float e = 1.0e-10;
	return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + e)), d / (q.x + e), q.x);
}
vec3 hsv2rgb_local(vec3 c) {
	vec4 K = vec4(1.0, 2.0/3.0, 1.0/3.0, 3.0);
	vec3 p = abs(fract(c.xxx + K.xyz) * 6.0 - K.www);
	return c.z * mix(K.xxx, clamp(p - K.xxx, 0.0, 1.0), c.y);
}
vec3 rot_hue(vec3 c, float deg) {
	vec3 h = rgb2hsv_local(c); h.x = fract(h.x + deg / 360.0); return hsv2rgb_local(h);
}

render_mode cull_disabled, depth_prepass_alpha;
uniform float uDark = 0.0;
// THE JUNCTION AROUND THE EYE (Dec 15 09:5x). Measured: across 1.4 to 2.0 pupil radii the reference's skin changes by 0.047 and ours by 0.267,
// 5.7 times steeper, and ours peaks at 0.797 against the reference's 0.672. There is NO socket shadow in either frame - the profile has no local
// minimum on either - so this is not a ring: it is the skin coming DOWN toward the iris's own luminance and rising away, which is what makes the
// step vanish rather than deepen. uSocket = 0 is the shipped expression exactly, so the guard's hash proves the default is a no-op.
uniform vec3 uEyeC = vec3(0.0);
uniform float uSocket = 0.0;      // strength of the falloff; 0 = shipped
uniform float uSocketR = 0.18;    // local units. 0.18 is the widest tested that stays local; 0.30 greys the WHOLE HEAD - see LANE-RECORD
uniform float uDbg = 0.0;
// THE PALE FIN'S ALBEDO STRIATION DEPTH (Dec 14 05:1x). The shipped pale-fin albedo was base*(0.90 + 0.14*ray2). Written as
// base*(0.956 + uRayMod*0.14*(ray2-0.40)) it is identical at uRayMod = 1.0, because 0.956 - 0.14*0.40 = 0.90 and the
// population mean of ray2 is 0.40, so the mean is held by construction while the striation amplitude scales. THE EMISSION
// TERM WAS TRIED FIRST AND IS A DEAD LEVER: scaling (0.6 + 0.8*ray2) down to 0.3 returned a BIT-IDENTICAL frame
// (bf3f31cb8942), so the pale fin's visible structure is albedo, not emission.
uniform float uRayMod = 1.0;
// THE PALE FIN'S ALPHA STRIATION DEPTH (Dec 14 13:1x), the third and last lever in the chain. (0.78 + 0.22*ray2) rewritten as
// (0.878208 + uAlphaMod*0.22*(ray2 - 0.4464)) is IDENTICAL at 1.0: 0.878208 - 0.22*0.4464 = 0.78 exactly, and the mean is held by
// construction because 0.4464 IS the MEASURED mean of ray2 over the pale caudal mask (ray dump at t 23.50: mean 0.4464, median 0.4000,
// p10 0.031, p90 0.925), not the assumed 0.40. The per-window means run 0.489, 0.442, 0.409, 0.394, 0.453, so the hold is exact on the
// fin's total and drifts by at most 0.22*|k|*0.043 per window, which is 0.0095 at k = 1 and stated rather than assumed away.
uniform float uAlphaMod = 1.0;
// THE ZEROING KNOBS (Dec 14 13:2x). Main's correction on Dec 14 13:1x: scaling a term to a quarter proves it is not a
// MODULATION and cannot prove it is not a BASE, because a base term at full strength survives any scaling of a modulation
// on top of it. So the four base-kind candidates in the pale fin's path are tested by ZEROING them, one render each. Two of
// the four had no switch and these are those two. Both are 1.0 by default and both are exactly the shipped expression at
// 1.0, so the shipped frame is bit-identical with them present; the guard proves it by hash.
// THE STRIATION'S RESIDUAL LEVEL (Dec 14 16:4x). A SHADER CANNOT READ THE ENVIRONMENT, and the first version of this knob
// tried to: it was written in GDScript inside a .gdshader, so the shader failed to compile at load and Godot drew the mesh with a
// fallback material. Three arms rendered bit-identical frames and the FT_NORAY result in the record came from that broken shader
// rather than from a striation removal. The level is a uniform now, set from main.gd, and the guard's hash is what proves it is
// identity at 1.0.
uniform float uRayRes = 1.0;   // residual fraction of the striation about its measured mean 0.4464
uniform float uRimAdd = 1.0;    // 0 removes the additive rim light at the fan's margin (vB above 0.90)
uniform float uBaseGrad = 1.0;  // 0 holds the pale fin's albedo at its base colour, removing the base-to-tip mix
uniform float uNoFog = 0.0;
uniform float uFanVal = 0.0;   // 1: base-to-tip gradient moves CHROMA at constant luminance instead of losing value
uniform float uHideBody = 0.0;
uniform float uHideFins = 0.0;   // 1 hides every fin so the body can be judged alone, in the REAL material   // 1 hides the body so fin codes are pure against the water
uniform float uNoCut = 0.0;   // 1 disables the striation alpha cutout that erodes the fan rim
uniform float uAFade = 0.55;   // alpha at the fan's free edge; the reference stays solid there
uniform float uScale = 1.0;
// A SOFTER SURFACE (Dec 14 04:4x). Main on the 4x crop: the scales are crisp evenly-lit hexagonal plates and the body reads as
// ceramic tile, where the reference shows almost no scale except where the light grazes the flank. uScaleSoft takes down the
// normal perturbation and the albedo modulation together and warps the lookup so the hexagons stop being a grid.
uniform float uScaleSoft = 0.0;
// THE SCALES ARE STILL A CERAMIC TILE (Dec 13 15:1x). Main looked at the 4x crop and named it: hard-edged regular
// hexagons. uScaleSoft dims the contrast and the grid survives, because a lattice that is dimmer is still a lattice.
// uScaleBreak 1 warps the lookup by about two cells and averages two lattices at different sizes, which changes cell
// size and alignment; 2 also cuts the contrast to 40 per cent and halves the normal perturbation; 3 also confines the
// scales to the grazing flank, which is the only place the reference shows them.
uniform float uScaleBreak = 2.0;
// DIAGNOSTIC SWITCHES (Dec 14 05:0x). Each removes exactly one candidate for a straight soft-edged band across the body, so the
// band can be attributed rather than guessed at: uNoSpec kills the specular and roughens the surface, uNoNorm drops the scale
// normal perturbation, and the wireframe is set on the viewport from main.gd.
uniform float uNoSpec = 0.0;
uniform float uNoNorm = 0.0;
uniform float uSeamShift = 0.0;
uniform float uNoTex = 0.0;
uniform float uNoGrad = 0.0;
uniform float uNoCaust = 0.0;
// A MOUTH IS A LINE, NOT A GRADIENT (Dec 14 06:2x). The profile pinch darkened the mouth station by five per cent of luminance, which
// is a gradient and not a jaw. uMouthLine draws a genuinely dark crease at the mouth station on the lower front, so the darkest pixel
// there is the crease rather than a shadow - the test the eye had to pass.
uniform float uMouthLine = 0.0;   // zeroes the caustic contribution alone, leaving the rest of the water term intact
uniform float uBodyGrad = 0.0;
// OPERCULUM (Dec 14 16:0x). One variable, one station: a gill cover is the one feature of a goldfish head that a viewer
// names without being told, and its position as a fraction of body length is the head measurement that has been blocked
// since the analytic body ratio. Drawn as a soft dark ridge along the station, with the ridge curving rearward toward the
// belly (v is the angle around the section, so the same u is a ring; the curve makes it a line).
uniform float uOperc = 1.0;      // 0 = off, 1 = on
uniform float uOpercU = 0.41;    // station along the body, u = 0 snout, u = 1 peduncle
uniform float uOpercW = 0.015;   // half-width in u
uniform float uOpercD = 0.26;    // depth of the darkening
uniform float uFanTrans = 0.0;
uniform float uPhase; uniform float uAmp; uniform float uBend; uniform float uLimp; uniform float uPulse; uniform float uT; uniform float uShim;
uniform float uChain[14];
varying float vFid;
varying float vB;
uniform float uShade = 0.0;
uniform float uRim = 0.0;
uniform float uSurf = 0.0;
uniform float uHl = 0.0;
// THE THICKNESS PROXY DUMP (Dec 15 13:4x). Main's gate before any transmission term: the shader cannot
// consume the quantity that produced r, because that was a screen-space vertical run of fish-hue pixels. So
// the candidate proxy is rendered as a false-colour view and correlated against the measured span first.
// R carries dot(NORMAL, VIEW): dimensionless, a facing term, scale-free by construction. For a convex body
// the widest column is the one whose surface is most face-on, so R should be POSITIVELY correlated with the
// measured span - high where the body is thick. G carries length(fwidth(world position)) * 40: a PIXEL-unit
// quantity that will move with render resolution, included precisely so its scale dependence can be seen
// rather than assumed. B is zero.
uniform float uThickDbg = 0.0;
// PER-FISH INDEX (Dec 15 16:3x). Main's requirement: a station must map a pixel to a FISH INDEX and
// nothing else - no luminance cut, no clustering, no hue window. Every selection-by-appearance in this
// lane has failed at least once, so the index is carried from the scene's own fish list into the shader
// and dumped. uThickDbg > 1.5 emits the index instead of the thickness proxy.
uniform float uFishIdx = 0.0;
// THE PALE LIFT, made a parameter (Dec 15 11:1x). It was a hard-coded 0.60 at line 649 - a flat additive term applied to
// the pale fish ONLY and independent of every light, which is why the moor's shadow sits at 0.024-0.050 and the pale
// fish's at 0.66. 0.60 is the shipped value and FT_PALE=0.60 must be byte-identical to it.
uniform float uPaleLift = 0.60;
// DORSO-VENTRAL GRADIENT (Dec 15 16:1x). The body already carries a back-to-belly mix, but it is a HUE shift of
// about 0.05 in luminance (1.0/0.94/0.88 to about 1.0/0.85/0.75 at back=1), which is why the flank reads as a
// flat mass with a gradient painted on rather than a body with a dark back. This term is LUMINANCE: 0.55x at the
// dorsal side and 1.08x at the belly, so the same geometry that already knows where the belly is produces a real
// tonal range. uDorsK = 0 must reproduce the shipped frame exactly.
uniform float uDorsK = 0.0;   // PROFILE TEST: the dorso-ventral term OFF, blossoms hidden
// THE PEARL'S CHROMA, made a parameter (Dec 15 11:2x). The pale tint was (1.0, 0.90, 0.90), a chroma of 0.10, and the
// rendered shadow chroma at lift 0 is 0.1020 against the reference's 0.1804. The empirical transfer is near 1:1, so the
// tint needs about 0.177. 0.10 is the shipped value and FT_PC=0.10 must be byte-identical to it.
uniform float uPearlChroma = 0.10;
// THE PEARL'S HUE, separable from its chroma (Dec 15 11:3x). The tint was (1.0, 1-c, 1-c), so G EQUALS B - a pure red
// hue with no orange in it, which is why chroma alone converged on red from the magenta side and stopped at 347.3
// against the reference's 14.6. Hue is the G:B ratio at fixed chroma; chroma is 1.0 - min. uPearlG < 0 means "equal to
// the minimum", which is the shipped tint, so the default is byte-identical.
uniform float uPearlG = -1.0;
// THE BACKLIGHT'S STRENGTH, made a parameter (Dec 15 11:5x). BACKLIGHT is mix(vec3(0.25,0.14,0.10), ...) - a hue of
// about 16 degrees, which is the reference's lit hue almost exactly - and it lands on the lit side and rim, where the lit
// hue runs 4 to 7 degrees ahead of the shadow's. It is the named candidate for the hue split after the fill was falsified.
// 1.0 is the shipped value and must be byte-identical.
uniform float uBackK = 1.0;
// THE OUTPUT HUE ROTATION (Dec 15 12:5x). A spatial fragment has no outColor - ALBEDO and EMISSION are INPUTS to the
// lighting pipeline, which composes them afterwards - so a true output rotation is not available from here. It is
// available as an INPUT rotation only when the lighting is neutral: with a white key and a NEUTRAL fill, ALBEDO*light +
// EMISSION is a linear map with no colour cast, and rotating both inputs rotates the composed result exactly. That is
// why this arm runs at FT_AMBW=1 as well as at the shipped blue fill, and why the split is the test: if the split moves
// under the rotation, the lighting is not neutral and the rotation is not an output rotation.
uniform float uHueRot = 0.0;   // degrees, positive rotates toward orange
// THE CONTRAST STRETCH (Dec 15 13:4x). CHARACTERISED BEFORE USE, because the orthogonality claim depends on it:
//   ALBEDO' = clamp(pivot + k*(ALBEDO - pivot), 0, 1)
// It is STRICTLY MONOTONE in the interior and it CLIPS at both ends. So it is a monotone stretch only for pixels that
// do not reach 0 or 1; a clipped pixel is a non-monotone remap of that pixel's neighbourhood, and the skew of a clipped
// distribution need not deepen. The clip fraction is therefore part of the measurement, not an assumption.
// It is applied to ALBEDO only, which is exact for the body when the pale lift is 0: with no emission the surface is
// ALBEDO*light and a monotone remap of ALBEDO is a monotone remap of the body. k = 1.0 is the shipped value.
uniform float uCont = 1.0;
uniform float uContP = 0.62;   // pivot, in the body's own luminance band
uniform float uLimbK = 1.3;   // LIMB13 coefficient: 1.3 is the arm value, 0.0 removes the term
uniform float uRimT = -1.0;
uniform float uSpecB = 0.40;   // pale body SPECULAR, shipped 0.40
uniform float uRoughB = 0.45;  // pale body ROUGHNESS, shipped 0.45
uniform float uRimB = 0.30;    // pale body RIM, shipped 0.30    // RIM_TINT override for the cast test; negative leaves it at 0.6       // the highlight unit: 1 warms the moor's body and narrows its rim     // 1 cuts the membrane scatter, 2 also warms the moor's cast      // 1 and 2 narrow the free-edge fade, 3 also lowers its floor: the rim-sharpening unit   // the shading unit's switch: 1 rays, 2 gradient, 3 edge, set from FT_SHADE in main.gd
varying float vA;
varying vec2 vUV;
varying vec3 vLoc;
varying vec3 vWP;
varying float vD;
uniform vec3 uWaterCol = vec3(0.60,0.70,0.94);
float wcau(vec2 p, float t){
	float a = sin(p.x*3.1 + sin(p.y*2.3 + t*0.55)*2.0 + t*0.42);
	float b = sin(p.y*2.7 + sin(p.x*1.9 - t*0.47)*1.8 - t*0.31);
	return pow(max(a*b,0.0), 3.0);
}
float spine(float s){
	float t = clamp((s+0.48)/0.96, 0.0, 1.0);
	float x = t*13.0; int i = min(int(floor(x)), 12); float fr = smoothstep(0.0,1.0,x-float(i));
	return mix(uChain[i], uChain[i+1], fr);
}
void vertex(){
	vFid = COLOR.b * 8.0; vB = COLOR.r; vA = COLOR.g; vUV = UV; vLoc = VERTEX;   // * 8: the fin id is carried in 0..1, see procfish
	float s = VERTEX.x;
	float t = clamp((s+0.48)/0.96, 0.0, 1.0);
	float h = 0.02;
	float f0 = spine(s);
	float slope = (spine(s+h) - spine(s-h)) / (2.0*h);
	float ca = inversesqrt(1.0 + slope*slope); float sa = slope*ca;
	float zo = VERTEX.z;
	float fin = step(0.5, vFid);
	float br = 0.5 + 0.5*sin(uT*5.0);
	float head = 1.0 - smoothstep(0.05, 0.3, t);
	if (fin < 0.5) {
		zo *= 1.0 + head*br*0.05*(1.0+uLimp);
		VERTEX.y *= 1.0 + head*br*0.03*(1.0+uLimp);
	} else {
		float fl = (sin(uPhase*1.1 - t*5.5 - 1.2 + vA*2.0) + 0.55*sin(uPhase*0.7 - t*3.1 + vA*4.5 + vFid)) * (0.07 + 0.36*uAmp) + sin(uT*4.0 + vA*5.0 + vFid) * 0.02 * uLimp;
		float tailw = (vFid < 1.5) ? 1.6 : 1.0;
		zo += fl * vB * vB * tailw;
		VERTEX.y += sin(uT*3.0 + vA*4.0 + vFid*2.0) * 0.012 * vB * (0.4 + uLimp);
	}
	VERTEX.x = s - zo*sa;
	VERTEX.z = f0 + zo*ca;
	vWP = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vD = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
}
uniform sampler2D uScaleTex : repeat_enable, filter_linear_mipmap;
float scale_h(vec2 uv, out float edge){
	vec2 p = uv * vec2(34.0, 44.0);
	float row = floor(p.x);
	p.y += 0.5*mod(row, 2.0);
	vec2 c = vec2(fract(p.x) - 0.5, fract(p.y) - 0.5);
	// scale centred slightly forward; its rear arc overlaps the next row
	vec2 q = vec2((c.x + 0.18) * 1.0, c.y * 0.95);
	float d = length(q);
	float rim = smoothstep(0.50, 0.62, d) ;
	edge = rim * smoothstep(-0.15, 0.25, q.x) + 0.35*rim;
	float dome = smoothstep(0.62, 0.05, d);
	return dome * (0.55 + 0.45*smoothstep(-0.5, 0.5, -q.x)) ;
}
// FIN SCOPE TABLE (Dec 13 07:4x). Every term in this shader that depends on WHICH fin it is on belongs in this
// table, and the row is written BEFORE the render that measures the change. It exists because a term written for one
// fin was added with no scope at all, applied to every fin, and showed up only as an anomalous number on the dorsal
// that took a build and an A/B to chase. A term added without a row now shows up in the diff as a term with no row,
// the cheapest form of this check there is.
//
//   line   term                                  scope                 note
//   ----   -----------------------------------   -------------------   ------------------------------------------
//     42   fin = step(0.5, vFid)                  body against fin      vFid 0 is the body
//     50   tailw = (vFid < 1.5) ? 1.6 : 1.0        caudal only           vertex-side tail width
//    139   rf = (vFid < 1.5) ? 70 : 36             caudal 70, others 36  ray frequency
//    202   transmission, step(vFid, 1.5)           caudal only           measured on f_004's fan
//    214   rib alpha fade, step(vFid, 1.5)         caudal only           ribs lose opacity at the margin
//    232   rim cut, vFid < 2.5                     caudal and dorsal     the striation cutout
//    247   scattering emission, step(vFid, 1.5)    caudal only           membrane's own light
//    255   additive rib light, step(vFid, 1.5)     caudal only           backdrop-independent rib light
//  268-72  fid dump colour bands                  all five fins         debug path
//    274   hide body, vFid < 0.5                  body only             debug path
//
// vFid IS READ FROM COLOR.b IN EXACTLY ONE PLACE, line 34, as COLOR.b * 8.0. The id is carried in 0..1 because an
// 8-bit vertex colour clamps at 1.0 - writing 2.0 for the dorsal made every fin arrive as the caudal, and every
// per-fin term above was dead until that was found. procfish.gd asserts the range on every build.
void fragment(){
	float fin = step(0.5, vFid);
	vec3 col; float alpha = 1.0; vec3 emis = vec3(0.0);
	// RAYS WITH A BROKEN PERIOD AND A BRANCH (Dec 13 07:1x), HOISTED to the top of fragment() so the ray dump
	// can report the same ray2 the shading uses. The values are unchanged; only the scope moved.
	// FEWER, WIDER RAYS ON THE MOOR (Dec 13 08:0x). 70 here is 70/(2*pi) = 11 folds around the fan, and at a 134 px fan that
	// is a fold every 7 px - a density that cannot read as a fold at any contrast, which is why every contrast change this
	// run turned the volume up on the wrong waveform. 45 is 7 folds, the count the reference shows. The pale fish keeps 70:
	// its caudal is a near-uniform veil in f_004 and its folds are not what the reference is showing there.
	float rf = (vFid < 1.5) ? ((uDark > 0.5) ? 45.0 : 70.0) : 36.0;
	float warp = 0.22*rf*(0.6*sin(vA*2.0 + vFid*1.7) + 0.4*sin(vA*4.7 + vFid*2.9));
	float rayA = 0.5 + 0.5*sin(vA*rf + warp + 2.2*sin(vA*9.0 + vFid*3.0) + vFid) * (0.75 + 0.25*sin(vA*23.0 + vB*2.0));
	float rayB = 0.5 + 0.5*sin(vA*rf*2.0 + warp*2.0 + 1.9*sin(vA*13.0 + vFid) + vFid*1.3);
	float ray = mix(rayA, 0.55*rayA + 0.45*rayB, smoothstep(0.60, 1.0, vB));
	// SOFT PROFILE (Dec 13 08:0x): 0.35-0.9 was a near-step, and a step gives a hard edge, and a hard edge is what makes a
	// finger. 0.20-0.95 is a gradient over most of the spacing, which is what the reference's fold-to-membrane transition is.
	float ray2 = smoothstep(0.20, 0.95, ray);
	// FT_NORAY: ZERO THE STRIATION RATHER THAN SCALE IT (Dec 14 16:0x). The striation was eliminated as a MODULATION by
	// scaling its albedo and alpha depths to a quarter, and Main's correction says that proves it is not a modulation and cannot
	// prove it is not a BASE. This holds ray2 at its MEASURED MEAN over the pale caudal mask, 0.4464 (ray dump, t 23.50), which
	// removes every spatial difference the ray pattern makes - albedo striation, alpha striation, the rib-versus-gap alpha split,
	// the rib transparency and the rayOpaque term - while holding the mean so the fin's level is not confounded with the test.
	// PREDICTIONS, written before the render, read at FOLD SCALE in the 7 to 14 degree band with the shipped geometry pinned:
	//   (1) THE DISCRIMINATOR, and it is Main's: the fine-in-sharp correlation should go from +0.306 TOWARD ZERO, not merely lose
	//       amplitude. A base that drives the coupling, removed, removes the coupling.
	//   (2) if instead the fold-scale amplitude drops while the correlation stays near +0.306, the striation is a PASSENGER and
	//       something else drives both the amplitude and the coupling.
	//   (3) the expectation from the edge-length arm, which took the same correlation to -0.041: edge length and the ray pattern are
	//       two properties of the same geometry, so a coupling sensitive to one is plausibly carried by the other, and this arm is
	//       predicted to behave like that one rather than like the mesh arms, which left the correlation within 0.1.
	// FT_RAYRES: THE GRADED STRIATION LEVEL (Dec 14 16:3x, Main's correction). FT_NORAY removes our striation COMPLETELY while a
	// ray-direction smoothing on the reference removes its striation only PARTIALLY, so a surviving coupling on their side against a
	// collapsed one on ours would have two explanations the numbers could not separate. ray2 is therefore re-expressed as a residual
	// fraction about its measured mean, so our frame can be read at ANY striation level and the reference's point compared against the
	// point on our curve with the same residual rather than against the endpoint. 0 is the total removal FT_NORAY performed.
	ray2 = 0.4464 + uRayRes * (ray2 - 0.4464);   // uRayRes 1.0 is the shipped striation to the digit; 0.0 removes it
	if (fin < 0.5) {

		// UV SEAM PROBE (Dec 14 05:0x). The body's v runs 0..1 around the circumference and the lookup multiplies it by 25, so v = 0
		// and v = 1 meet along a line down the flank facing the camera, and a texture that does not tile in y jumps there.
		// uSeamShift rotates the seam to the far side: if the band MOVES with it, the band is the seam.
		float vv = vUV.y + uSeamShift;
		vv = vv - floor(vv);
		vec2 suv = vec2(vUV.x*9.0, vv*25.0);
		if (uScaleSoft > 0.0) suv += vec2(sin(vUV.y*7.3)*0.9, cos(vUV.x*5.1)*0.7) * uScaleSoft;
		if (uScaleBreak > 0.5) suv += vec2(sin(vUV.x*3.1 + vUV.y*5.7 + vFid*2.0), sin(vUV.y*4.3 - vUV.x*2.9 + vFid*1.3)) * 1.8;
		vec4 st = texture(uScaleTex, suv);
		if (uScaleBreak > 0.5) st = mix(st, texture(uScaleTex, suv*vec2(0.79,0.83) + vec2(0.37,0.61)), 0.5);
		if (uNoTex > 0.5) st = vec4(0.5,0.5,0.5,0.5);   // no texture at all: h = 0.5, edge = 0.5
		float h = st.a; float edge = 1.0 - st.b;
		if (uScaleBreak > 1.5) { h = mix(0.5, h, 0.40); edge = mix(0.5, edge, 0.40); }
		if (uScaleBreak > 2.5) {
			float graze = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.5);
			h = mix(0.5, h, 0.10 + 0.90*graze); edge = mix(0.5, edge, 0.10 + 0.90*graze);
		}
		float sNrm = (uScaleBreak > 1.5) ? 0.45 : 1.0;
		if (uNoNorm < 0.5) NORMAL = normalize(NORMAL + vec3((st.rg - 0.5) * 2.0, 0.0) * 0.22 * (1.0 - 0.70*uScaleSoft) * sNrm);
		// THE HIGHLIGHT'S SHAPE (Dec 13 13:3x). Judged on the crop, not measured: three instruments failed at the mask and
		// the property is visual. One smooth sweep from bright to dark across the body is what a perfectly smooth ellipsoid
		// reflecting a pale tank gives; the reference's body breaks that sweep into variation. uHl=3 roughens the surface
		// the reflection reads off - a stronger normal perturbation from the scale texture plus a coarse second lookup so
		// the breakup is at two scales rather than one - and mottles the albedo a little. No edge is introduced, because a
		// normal perturbation and a low-frequency albedo change both vary smoothly.
		vec4 st2 = texture(uScaleTex, vec2(vUV.x*2.7, vUV.y*7.0));
		// A LATER TERM ERASING AN EARLIER ONE, AGAIN (Dec 14 06:3x). uScaleSoft softened the perturbation two lines above and this
		// block OVERWROTE it with a stronger two-scale perturbation, so the flag moved the frame by 1.5 per cent of its high-frequency
		// energy and the ceramic hexagons stayed. The softening has to reach this assignment or it reaches nothing that matters.
		if (uHl > 2.5)
			NORMAL = normalize(NORMAL + (vec3((st.rg - 0.5) * 2.0, 0.0) * 0.34 + vec3((st2.rg - 0.5) * 2.0, 0.0) * 0.30) * (1.0 - 0.85*uScaleSoft) * sNrm);
		float back = smoothstep(-0.05, 0.16, vLoc.y);
		if (uNoGrad > 0.5) back = 0.5;
		vec3 pearl = mix(vec3(1.0,0.94,0.88), vec3(1.0,0.76,0.62), back*0.5);
		float belly = smoothstep(0.0, -0.12, vLoc.y);
		if (uNoGrad > 0.5) belly = 0.5;
		pearl = mix(pearl, vec3(1.0,0.95,0.90), belly*0.6);
		pearl *= (1.0 + uDorsK * (0.08*belly - 0.45*back));   // see uDorsK: luminance, not hue
		if (uMouthLine > 0.0) {
			float md = (vUV.x - 0.055) / 0.013;
			float mb = exp(-md * md);   // pow() with a negative base is undefined in GLSL, which is why the first attempt drew nothing
			float low = smoothstep(0.02, -0.05, vLoc.y);
			pearl = mix(pearl, vec3(0.16, 0.09, 0.07), mb * low * uMouthLine);
		}
		pearl *= (0.94 + 0.09*h) * (1.0 - 0.09*edge);
		pearl = mix(pearl, vec3(dot(pearl, vec3(0.33))), uScaleSoft*0.55);   // the tile contrast comes down, not the colour
		// head cap gets a touch more colour, belly pale
		// moor base and its specular/rim come down with it: SPECULAR 0.9 and RIM 0.7 on a black body is what
		// lifted the interior to 0.234, since a dark albedo cannot resist a strong specular plus a wide rim.
		vec3 moor = vec3(0.006,0.006,0.011) + h*vec3(0.022,0.020,0.034) + edge*vec3(0.0);
		// THE HIGHLIGHT UNIT (Dec 13 13:1x). Measured on the BODY alone, ours runs R-B -0.1180 against the reference's
		// -0.0134 - a strong blue sheen, which the whole-fish figure hid at -0.0416 - and its luma range p90-p10 is 0.209
		// against the reference's 0.165, which is the "one broad gradient with no breakup" the crop shows. uHl warms the
		// albedo and the backlight, and narrows the rim, which is what shapes the highlight.
		if (uHl > 0.5) moor = vec3(0.010,0.009,0.010) + h*vec3(0.024,0.021,0.023) + edge*vec3(0.0);
		if (uHl > 2.5) moor *= 1.0 + 0.55 * (st2.a - 0.5) * sNrm;
		// BODY IS FLAT CREAM. The dense reference curve belongs on the TAIL FAN, not the body: the
		// reference's body is nearly uniform warm cream from behind the gill to the peduncle, and
		// applying the curve here made the body a purple-grey with a hard gill edge - a hue the
		// reference does not contain anywhere. Kept as a uniform so the curve can be re-applied
		// where it belongs without refitting: FT_BODYGRAD=1 restores it.
		if (uBodyGrad > 0.5) {
			float u = clamp((vUV.x - 0.424) / 0.376, 0.0, 1.0);
			float t = clamp((u - 0.1) / 0.9, 0.0, 1.0) * 9.0;
			vec3 cc[10];
			cc[0] = vec3(0.575, 0.500, 0.503);
			cc[1] = vec3(0.615, 0.480, 0.471);
			cc[2] = vec3(0.577, 0.440, 0.443);
			cc[3] = vec3(0.690, 0.561, 0.571);
			cc[4] = vec3(0.653, 0.521, 0.553);
			cc[5] = vec3(0.644, 0.505, 0.538);
			cc[6] = vec3(0.681, 0.577, 0.625);
			cc[7] = vec3(0.715, 0.688, 0.798);
			cc[8] = vec3(0.736, 0.734, 0.892);
			cc[9] = vec3(0.853, 0.799, 0.940);
			int i0 = int(floor(t));
			vec3 grad = mix(cc[i0], cc[min(i0 + 1, 9)], fract(t)) * uScale;
			float detail = clamp(dot(pearl, vec3(0.299, 0.587, 0.114)) / 0.90, 0.60, 1.25);
			pearl = mix(pearl, grad * detail, 1.0 - uDark);
		}
		// BODY LEVEL AND WARMTH, from the station table: ours 0.862 0.813 0.832 against the reference's
		// 0.717 0.587 0.601 at mid-body - uniformly 0.15 too bright and R-G +0.049 against +0.130.
		// PALE FISH LEVEL (Dec 12 15:55). This dim was added to chase a station table that said our mid-body was
		// 0.862 0.813 0.832 against the reference's 0.717 0.587 0.601 - "uniformly 0.15 too bright". That
		// comparison was between two different reference frames with different water (the reference's water runs
		// from 0.042 to 0.700 across its fifty frames), and re-measured as fish-minus-water IN THE SAME FRAME the
		// sign is the other way: the reference's pale body sits about 0.20 ABOVE its water (f017: body 0.89,
		// water 0.688) and ours sits at it (-0.010). So the dim was chasing a mis-measured difference and made
		// the pale fish a ghost. Removed.
		float pmin = 1.0 - uPearlChroma;
		float pgrn = (uPearlG < 0.0) ? pmin : uPearlG;
		pearl *= mix(vec3(1.0), rot_hue(vec3(1.0, pgrn, pmin), uHueRot), 1.0 - uDark);
		col = mix(pearl, moor, uDark);
		// operculum line
		float side = smoothstep(0.35, 0.8, abs(cos(vUV.y*6.2831853)));
		float op = smoothstep(0.014, 0.0, abs(vUV.x - (0.30 + 0.05*sin(vUV.y*6.2831853*2.0)*0.0 + 0.05*(1.0-abs(sin(vUV.y*6.2831853)))))) * side;
		float cheek = smoothstep(0.30, 0.18, vUV.x) * side;
		col *= (1.0 - 0.35*op) * (1.0 - 0.05*cheek);
		if (uSocket > 0.0) {
		// darkest at the eye's edge, full brightness by 1.9 radii, so the skin approaches the iris instead of meeting it at an edge
		float de = length(vLoc - uEyeC);
		float k = 1.0 - smoothstep(uSocketR * 0.5, uSocketR * 1.9, de);
		col *= mix(1.0, 1.0 - uSocket, k);
	}
	ROUGHNESS = mix(uRoughB, 0.55, uDark); SPECULAR = mix(uSpecB, 0.10, uDark);
		// FT_HL=2 tests where the remaining blue lives. The albedo, the backlight and the rim moved R-B by 0.001, so it is
		// not any of them; a glossy body reflecting a pale blue tank is the remaining candidate, and roughness is the term
		// that decides how much of that reflection reaches the eye.
		if (uHl > 1.5) { ROUGHNESS = mix(uRoughB, 0.85, uDark); SPECULAR = mix(uSpecB, 0.02, uDark); }
		if (uNoSpec > 0.5) { ROUGHNESS = 1.0; SPECULAR = 0.0; }
		RIM = mix(uRimB, 0.06, uDark); RIM_TINT = 0.6;
		if (uRimT >= 0.0) RIM_TINT = uRimT;
		if (uHl > 0.5) RIM = mix(0.3, 0.035, uDark);
		BACKLIGHT = rot_hue(mix(vec3(0.25,0.14,0.10), vec3(0.03,0.02,0.05), uDark), uHueRot) * uBackK;
		if (uHl > 0.5) BACKLIGHT = rot_hue(mix(vec3(0.25,0.14,0.10), vec3(0.045,0.038,0.030), uDark), uHueRot) * uBackK;   // uBackK must be applied HERE too: uHl defaults to 3.0, so the line above overwrote it and the first sweep came back byte-identical
	} else {
		// RAYS WITH A BROKEN PERIOD AND A BRANCH (Dec 13 07:1x). A constant interval is what makes a fin read as a
		// manufactured comb: fifteen spokes of identical thickness at identical spacing. Two changes. The phase
		// gains a low-frequency warp whose slope varies the LOCAL period by roughly -30 to +80 per cent around
		// the fan, so no two gaps are equal. And past two thirds of the way out a second component at double the
		// frequency fades in, which reads as rays bifurcating toward the tip - the one feature of a betta's fin
		// this build had none of.
	// ray2 is computed ABOVE the body/fin split, not inside it, so the ray dump reads the SAME ray2 the
	// render uses. A dump that recomputed the formula could not measure the formula's drift from its replica.
		vec3 tipc = mix(vec3(1.0, 0.76, 0.64), vec3(1.0, 0.93, 0.80), clamp(uFanVal, 0.0, 1.0));   // one constant: 0 = old value fall, 1 = value held
		vec3 base = mix(vec3(1.0,0.94,0.88), tipc, uBaseGrad * smoothstep(0.1, 0.95, vB));   // uBaseGrad 0 removes the base-to-tip mix
		// MOOR VALUE (Dec 12 14:37): the dark fish's rendered interior measured 0.234 luminance against the
		// reference's 0.040, and the cause was here rather than in the albedo: the dark palette LIGHTENS toward
		// the tip (0.20,0.17,0.32) and the emission for uDark is a bright violet that adds up to 0.2 on its
		// own. That combination is the "navy fish with lighter blue highlights". Both come down; the pale
		// fish is untouched because every term is gated on uDark.
		vec3 mbase = mix(vec3(0.008,0.008,0.014), vec3(0.020,0.018,0.032), smoothstep(0.1, 0.95, vB));
		if (uSurf > 1.5) mbase = mbase + vec3(0.019, 0.010, 0.0);   // the cast: R-B -0.0416 to about the reference's -0.0226
		// RAY EDGES SURVIVE THE DIMMING (Dec 12 15:10). Dimming the dark body's light response matched the
		// reference's interior value (0.042 against 0.044) but the fin's ray lines lost ABSOLUTE contrast: the
		// striation amplitude at native scale fell with the mean, so at the size the fish is actually seen the
		// fan read as a solid black mass. Relative contrast rose, absolute contrast fell, and the eye reads
		// absolute. The modulation is therefore split from the level: the dark fin keeps its mean and gains a
		// 3.2x wider ray-vs-gap range, which is the same mean-preserving trick as a contrast stretch.
		// THE SHADING UNIT (Dec 13 11:2x). Three cues separate the reference's smooth graded mass from our layered sheet with
		// crisp bright rays, and they are switched separately by FT_SHADE so each can be shot on its own: 1 the rays, 2 the
		// gradient from the base outward, 3 the softness of the free edge. Unset, every value below is the shipped one.
		int shade = int(uShade + 0.5);
		// 1. THE RAYS. The moor's colour runs 0.60..1.56 with ray2, which is a hard bright/dark line between sheets; the
		// reference's streaks are internal variation inside a mass. Under shade 1 the range narrows to 0.78..1.28.
		float mB = 0.60; float mK = 0.96;
		if (shade == 1 || shade == 4 || shade == 5) { mB = 0.78; mK = 0.50; }
		col = mix(base * (0.956 + uRayMod*0.14*(ray2 - 0.40)), mbase * (mB + mK*ray2), uDark);   // uRayMod scales the pale fin's ray striation; 1.0 is the shipped 0.90 + 0.14*ray2
		// THE FAN'S VARIATION IS HUE, NOT VALUE. Reference base-to-tip value falloff is 0.044 and ours
		// was 0.150, while the reference's tip R-B is -0.196 and ours -0.113: light through a thin fin
		// picks up the water's colour and loses little brightness. So mix toward the water colour with
		// vB instead of darkening with it.
		// TRANSMISSION IS A FUNCTION OF POSITION ALONG THE FIN, not a constant: thick and warm at the
		// base, thin and water-coloured at the tip. A constant mix washed the base out.
		// TRANSMISSION ADDS LIGHT, IT DOES NOT ADD PIGMENT. A thin membrane passes more light and
		// washes toward the LIGHT's colour, near-white here, not the saturated water. The reference's
		// tip is 0.939 at R-B -0.032: bright and almost neutral. Onset at vB 0.35 keeps the base dense.
		// THE TRANSMISSION AMPLITUDE IS NOW A CONTINUOUS UNIFORM (Dec 14 21:0x, Main's point). It was a 0/1 switch with the amount hardcoded at 0.55,
		// so the arm could only be toggled, and a toggle cannot separate "wrong mechanism" from "amplitude too low". The difference image showed
		// this term brightening 10,338 px of the pale fan by 0.027 in luma against a 0.14 target - short by five - and a sweep is the only way to
		// tell those two apart. uFanTrans is now the amplitude itself: 0.0 is the shipped frame to the digit, so the guard hash must still MATCH,
		// and FT_FANTRANS=0.55 reproduces the old toggle-on arm exactly.
		{
			float tr = uFanTrans * smoothstep(0.35, 1.0, vB);
			col = mix(col, vec3(0.98, 0.97, 0.96), tr * (1.0 - uDark));
		}
		float rim = smoothstep(0.90, 1.0, vB);
		col += mix(vec3(0.12,0.04,0.02), vec3(0.10,0.06,0.18), uDark) * rim * uRimAdd;   // uRimAdd 0 removes the rim light
		// OPACITY IS THE LEVER, NOT ALBEDO (Dec 12 14:40): cutting the dark palette four-fold moved the
		// rendered interior only 0.172 to 0.148, which is the signature of a background showing through rather
		// than of a bright surface. At alpha 0.78 over water at 0.70 luminance the composite is 0.78*0.02 +
		// 0.22*0.70 = 0.17 - the measured value exactly. A black fish in water is nearly opaque to a viewer
		// looking at it against a lit background; the pale fish is the one that should stay translucent.
		alpha = mix(0.92, mix(uAFade, 0.985, uDark), smoothstep(0.08, 0.95, vB)) * mix((0.878208 + uAlphaMod*0.22*(ray2 - 0.4464)), (0.95 + 0.05*ray2), uDark);   // uAlphaMod scales the pale fin's alpha striation; 1.0 is the shipped 0.78 + 0.22*ray2
		// THE DARK FAN'S MEMBRANE TRANSMITS AND ITS RAYS DO NOT (Dec 13 06:5x). Measured on the reference's tail
		// in f_004 with a hand-placed polygon and two background estimators: the membrane transmits 0.22 to 0.44
		// of what is behind it, and the fin is BIMODAL at 0.08-0.17 (rays) and 0.58-0.75 (membrane) with a trough
		// between - two materials, not one graded one, about six to one in luma. The old comment here argued the
		// opposite ("a black fish in water is nearly opaque to a viewer looking at it against a lit background")
		// and set the dark arm to 0.985, which is why our fan reads as a flat black shape.
		// The gaps between rays now lose alpha toward the tip; the rays themselves keep theirs, so the two
		// materials are built into the same term that draws the rays.
		// PREDICTION, stated before the render: inside the fan's own mask the share of pixels between 0.25 and 0.55
		// luma rises from about 3 per cent to more than 20 per cent, the rays stay below 0.20, and the fin's
		// distribution goes from unimodal near 0.06 to bimodal. If the fin lightens UNIFORMLY instead, the ray2
		// term is not separating the two materials and this is the wrong mechanism.
		// SECOND STEP, because the first fell short of its own prediction: at 0.55 the share of fan pixels between
		// 0.25 and 0.55 luma went 6.1 to 11.3 per cent against a predicted 20, and the reference's membrane sits
		// at 0.58-0.75. Raised to 0.80 and started at vB 0.15 so the gaps reach the water's own brightness. If the
		// share does not pass 20 per cent now, the ray2 term is not separating the materials and the mechanism is
		// wrong rather than the amount.
		// SCOPED TO THE CAUDAL FAN (Dec 13 07:1x). The first version applied this to every fin, and the pelvic and
		// pectoral fins turned into combs of separated teeth because their geometry is thin enough that a gap
		// alpha of 0.2 is see-through. That was a regression introduced by this term and it is fixed by scoping it
		// to vFid < 1.5, the caudal fan, which is the only fin the transmission measurement was taken on.
		// MEMBRANE AT 0.80, ONSET 0.15 - REVERTED FROM 0.98/0.02 AFTER THE CROP JUDGED IT (Dec 13 07:9x). Two later changes
		// drove the water-frame ratio from 0.633 to 0.555 while the side-by-side against f_004 got WORSE: at 0.279 the gaps
		// between the rays read as gaps you can see the backdrop through, and the fan reads as a comb of separate strands,
		// where the reference is a continuous soft sheet with gentle folds. The number improved and the object did not, which
		// is the second time in one run that a composite ratio pointed away from the reference. The crop is the judge.
		alpha *= mix(1.0, 1.0 - 0.80*(1.0 - ray2), uDark * smoothstep(0.15, 1.0, vB) * step(vFid, 1.5));
		// THE RIBS LOSE OPACITY TOWARD THE MARGIN (Dec 13 07:3x, third attempt, and the only mechanism the probe
		// left standing). Two earlier attempts failed because they changed the ray MODULATION, and the probe showed
		// the contrast is not carried by modulation at all: the membrane reaches water brightness at 0.84 in the
		// outermost decile while the ribs stay opaque, so the gap has one transparent end and one black one. The
		// only way to close it is for the ribs themselves to become translucent toward the rim.
		// TARGET, stated as intent because no reference curve exists: outer contrast no greater than inner, ratio
		// below 1; below 2 counts as progress.
		// Rib alpha to 0.30 took the outer contrast only to 0.232 and the ratio to 4.34, because the membrane at
		// 0.856 is essentially the water while a rib at alpha 0.30 still composites to 0.57. For the outer contrast
		// to fall under the inner 0.053 the rib has to sit within about 0.11 of the membrane, which means a very
		// faint rib - which is what a ray thinning to nothing at the margin is.
		// SCOPED TO THE PALE FISH (Dec 13 07:4x). This term drives the RIBS toward alpha 0.10 in the outer half, which is the
		// opposite of what the moor needs: a black moor's rays are dense tissue over pale water and read as hard dark lines,
		// so they have to be driven toward OPAQUE. Leaving it on the moor would also cancel the term added below, which acts
		// on the same quantity - two terms pulling the same alpha in opposite directions is the defect this lane keeps finding.
		alpha *= mix(1.0, 0.10, ray2 * smoothstep(0.45, 1.0, vB) * step(vFid, 1.5) * (1.0 - uDark));
		// WIDEN THE OPACITY DIFFERENCE, HOLDING ITS MEAN (Dec 13 07:3x). The two-backdrop measurement put the caudal's
		// rib/gap contrast at 1.141 in the fin's own contribution but 1.018 in the composite, with alpha 0.738 on the
		// ribs against 0.719 in the gaps. Nineteen thousandths is the only part of the ray pattern surviving the
		// water, so the lever is the DIFFERENCE in opacity, not opacity itself: raising both makes the fin heavier
		// without making the pattern clearer, and another emission term pushes on the side the backdrop discards.
		// A real fin is thicker along the rays - the membrane between them is a few cells thick, the rays are
		// structural - so alpha following ray2 with real contrast is what the object is, not a shading trick.
		// THIS IS THE LAST ALPHA TERM, deliberately: two earlier attempts at rib contrast were eaten by later terms
		// in this chain, and a term that can be cancelled by the next line is not a term.
		// Held mean: the population mean of ray2 is 0.40, so 1 + k*(ray2 - 0.40) has mean 1 by construction.
		// PREDICTION, stated before the render: (1-alpha) rib/gap falls from 0.935 to below 0.85, the black-backdrop
		// ratio rises from 1.141 to above 1.30, the WATER-backdrop composite ratio rises from 1.018 to above 1.05,
		// and the fin's mean alpha stays within 0.03 of 0.73. If the outer third of the fan does not move while the
		// inner does, a later term is eating this one and that is the finding.
		alpha = clamp(alpha * (1.0 + 0.30 * (ray2 - 0.40) * (1.0 - uDark)), 0.0, 1.0);   // pale fish only
		// THE MOOR'S RAYS GO OPAQUE (Dec 13 07:4x). display = alpha*C + (1-alpha)*B with C for the moor's rays essentially
		// black: driving the ray's alpha toward 1 gives a rib contribution near zero while the gap keeps its share of the
		// backdrop, so the ray/membrane ratio falls toward the reference's 0.2. The 0.879 measured at k=0.30 was where that
		// coefficient stopped, not where the mechanism stops. 0.90 rather than 1.00 because a fully opaque rib composites to
		// the ray's own colour with no backdrop at all, which overshoots past the reference.
		// PREDICTION, stated before the render: the moor's caudal water-frame ray/membrane ratio lands between 0.15 and 0.35
		// (the reference's own value is near 0.2), its black-backdrop ratio rises above 1.6, and the PALE fish's water ratio
		// stays within 1.00-1.05 since both changes are scoped away from it.
		float rayOpaque = 0.90; float rayEdge0 = 0.60; float rayEdge1 = 0.90;
		if (shade == 1 || shade == 4 || shade == 5) { rayOpaque = 0.78; rayEdge0 = 0.45; rayEdge1 = 0.98; }
		alpha = mix(alpha, rayOpaque, smoothstep(rayEdge0, rayEdge1, ray2) * uDark);
		// FADE AT THE FREE EDGE (Dec 13 08:0x). The reference's fan dissolves into translucency at the margin; ours stopped with
		// rounded tips, which is the difference between a fin that ends and a fin that thins out. A ramp over the last quarter of
		// the fan's length, moor only, so the pale fish is untouched.
		// 2. THE GRADIENT. Denser at the base, thinner at the tip, so the fan reads as one object with depth instead of a
		// stack of sheets at one opacity.
		if (shade == 2 || shade == 4) alpha *= mix(1.0, mix(1.12, 0.72, smoothstep(0.05, 1.0, vB)), uDark);
		// 5. THE GRADIENT SCOPED AWAY FROM THE TIPS. The unscoped gradient cost 0.15 px of rim against the rays' 0.03, and
		// that cost is the alpha it removes at the tip by design. Here it is released back to 1.0 over the last 15 per cent
		// of vB, so the body keeps the density and the rim keeps the alpha it had.
		if (shade == 5) {
			float g = mix(1.12, 0.72, smoothstep(0.05, 1.0, vB));
			g = mix(g, 1.0, smoothstep(0.85, 1.0, vB));
			alpha *= mix(1.0, g, uDark);
		}
		// 3. THE EDGE. A further fade over the last fifth, narrow on purpose: the shipped fan was called a smudge when a
		// wide blur was tried, so this narrows the transition rather than widening it.
		if (shade == 3) alpha *= mix(1.0, mix(0.60, 0.12, smoothstep(0.82, 1.0, vB)), uDark);
		// THE RIM (Dec 13 12:1x). Measured on the same luma-crossing axis as the reference and normalised by body width,
		// our fan's edge is 6.00 per cent against the reference's 3.02 - twice as soft, and the reference figure is a
		// LOWER bound on crispness because its frame carries compression and motion blur, both of which widen a
		// transition. The free-edge fade below is the widest thing in the chain: it dissolves the last 28 per cent of vB.
		// uRim narrows it. 1: 0.88..1.0. 2: 0.94..1.0. 3: 0.88..1.0 with the floor at 0.15 instead of 0.35.
		float r0 = 0.72; float r1 = 1.0; float rfloor = 0.35;
		if (uRim > 0.5 && uRim < 1.5) { r0 = 0.88; }
		else if (uRim > 1.5 && uRim < 2.5) { r0 = 0.94; }
		else if (uRim > 2.5) { r0 = 0.88; rfloor = 0.15; }
		alpha *= mix(1.0, rfloor, smoothstep(r0, r1, vB) * uDark);
		// FT_SURF=3 lifts the moor's fan alpha toward opaque, on the measurement that cutting the membrane emission by
		// three quarters moved the share above 0.20 only from 36.03 to 27.11 per cent - so the bright pixels are mostly
		// the BACKGROUND SHOWING THROUGH, not emission. This is the test of that: if the alpha is the lever, this moves
		// the share again; if it does not, neither emission nor alpha explains it and the mask is measuring something else.
		if (uSurf > 2.5) alpha = mix(alpha, 1.0, 0.45 * uDark);
		// RIM: SERRATION TO SCALLOP (Dec 13 06:5x). The striation cutout ran at 95 and 17 radians of vA - about 15
		// and 3 cycles around the fan - with a 0.15 peak-to-trough swing in vB and a 0.05-wide smoothstep. At 1:1
		// that is a comb of 25 to 30 small teeth along the rim, which is what the 4x crop shows. The reference's
		// free edge is a smooth sweep with a handful of shallow scallops, 10 to 20 px on a 215 px radius, so the
		// target depth is 0.05 to 0.09 of the fan's length with ROUNDED tips, not 0.15 with points.
		// FIRST ATTEMPT AT THIS WAS TOO SOFT AND IS A RECORDED FAILED VARIANT. Widening the smoothstep to 0.13 did
		// drop perimeter/hull from 1.879 to 1.649 and removed the comb, but the 4x crop shows a featureless
		// blurred rim with no scallop structure, and the rim's own 10-90 width went 1.83 to 2.04 px (1.41 to 1.59
		// per cent of fish width) against the reference's 0.67 per cent. The roughness metric fell because the
		// edge was BLURRED, not because it was scalloped - the metric cannot tell those apart, which is why the
		// sharpness instrument has to run beside it.
		// SO THE TRANSITION IS NARROW AND THE ROUNDING COMES FROM THE FREQUENCY. A low-frequency shallow scallop
		// cut hard is what the reference's edge is: crisp at 0.67 per cent of fish width, lobes about a tenth of
		// the fan long.
		// PREDICTION, stated before the render: perimeter/hull stays below 1.80, the rim's 10-90 width falls back
		// below the 1.83 px it started at, its share of fish width falls below 1.41 per cent, and the 4x crop
		// shows distinct shallow scallops rather than a blur.
		if (vFid < 2.5 && uNoCut < 0.5) { float thr = 0.99 - 0.050*(1.0 - ray2) - 0.02*sin(vA*11.0); alpha *= 1.0 - smoothstep(thr-0.025, thr, vB); }
		float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
		// RAY EDGES MUST BE EMITTED, NOT ALBEDO-MODULATED (Dec 12 15:15). Widening the dark fin's ray modulation
		// in albedo changed the render by nothing at all - identical to four decimal places - because at a 0.042
		// body the fin's own albedo signal is about 0.003 while the post and water layers add a floor near 0.04.
		// The striations were not dimmed, they were buried. Anything that has to survive at this value has to be
		// EMITTED, which bypasses the lighting that the dimming removed. Pale fish untouched: the dark arm is
		// its own term.
		emis = mix(vec3(1.0,0.80,0.68) * (0.05 + 0.18*vB + 0.2*fres) * (0.6 + 0.8*ray2),
		           vec3(0.10,0.09,0.14) * (0.012 + 0.09*vB), uDark);   // ray2 factor removed, see the note above: it was the second rib light
		// THE MEMBRANE SCATTERS AS WELL AS TRANSMITS (Dec 13 07:0x). Transmission alone was the wrong model and
		// the measurement said so: the reference's membrane transmits only 0.22 to 0.44 of the background yet
		// sits at 0.58 to 0.75 luma, brighter than a 0.44 transmission of 0.70 water could ever be. A thin fin
		// scatters light as well as passing it, so the membrane needs its own brightness in the gaps between the
		// rays, and the rays stay dark. Both terms are gated on (1-ray2) so the two materials stay separate.
		// THE SURFACE UNIT (Dec 13 12:5x). The term above was added because "the reference's membrane transmits only 0.22
		// to 0.44 of the background yet sits at 0.58 to 0.75 luma". Measured on the reference's own fish mask, that cannot
		// be its membrane: the reference's whole fish has p90 luma 0.213 and p99 0.379, so almost nothing in it sits above
		// 0.38. Ours has p90 0.712 and 36 per cent of its pixels above 0.20 against the reference's 14. This term is the
		// largest single contributor - 0.62 * 0.55 = 0.34 of emission in the gaps - and it is what makes our fan read as a
		// lit veil rather than velvet. FT_SURF=1 cuts it to a quarter; 2 also warms the moor's cast, ours R-B -0.0416
		// against the reference's -0.0226.
		float memK = 0.55;
		if (uSurf > 0.5) memK = 0.14;
		emis += mix(vec3(0.0), vec3(0.62,0.60,0.66) * (1.0 - ray2) * smoothstep(0.20, 1.0, vB) * memK * step(vFid, 1.5), uDark);
		// THE RIB CARRIES ITS OWN LIGHT, ADDITIVELY (Dec 13 07:1x). Contrast at a given vB is rib_alpha * (rib
		// colour - backdrop), so a dark rib against the dark body reads 0.020 at the base while the same rib against
		// pale water reads 0.232 at the margin: the ribs are not fading, they are the same ribs against two
		// backdrops, and no alpha change can make a dark rib visible against a dark body by darkening it further.
		// An ADDITIVE term is backdrop-independent by construction because it adds rather than blocks.
		// TARGET: FLATNESS, not a ratio between fins. The margin's rib-to-membrane contrast should sit within a
		// factor of two of the base's. On the dorsal that is 0.019 at the base, so the margin must come under 0.038.
		// A/B RESULT (Dec 13 07:3x): zeroing this term returns the dorsal to exactly its prior 0.232 outer contrast
		// and 11.46 ratio, so the term WAS reaching the dorsal. The cause is not a bad gate - every gate in this
		// shader reads the multiplied vFid and all of them are correct - it is that THIS LINE HAD NO GATE AT ALL.
		// It is now scoped to the caudal, where it was measured to help (3.70 to 2.73), and the dorsal keeps its
		// previous state until its own coefficient is measured rather than inherited.
		// REMOVED (Dec 13 07:5x): the moor's additive rib light, emis += 0.58*ray2*smoothstep(0.40,1,vB)*0.90 on the caudal.
		// It was a light that scaled UP with ray2 on the one fish whose reference has the RAYS as the dark side (rays 0.08-0.17
		// luma against membrane 0.58-0.75 in f_004). Measured C on the moor's caudal was 0.0716 on the ribs against 0.0483 in
		// the gaps, 1.483, the wrong sign. Removed rather than reduced: a smaller wrong sign is still a wrong sign, and the
		// measurement would then be about whether the residual is small enough instead of whether the order is right.
		ROUGHNESS = 0.7; SPECULAR = 0.2;
		BACKLIGHT = rot_hue(mix(vec3(0.5,0.26,0.16), vec3(0.045,0.035,0.085), uDark), uHueRot);
		if (uDbg > 4.5 && uDbg < 5.5) { alpha = 0.0; }   // FIN HIDE: expose the water behind the fin
		if (uHideFins > 0.5) { alpha = 0.0; }          // BODY ALONE: the whole fin sheet drops out of the real material
	}
	float cf = wcau(vWP.xy * 2.4 + vec2(vWP.z * 0.7), uT);
	if (uNoCaust > 0.5) cf = 0.0;   // CAUSTIC PROBE: a world-space pattern with nodal lines is the last term that can crease a smooth surface
	float topf = smoothstep(-0.9, 0.9, vWP.y);
	float fogf = 1.0 - exp(-max(vD - 2.0, 0.0) * 0.5);
	col = mix(col, uWaterCol, fogf * (uNoFog > 0.5 ? 0.0 : 0.44));   // ARM: FOG44_MARKER doubled fog strength   // FOG ABLATION: uNoFog=1 removes the depth mix
	emis += uWaterCol * cf * (0.30 + 0.70 * topf) * 0.55;
	if (uDbg > 8.5) {
		// NORMAL DUMP (Dec 14 15:0x). Main's geometry check needs the fan's own view angle per angle around the arc, and the
		// normals are geometry rather than shading, so they can be measured instead of modelled: EMISSION carries NORMAL mapped
		// to 0..1. Opaque and unlit like every other dump. This branch must come FIRST in the chain, for the same reason the ray
		// dump does - a later branch's condition would swallow it.
		ALBEDO = vec3(0.0);
		EMISSION = NORMAL * 0.5 + 0.5;
		ALPHA = 1.0;
	} else if (uDbg > 7.5) {
		// RAY AND FISH DUMP (Dec 13 07:1x): red is the SHADER'S OWN ray2, green is fish identity (uDark, 1.0 for the
		// moor and 0.0 for the pale fish, set per instance in main.gd). Two things this buys, both previously guesses:
		// the Python replica of ray2 can be checked against the shader that actually draws the rays instead of being
		// trusted at the rim, and the caudal's rib/membrane ratio can be split by fish rather than pooled over two
		// fish that may have opposite contrasts. Opaque, like every other dump. This branch MUST come first in the
		// chain: the fid dump's condition is uDbg > 5.5 and would swallow any larger value, which it did on the first
		// attempt - the ray dump and the fid dump came out byte-identical.
		ALBEDO = vec3(0.0);
		EMISSION = vec3(ray2, uDark, 0.0);
		ALPHA = 1.0;
	} else if (uDbg > 5.5) {
		// FID DUMP: each fin painted by its own id, so a band can be NAMED before it is judged.
		vec3 code = vec3(1.0, 1.0, 1.0);
		if (vFid > 0.5 && vFid < 1.5) code = vec3(1.0, 0.0, 0.0);
		else if (vFid > 1.5 && vFid < 2.5) code = vec3(0.0, 1.0, 0.0);
		else if (vFid > 2.5 && vFid < 3.5) code = vec3(0.0, 0.0, 1.0);
		else if (vFid > 3.5 && vFid < 4.5) code = vec3(1.0, 1.0, 0.0);
		else if (vFid > 4.5) code = vec3(0.0, 1.0, 1.0);
		ALBEDO = vec3(0.0); EMISSION = code;
		ALPHA = (uHideBody > 0.5 && vFid < 0.5) ? 0.0 : 1.0;   // hide the body so no code can blend
	} else if (uDbg > 3.5 && uDbg < 4.5) {
		// ALPHA DUMP: the fin's own alpha as greyscale, unlit, opaque. 1.0 = fully fin, 0 = pure water.
		ALBEDO = vec3(0.0);
		EMISSION = vec3(alpha);
		ALPHA = 1.0;
	} else if (uDbg > 1.5) {
		ALBEDO = (fin < 0.5) ? vec3(1.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0);
		EMISSION = vec3(0.0);
		ALPHA = alpha;
	} else if (uDbg > 0.5) {
		// RAY COORDINATES, NOT MESH UV (Dec 13 07:2x). This dump wrote (vUV.x, vUV.y) until now, and the ray pattern
		// does not read vUV at all: vertex() sets vA = COLOR.g and vB = COLOR.r, which procfish.gd fills with the
		// parametric grid coordinates (a, b), while vUV = UV is a separate parametrisation used for texture lookups.
		// So every split computed from this dump was computed from the wrong pair of numbers, and the mean error of
		// the Python replica against the shader's own ray2 was 0.36 out of 1.00 - which is what a wrong pair looks
		// like. Blue carries fish identity (uDark, per instance in main.gd) so one dump says which fish a pixel is.
		ALBEDO = vec3(vA, vB, uDark);
		EMISSION = vec3(0.0);
		// ALPHA FORCED TO 1 (Dec 13 07:6x). With ALPHA = alpha the background shows through wherever the fin is
		// transparent, so the UV of exactly the MEMBRANE pixels - the ones a rib-versus-membrane split needs most -
		// arrive mixed with the water's colour. A UV dump must be opaque to be a UV dump.
		ALPHA = 1.0;
	} else {
		// LIGHT RESPONSE (Dec 12 15:00). The moor's interior read 0.142 display against the reference's 0.040.
		// Decomposition, measured: ambient energy 0 moves 0.142 -> 0.123; ambient AND the directional light at 0
		// moves it to 0.059; hiding the water plane collapses the whole frame, so the lights-off figure is not a
		// fish-only floor - the water in front is lit by the same lights. What survives every test is that the
		// moor is being lit like the pale fish. A near-black fish under water returns almost nothing: only its
		// rim catches light. Dimming the dark body's light response to 0.18 of its albedo puts the interior at
		// 0.042 display, against the reference's 0.040, with the body reading black, the eye highlight and the
		// blossoms on the fin still readable and the fin rays still visible.
		// OPERCULUM (Dec 14 16:0x). A gill cover reads as a ridge, not a stripe: the darkest line is the crease, and behind
		// it the cover lifts slightly proud of the flank. Pale fish only - the moor's own cover is not this unit's question.
		if (uOperc > 0.5 && uDark < 0.5) {
			// the curve: the line runs from the top of the flank down and BACK toward the belly, so a fixed u would draw a
			// ring round the fish. v = 0.5 is the camera-facing flank; the bow is symmetric about it.
			// THE SHAPE OF THE FREE EDGE (Dec 14 16:0x). A gill cover's rear margin is a crescent: it is furthest BACK at
			// mid-flank and comes forward again at the dorsal midline and at the belly, where the two ends meet the body's
			// own surface. v = 0 and v = 1 are the belly seam and v = 0.5 is the dorsal midline, so abs(sin(2*pi*v)) is
			// zero at both ends and one on each flank - which is the crescent, symmetric, and independent of yaw.
			float bow = 0.025 * abs(sin(6.28318 * vUV.y));
			float du = (vUV.x - (uOpercU - bow)) / uOpercW;
			float ridge = exp(-du*du);
			// THE LIFT IS GONE (Dec 14 16:1x). A 6 per cent brightening behind the crease moved the body's median from 0.7716 to
			// 0.7802 and out of its band. The crease alone is the feature; a cover standing proud of the flank is a shape the
			// head does not have yet, and adding light for a shape that is not there is the same error as a term that erases one.
			// IT MUST FADE WHERE THE SURFACE TURNS AWAY (Dec 14 16:1x). A crease drawn at constant depth ends at the silhouette in a
			// hard blunt tip, which is what a painted stripe looks like and what a gill cover never does. The margin is a real edge,
			// so it fades as the flank goes edge-on instead of stopping.
			float fade = smoothstep(0.02, 0.22, clamp(dot(NORMAL, VIEW), 0.0, 1.0));
			col *= 1.0 - uOpercD*ridge*fade;
			// THE NORMAL TILT IS HALVED (Dec 14 16:1x). At u = 0.41 the crease sits where the flank is brightest, and the 0.10 tilt
			// moved the body's median from 0.7716 to 0.7565 - a broad shading change for a line three pixels wide, which is the
			// tilt doing the work and not the crease. 0.05 keeps the crease and gives back most of the median.
			NORMAL = normalize(NORMAL + vec3(0.0, 0.0, 0.05*ridge*fade));
		}
		ALBEDO = mix(col + vec3(1.0,0.7,0.5)*uPulse*0.05, col*0.18, uDark);
		if (uCont != 1.0) {
			ALBEDO = clamp(vec3(uContP) + uCont * (ALBEDO - vec3(uContP)), 0.0, 1.0);
		}
		// PALE FISH LIFT (Dec 12 16:00). Albedo cannot do this: scaling pearl by 1.30 rendered BIT-IDENTICAL to
		// 1.0 because the palette's bright end is already at the clamp, so the body's level is capped by albedo.
		// Emission adds directly (the pipeline measured 1:1) and, being proportional to col, keeps the body's own
		// shading pattern instead of flattening it. Target from the same-frame instrument: the reference's pale
		// body sits 0.197 to 0.203 above its water; ours sat 0.053 below after the old dim was removed.
		emis += (1.0 - uDark) * col * uPaleLift;
		// MOOR IRIDESCENCE (Dec 12 16:15). The reference's moor is blue-dominant over 78 per cent of its body
		// (B-R above 0.02, reaching +0.447 on the flank patch, sheen hue 241 deg, sat 0.34) against ours at 14
		// per cent and a maximum of +0.075. Its sheen centroid moves across frames (u 0.49/0.58/0.34/0.32), so
		// it is view-dependent rather than a painted patch - a grazing-angle term, not a decal. Fresnel gated so
		// the flank catches it and the face-on body does not, which is also why the interior value barely moves.
		emis += uDark * vec3(0.17, 0.20, 0.46) * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.2);
		float nvv = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float fnL = clamp((nvv - 0.035) / 0.159, 0.0, 1.0);
	emis += uLimbK * fnL;   // ARM: LIMB13_MARKER, now a uniform so the term can be ablated; shipped value was 1.3
	EMISSION = emis;
		if (uThickDbg > 0.5) {
			float nv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
			float pxs = clamp(length(fwidth(vWP)) * 40.0, 0.0, 1.0);
			// B: THE GEOMETRY ITSELF (Dec 15 13:5x). The body is a section swept along x, so the surface point's own
			// local z IS its half-depth at that station. That is thickness read from the mesh rather than from a
			// formula or from screen space: no replica to drift (proc.gdshader:593 warns about exactly that), no
			// pixel units, no dependence on the camera. Scaled by 4 only to fill the 0..1 dump range.
			// SIGN CONVENTION, stated before the read: large = THICK for all three. rprof is a FRACTION OF FULL
			// DEPTH rising from 0 at the snout to 1.0, so large rprof = thick. The span is also large = thick. So a
			// VALID proxy must POSITIVELY correlate with the span, and must ANTI-correlate with luminance.
			float geo = clamp(abs(vLoc.z) * 4.0, 0.0, 1.0);
			if (uThickDbg > 1.5) {
				// (uFishIdx + 1) so that index 0 is distinguishable from an unwritten pixel, which is black.
				ALBEDO = vec3(0.0); EMISSION = vec3((uFishIdx + 1.0) / 8.0, 0.0, 0.0); ROUGHNESS = 1.0; SPECULAR = 0.0;
			} else {
				ALBEDO = vec3(0.0); EMISSION = vec3(nv, pxs, geo); ROUGHNESS = 1.0; SPECULAR = 0.0;
			}
		}
		// THE DUMP MUST NOT BE BLENDED (Dec 15 10:4x). This line ran unconditionally after the index branch, so wherever
		// the body is translucent the index's R was multiplied by alpha against a dark background: R dropped, the decode
		// round()ed to the wrong index, and a band across the body's thin bright area came back unassigned or silently
		// credited to the OTHER fish. The index is an identity, not a colour, so it is emitted opaque. alpha is declared
		// at line 180 in this same scope, so this needs no new variable - the earlier attempt that declared one broke the
		// shader outright and painted nothing.
		ALPHA = (uThickDbg > 1.5) ? 1.0 : alpha;
	}
}
