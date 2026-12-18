shader_type spatial;
render_mode unshaded, depth_draw_never;
uniform float uT; uniform vec3 uTop; uniform vec3 uBot; uniform float uRays; uniform float uSurf; uniform float uDark; uniform vec2 uTilt;
void fragment(){
	vec2 uv = vec2(UV.x, 1.-UV.y);
	vec3 c = mix(uBot, uTop, smoothstep(0.0,1.0,uv.y));
	vec2 p = uv*vec2(5.,9.);
	float cau = sin(p.x*2.1+sin(p.y*1.7+uT*0.6)*1.5+uT*0.4)*sin(p.y*2.3+sin(p.x*1.3-uT*0.5)*1.6-uT*0.3);
	cau = pow(max(cau,0.),3.);
	float cs = mix(0.06, 0.12, uDark);
	c += cau*cs*smoothstep(0.7,0.0,uv.y);
	float rays = pow(max(sin((uv.x+uv.y*0.3+uTilt.x*0.1)*9.+uT*0.2)*0.5+0.5,0.),4.)*smoothstep(0.3,1.0,uv.y)*0.06*uRays;
	c += rays;
	float vig = smoothstep(1.1,0.3,length((uv-0.5)*vec2(1.0,0.8)));
	c *= mix(0.85,0.55,uDark)+mix(0.15,0.45,uDark)*vig;
	if(uSurf < 1.0){
		float wl = uSurf + sin(uv.x*14.+uT*1.3)*0.002 + sin(uv.x*31.-uT*0.9)*0.0012 + uTilt.x*(uv.x-0.5)*0.03;
		float above = smoothstep(wl-0.001, wl+0.003, uv.y);
		vec3 air = mix(uTop*1.12+0.06, uTop*1.2+0.12, uv.y);
		c = mix(c, air, above);
		float line = smoothstep(0.006,0.0,abs(uv.y-wl));
		c += line*0.55;
		c += smoothstep(0.05,0.0,wl-uv.y)*(1.-above)*0.08;
	}
	ALBEDO = c;
}
