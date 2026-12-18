shader_type canvas_item;
uniform sampler2D scr : hint_screen_texture, filter_linear, repeat_disable;
uniform vec4 uR[8];
uniform float uAsp = 0.56; uniform float uT; uniform float uBowl; uniform vec3 uBg; uniform float uCA = 0.003; uniform vec2 uTilt; uniform float uSurf = 2.0; uniform float uGlass = 0.0;
void fragment(){
	vec2 uv = SCREEN_UV;
	vec2 p = (uv-0.5)*vec2(uAsp,1.);
	vec2 d = 0.0014*vec2(sin(uv.y*24.+uT*1.2+sin(uv.x*9.+uT*0.5)), cos(uv.x*21.+uT*1.0));
	d += 0.0016*vec2(sin(uv.y*7.-uT*0.7), sin(uv.x*6.+uT*0.6))*length(uTilt);
	for(int i=0;i<8;i++){
		float amp = uR[i].w;
		if(amp>0.){
			vec2 c = (uR[i].xy-0.5)*vec2(uAsp,1.);
			float age = uR[i].z;
			vec2 dv = p-c; float r = length(dv);
			float front = age*0.55;
			float w = exp(-pow((r-front)*14.,2.));
			d += normalize(dv+vec2(1e-5))*sin((r-front)*70.)*w*0.0035*amp*exp(-age*1.8);
		}
	}
	d.x /= uAsp;
	vec2 suv = uv + d;
	vec3 col;
	if(uBowl>0.){
		float r = length(p);
		float R = uBowl;
		float k = r/R;
		if(k<1.){
			vec2 lp = p*(0.96+0.05*k*k*k);
			vec2 buv = 0.5+lp/vec2(uAsp,1.)+d;
			vec2 dir = normalize(p+vec2(1e-5))/vec2(uAsp,1.);
			float ca = uCA*k*k*k;
			col = vec3(texture(scr,buv+dir*ca).r, texture(scr,buv).g, texture(scr,buv-dir*ca).b);
			float wy = (p.y/R);
			float wsurf = -0.28 + sin(p.x*18.+uT*1.4)*0.006 + uTilt.x*p.x/R*0.15;
			float inw = smoothstep(wsurf-0.004, wsurf+0.004, wy);
			col = mix(col, col*vec3(0.9,0.94,1.0)+vec3(0.0,0.02,0.05), inw*0.75);
			col += smoothstep(0.012,0.0,abs(wy-wsurf))*0.35*(1.0-k*0.3);
			col += vec3(0.9,0.95,1.0)*smoothstep(0.85,1.0,k)*0.18;
			col *= 1.0-0.05*k;
		} else {
			col = uBg*(1.0-0.1*smoothstep(1.0,2.0,k));
			float sh = smoothstep(1.14,1.0,k);
			col *= 1.0-0.12*sh;
		}
		float rim = smoothstep(0.012,0.0,abs(k-1.0)*R);
		col += rim*0.45;
		col += smoothstep(0.03,0.0,abs((p.y*0.6+p.x*0.9)/R+0.72)*R)*step(k,1.0)*0.12;
	} else {
		vec2 dir = normalize(p+vec2(1e-5))/vec2(uAsp,1.);
		float k = length(p)*1.4;
		float ca = uCA*k*k;
		float sy = 1.0-uSurf;
		bool mir = false;
		if(uSurf<1.0){
			float wl = sy + sin(uv.x*14.+uT*1.3)*0.002 + sin(uv.x*31.-uT*0.9)*0.0012;
			if(uv.y < wl){
				float dist = wl-uv.y;
				suv = vec2(uv.x + sin(uv.y*55.+uT*2.1+uv.x*8.)*0.004*(0.3+dist*6.), wl+dist) + d;
				mir = true;
			}
		}
		if(uGlass>0.5){
			float ex = min(uv.x,1.-uv.x);
			float sgn = uv.x<0.5?1.:-1.;
			float strip = smoothstep(0.09,0.0,ex);
			suv.x += sgn*strip*strip*(0.035+0.02*uGlass);
		}
		col = vec3(texture(scr,suv+dir*ca).r, texture(scr,suv).g, texture(scr,suv-dir*ca).b);
		if(mir){ col = col*0.78 + vec3(0.12,0.17,0.2)*(0.6+0.4*uv.y); }
		if(uGlass>0.5){
			float ex = min(uv.x,1.-uv.x);
			col += smoothstep(0.005,0.0,abs(ex-0.075))*0.28*(0.5+0.5*uGlass*0.6);
			col += smoothstep(0.02,0.0,abs(ex-0.063))*0.06;
			col *= 1.0-0.18*smoothstep(0.075,0.0,ex)*(uGlass-0.5);
		}
	}
	COLOR = vec4(col,1.0);
}
