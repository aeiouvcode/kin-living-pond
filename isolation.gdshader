// PER-CLASS ISOLATION MASK (Dec 17 00:5x). One frame per class, with every other mesh hidden and painted MAGENTA before
// it is hidden, so a mesh that fails to hide announces itself instead of contaminating the mask.
//
// WHY THIS REPLACES THE COMPOSITE INDEX FRAME: matidx.gdshader forces ALPHA = 1.0 with depth_draw_always, so a transparent
// quad paints the area of its GEOMETRY. The pale fish's eye quad is far larger than the iris and, at alpha 1, it covered
// the body: pearl/proc came back as 774 px and the eye as 440,086. A composite frame cannot separate classes that occlude
// each other, so each class is rendered alone.
//
// uCol is set per mesh by the dump pass: white for the class being measured, magenta for everything else.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_always, blend_mix;
uniform vec3 uCol = vec3(1.0, 1.0, 1.0);
void fragment() {
	ALBEDO = uCol;
	EMISSION = vec3(0.0);
	ALPHA = 1.0;
}
