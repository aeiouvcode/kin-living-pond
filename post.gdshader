shader_type canvas_item;
uniform sampler2D scr : hint_screen_texture, filter_linear, repeat_disable;
uniform vec4 uR[8];
uniform float uNet = 1.0; uniform float uWaterGrade = 1.0; uniform float uAsp = 0.56; uniform float uT; uniform float uBowl; uniform vec3 uBg; uniform float uCA = 0.003; uniform vec2 uTilt; uniform float uSurf = 2.0; uniform float uGlass = 0.0;
void swell(vec2 p, out vec2 grad, out vec3 hess) {
	grad = vec2(0.0); hess = vec3(0.0);
	for (int i = 0; i < 9; i++) {
		float fi = float(i);
		float ang = fi * 2.399 + 0.3;
		float kl = 18.0 + fi * 9.0;
		vec2 k = vec2(cos(ang), sin(ang)) * kl;
		float w = sqrt(9.8 * kl) * 0.22;
		float a = 0.0011 * pow(0.85, fi) * 18.0 / kl;
		float ph = dot(k, p) - w * uT + fi * 1.7;
		float s = sin(ph); float c = cos(ph);
		grad += a * c * k;
		hess += -a * s * vec3(k.x * k.x, k.y * k.y, k.x * k.y);
	}
}
void fragment(){
	vec2 uv = SCREEN_UV;
	vec2 p = (uv-0.5)*vec2(uAsp,1.);
	vec2 d = 0.0014*vec2(sin(uv.y*24.+uT*1.2+sin(uv.x*9.+uT*0.5)), cos(uv.x*21.+uT*1.0));
	d += 0.0016*vec2(sin(uv.y*7.-uT*0.7), sin(uv.x*6.+uT*0.6))*length(uTilt);
	float rl = 0.0;
	for(int i=0;i<8;i++){
		float amp = uR[i].w;
		if(amp>0.){
			vec2 c = (uR[i].xy-0.5)*vec2(uAsp,1.);
			float age = uR[i].z;
			vec2 dv = p-c; float r = length(dv);
			float front = age*0.55;
			float w = exp(-pow((r-front)*26.,2.));
			float dec = amp*exp(-age*1.8);
			d += normalize(dv+vec2(1e-5))*sin((r-front)*110.)*w*0.002*dec;
			rl += max(cos((r-front)*110.),0.)*w*dec;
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
			// THE UNDERWATER GRADE IS A CHANNEL-ORDER MACHINE (Dec 15 14:5x). At full strength it multiplies by
			// (0.90, 0.94, 1.00) - cutting RED by ten per cent and GREEN by six while leaving BLUE untouched - and
			// then ADDS (0.0, 0.02, 0.05), which is twice as much blue as green. Every one of those three moves
			// pushes B up relative to G, and the body measures R > B > G where the reference measures R > G > B.
			// This is the term that removes green between the albedo and the pixel, and it applies to the whole
			// scene rather than to the fish, so it acts on a warm albedo from outside. uWaterGrade 1.0 = shipped.
			col = mix(col, col*vec3(0.9,0.94,1.0)+vec3(0.0,0.02,0.05), inw*0.75*uWaterGrade);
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
			suv.x += sgn*strip*strip*(0.014+0.008*uGlass);
		}
		col = vec3(texture(scr,suv+dir*ca).r, texture(scr,suv).g, texture(scr,suv-dir*ca).b);
		if(mir){ col = col*0.94 + vec3(0.10,0.14,0.17)*(0.6+0.4*uv.y); col = mix(texture(scr,uv).rgb, col, 0.5); }
		if(uGlass>0.5){
			float ex = min(uv.x,1.-uv.x);
			float ref = 0.40 + 0.60*sin(uv.y*2.3 + 1.2);
			// SOFT GLASS GRADIENT (Dec 13 03:2x). The previous term put a CRISP line at ex 0.075 with a
			// 0.045 glow around it and a second band at ex 0.040. Measured on the 412 px frame that is two
			// bands 14 and 15 px wide at luma 0.858 against a median of 0.714, running the full height - the
			// hardest lines in the frame, and the reference has none: its wall is a soft gradient with a
			// slight refraction offset, brightest AT the wall and falling away inward.
			// PREDICTION, stated before the render: the column-luma profile becomes MONOTONE toward each
			// edge with NO interior local maximum, the excess over the median in columns 22-36 and 376-389
			// falls below 0.02, and the peak moves to the outermost columns. If a mid-water peak survives,
			// another term is drawing it and this is not the whole cause.
			col += smoothstep(0.075, 0.0, ex) * 0.055 * ref * uGlass;
			col += smoothstep(0.016, 0.0, ex) * 0.030 * ref * uGlass;
		}
	}
	{
		vec2 sp = vec2(uv.x, uv.y * 2.1) * 0.5; vec2 wg; vec3 wh; swell(sp, wg, wh);
		float dd = 0.30;
		float area = (1.0 - dd * wh.x) * (1.0 - dd * wh.y) - dd * dd * wh.z * wh.z;
		float cz = max(1.0 / clamp(area, 0.4, 3.0) - 1.0, 0.0); cz = cz / (1.0 + cz * 0.6);
		vec3 n = normalize(vec3(-wg * 3.0, 1.0)); vec3 Hh = normalize(normalize(vec3(-0.35, -0.55, 0.76)) + vec3(0.0, 0.0, 1.0));
		float gl = pow(max(dot(n, Hh), 0.0), 260.0);
		col += vec3(1.0, 0.96, 0.85) * (cz * 0.05 + gl * 0.25) * uNet + vec3(1.0,0.99,0.96) * rl * 0.16;
	}
	COLOR = vec4(col,1.0);
}
