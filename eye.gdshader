shader_type spatial;
render_mode cull_back;
uniform float uPhase; uniform float uAmp; uniform float uBend; uniform float uLimp; uniform float uT; uniform float uShim;
uniform vec3 uLook = vec3(0.0,0.0,1.0);
uniform vec3 uOut = vec3(0.0,0.0,1.0);
uniform vec3 uCenter = vec3(0.0);
uniform float uDark = 0.0;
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
	float zo = uCenter.z + VERTEX.z * 1.0;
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
	vec3 iris = mix(vec3(0.93,0.60,0.282), vec3(0.62,0.34,0.16), smoothstep(0.25,0.75,ang));
	vec3 col = mix(sclera, iris, 1.0 - smoothstep(0.62, 0.72, ang));
	col = mix(col, vec3(0.015,0.012,0.012), 1.0 - smoothstep(0.19, 0.235, ang));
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
	float c1 = smoothstep(0.93, 0.975, dot(n, normalize(vec3(-0.35, 0.5, 0.8))));
	float c2 = smoothstep(0.97, 0.99, dot(n, normalize(vec3(0.4, -0.35, 0.85))))*0.5;
	float tw = 0.9 + 0.1*sin(uT*2.0 + uShim);
	float seed = uShim - uT;
	float ph = fract((uT + seed*2.3) / 6.0);
	float blink = smoothstep(0.0, 0.012, ph) * (1.0 - smoothstep(0.02, 0.045, ph));
	blink = max(blink, 0.0);
	float lid = smoothstep(0.5 - blink*1.6 - 0.05, 0.5 - blink*1.6 + 0.05, vL.y*0.5 + 0.5 - 0.0);
	vec3 skin = mix(vec3(0.88,0.68,0.58), vec3(0.05,0.05,0.08), uDark);
	col = mix(col, skin, lid*step(0.001, blink));
	ALBEDO = col;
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
	EMISSION = (vec3(1.0,0.8,0.55)*fr*0.35 + catchCol*(c1*tw + c2*blob2)*mix(1.4, uEyeSpec, step(0.5, uEyeVal)) + emit_tint*0.12*emit_face) * (1.0 - lid*step(0.001, blink)*0.7);
	// THE INTERIOR RENDERS PALE (Dec 13 15:0x). The albedo under the face is already 0.035, but at ROUGHNESS 0.05 with
	// SPECULAR 1.0 the eye is a mirror, and a mirror pointed at a bright tank reflects the tank - which is why the matched
	// crop showed a pale interior where the reference has a dark dome with one small sheen. uEyeRough lets that be tested
	// without touching the shipped material, which never sets uEyeVal and so keeps ROUGHNESS 0.05.
	ROUGHNESS = mix(0.05, uEyeRough, step(0.5, uEyeVal)); SPECULAR = mix(1.0, uEyeSpecP, step(0.5, uEyeVal));
}
