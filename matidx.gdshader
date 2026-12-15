// PER-MATERIAL INDEX DUMP (Dec 15 10:3x). A different program that reads the same vertex buffer, in the same spirit as
// dbg.gdshader: it answers "which mesh owns this pixel", not "what does this mesh look like".
// Writes R = (i+1)/64 so that 0.0 means "no mesh painted this pixel" - the residual Main requires to be zero.
// KNOWN LIMIT, stated rather than hidden: ALPHA is forced to 1.0, so a transparent quad reports the area of its
// GEOMETRY, not the area it visibly covers. For opaque meshes the two are the same. Every per-material number this
// instrument produces for a transparent mesh is an UPPER BOUND and is labelled so in the table.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_always, blend_mix;
uniform float uIdx = 0.0;
void fragment() {
	ALBEDO = vec3(uIdx / 64.0, 0.0, 0.0);
	EMISSION = vec3(0.0);
	ALPHA = 1.0;
}
