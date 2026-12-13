// DEBUG SILHOUETTE PASS (Dec 13 09:1x). NOT the material under test: a different program that happens to read the same
// vertex buffer. Unshaded, opaque, no depth prepass, no texture, no alpha but 1.0 - so it paints every pixel the geometry
// owns, which is exactly what the shape question needs and exactly what the fish material could not deliver: its depth
// prepass culls the translucent membrane before any dump branch can paint it, and a prepass-off build of the fish material
// moves the visible frame in 0.67 per cent of the image, so it cannot be used to describe the shipped animal.
// Writes each fin its own flat code, the body white, and hides the fish not selected, so one render is one animal.
shader_type spatial;
render_mode unshaded, cull_disabled;
uniform float uDark = 0.0;
uniform float uSel = -1.0;
uniform float uBodyOnly = 0.0;   // 1.0 discards every fin: the body's own silhouette, so its width is an anchor no fin change can move      // -1 draws every fish; 0.0 draws the pale fish only; 1.0 the moor only
varying float vFid;
void vertex() { vFid = COLOR.b * 8.0; }
void fragment() {
	if (uSel >= 0.0 && abs(uDark - uSel) > 0.25) { discard; }
	if (uBodyOnly > 0.5 && vFid > 0.5) { discard; }
	vec3 code = vec3(1.0, 1.0, 1.0);
	if (vFid > 0.5 && vFid < 1.5) code = vec3(1.0, 0.0, 0.0);
	else if (vFid > 1.5 && vFid < 2.5) code = vec3(0.0, 1.0, 0.0);
	else if (vFid > 2.5 && vFid < 3.5) code = vec3(0.0, 0.0, 1.0);
	else if (vFid > 3.5 && vFid < 4.5) code = vec3(1.0, 1.0, 0.0);
	else if (vFid > 4.5) code = vec3(0.0, 1.0, 1.0);
	ALBEDO = code;
	EMISSION = vec3(0.0);
	ALPHA = 1.0;
}
