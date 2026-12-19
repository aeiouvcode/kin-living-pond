shader_type spatial;
render_mode unshaded, depth_draw_never;
uniform float uT; uniform vec3 uTop; uniform vec3 uBot; uniform float uRays; uniform float uSurf; uniform float uDark; uniform vec2 uTilt;
uniform float uCau = 0.0;   // caustic light, OFF by default: the reference water has none
float wcaustic(vec2 p, float t){
	vec2 q = p;
	float v = 0.0;
	for (int i = 0; i < 3; i++) {
		float fi = float(i);
		q += vec2(sin(q.y*1.7 + t*0.5 + fi*1.3), cos(q.x*1.5 - t*0.43 + fi*0.9)) * 0.55;
		// RIDGES, not spots. The product of two sines peaks where both peak, which gives one hot
		// blob; 1-|sin| is a thin bright line, which is what caustic light actually looks like.
		v += pow(1.0 - abs(sin(q.x*2.3 + sin(q.y*1.9 + t*0.6))), 9.0);
	}
	v /= 3.0;
	return v * 2.2;
}

void fragment(){
	vec2 uv = vec2(UV.x, 1.-UV.y);
	// a real vertical gradient over the whole height: light at the surface, deeper and cooler at
	// the floor. The old curve was a smoothstep raised to 0.72, which put almost all of the change
	// in the top fifth and left the rest a flat wash.
		// the mode's two colours carry the gradient; the reference's own water is nearly FLAT vertically
	// (median top-minus-bottom value difference 0.008 across the 11 blossom-scene frames), so the
	// shader does not add a darkening of its own any more
	vec3 c = mix(uBot, uTop, pow(clamp(uv.y, 0.0, 1.0), 1.20));
	vec2 p = uv*vec2(5.,9.);
	float cau = wcaustic(p*1.10, uT*1.10);
	float cs = mix(0.20, 0.26, uDark);
	// caustic light brightest near the surface and breaking up with depth, per the brief
	c += uCau*min(cau, 1.4)*cs*smoothstep(0.30,0.85,uv.y)*smoothstep(1.02,0.62,uv.y);
	float cau2 = wcaustic(uv*vec2(3.4,4.6), uT*0.85);
	c += uCau*cau2*0.05*mix(0.75,1.25,uDark)*smoothstep(0.10,0.95,uv.y);
	float haze = smoothstep(0.0,1.0,uv.y);
	c = mix(c, c*0.93 + uTop*0.07, haze*0.35);
	float ax = uv.x + (1.0-uv.y)*0.55 + uTilt.x*0.05;
	float r1 = sin(ax*7.0+uT*0.18)*0.5+0.5;
	float r2 = sin(ax*13.0-uT*0.11+1.7)*0.5+0.5;
	float rays = smoothstep(0.45,0.95,r1*0.65+r2*0.35)*smoothstep(0.15,1.0,uv.y)*0.0*uRays;
	c += vec3(1.0,0.98,0.92)*rays;
	float vig = smoothstep(1.1,0.3,length((uv-0.5)*vec2(1.0,0.8)));
	// no vignette in the light modes: the reference's centre-minus-corner is -0.010, i.e. none
	c *= mix(1.0,0.55,uDark)+mix(0.0,0.45,uDark)*vig;
	if(uSurf < 1.0){
		float wl = uSurf + sin(uv.x*14.+uT*1.3)*0.002 + sin(uv.x*31.-uT*0.9)*0.0012 + uTilt.x*(uv.x-0.5)*0.03;
		float above = smoothstep(wl-0.001, wl+0.003, uv.y);
		vec3 air = mix(uTop*1.02, uTop*0.96, smoothstep(wl, 1.0, uv.y));
		c = mix(c, air, above);
		c += vec3(0.9,0.95,1.0)*smoothstep(0.075,0.0,1.0-uv.y)*0.035;
		float line = smoothstep(0.004,0.0,abs(uv.y-wl));
		c += line*0.34;
		float men = smoothstep(0.055,0.0,wl-uv.y)*(1.-above);
		c += men*(0.018 + 0.012*sin(uv.x*38.+uT*1.9));
	}
	ALBEDO = c;
}
