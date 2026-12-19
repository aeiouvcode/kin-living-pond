shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled;
uniform vec3 uCol; uniform float uWhite;
void fragment(){
	vec2 q = (UV-0.5)*2.;
	float d = length(q);
	float a = smoothstep(1.0,0.97,d);
	float rim = smoothstep(0.55,1.0,d);
	vec3 col = uCol;
	col += uWhite*vec3(0.0,0.0,0.02) - rim*0.08*uWhite;
	col = mix(col, vec3(0.75,0.8,1.0), rim*(1.-uWhite)*0.35);
	float hl = smoothstep(0.35,0.0,length(q-vec2(-0.35,-0.4)));
	col += hl*0.2*(1.-uWhite)+hl*0.03;
	ALBEDO = col;
	ALPHA = a*0.94;
}
