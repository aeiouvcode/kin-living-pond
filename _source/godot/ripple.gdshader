shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_add;
uniform float p;
void fragment(){
	float d = length(UV-0.5)*2.;
	float r = p;
	float ring = smoothstep(0.08,0.0,abs(d-r))*(1.-p);
	ALBEDO = vec3(0.7,0.85,1.0)*ring*0.8;
	ALPHA = ring;
}
