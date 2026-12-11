shader_type spatial;
render_mode cull_disabled, depth_prepass_alpha;
uniform sampler2D tex_a : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D tex_n : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 uTint = vec3(1.0);
uniform float uDark = 0.0;
uniform float uPhase; uniform float uAmp; uniform float uBend; uniform float uLimp; uniform float uPulse; uniform float uT; uniform float uShim;
varying float vFin;
varying float vT;
varying float vBd;
varying vec3 vRaw;
uniform float uChain[14];
float spine(float s, float ph, float amp, float bend){
	float t = clamp((s+0.48)/0.96, 0.0, 1.0);
	float x = t*13.0; int i = min(int(floor(x)), 12); float fr = smoothstep(0.0,1.0,x-float(i));
	return mix(uChain[i], uChain[i+1], fr);
}
void vertex(){
	vRaw = VERTEX;
	{
		vec3 q0 = vec3((VERTEX.x+0.27)/0.30, (VERTEX.y-0.47)/0.26, (VERTEX.z+0.06)/0.15);
		float fin0 = smoothstep(0.95, 1.5, length(q0));
		float m = (1.0 - smoothstep(0.30, 0.40, VERTEX.y)) * smoothstep(-0.24, -0.18, VERTEX.x) * (1.0 - smoothstep(0.06, 0.26, VERTEX.x)) * fin0;
		vec3 tgt = vec3(VERTEX.x, 0.52, -0.06);
		VERTEX = mix(VERTEX, tgt, clamp(m*1.6, 0.0, 1.0));
	}
	float s = VERTEX.x;
	float h = 0.02;
	float f0 = spine(s, uPhase, uAmp, uBend);
	float slope = (spine(s+h, uPhase, uAmp, uBend) - spine(s-h, uPhase, uAmp, uBend)) / (2.0*h) / 0.96 * 0.96;
	float ca = inversesqrt(1.0 + slope*slope);
	float sa = slope*ca;
	float zo = VERTEX.z;
	float t = clamp((s+0.48)/0.96, 0.0, 1.0);
	vec3 q = vec3((VERTEX.x+0.27)/0.30, (VERTEX.y-0.47)/0.26, (VERTEX.z+0.06)/0.15);
	float bd = length(q);
	float fin = smoothstep(0.95, 1.5, bd);
	float dy = VERTEX.y - 0.47;
	float flap = sin(uPhase*1.1 - t*5.5 - 1.2) * (0.05 + 0.25*uAmp) * fin * (0.5 + t);
	flap += sin(uT*4.2 + VERTEX.y*4.0) * 0.02 * uLimp * fin;
	float head = 1.0 - smoothstep(0.05, 0.3, t);
	float br = 0.5 + 0.5*sin(uT*5.0);
	VERTEX.y = 0.47 + dy*(1.0 + head*br*0.035*(1.0+uLimp));
	zo = VERTEX.z*(1.0 + head*br*0.05*(1.0+uLimp));
	float fw = smoothstep(1.2, 2.0, bd);
	zo += flap * (clamp(abs(dy),0.0,0.3)*1.2 + 0.12*t) * fw;
	VERTEX.x = s - zo*sa;
	VERTEX.z = f0 + zo*ca;
	vFin = fin; vT = t; vBd = bd;
}
void fragment(){
	vec3 a = texture(tex_a, UV).rgb;
	float lum = dot(a, vec3(0.3,0.59,0.11));
	float fin = smoothstep(0.95, 1.5, vBd);
	float edge = smoothstep(1.3, 2.4, vBd);
	// body: scaled, opaque, pale
	vec3 body = min(a*uTint*vec3(1.3,1.18,1.06), vec3(1.0));
	float belly = (1.0 - smoothstep(0.32, 0.46, vRaw.y)) * smoothstep(-0.26, -0.16, vRaw.x) * (1.0 - smoothstep(0.14, 0.30, vRaw.x)) * (1.0 - smoothstep(0.95, 1.4, vBd));
	vec3 bodyTone = vec3(0.93,0.76,0.67) * (0.82 + 0.4*lum);
	body = mix(body, min(bodyTone, vec3(1.0)), belly*0.85);
	// fin: thin ray lines kept from the texture, gradient from body colour to a tinted edge, softer
	float rays = mix(0.75, 1.15, clamp((lum-0.55)*2.2, 0.0, 1.0));
	vec3 finbase = vec3(1.0,0.86,0.76)*rays;
	vec3 finedge = vec3(1.0,0.56,0.38)*rays;
	vec3 fincol = mix(finbase, finedge, edge);
	vec3 pearl = mix(body, fincol, fin);
	vec3 mbody = vec3(0.02,0.02,0.035) + pow(lum,1.3)*vec3(0.22,0.2,0.28);
	vec3 mfin = mix(vec3(0.26,0.24,0.44), vec3(0.42,0.32,0.62), edge) * (0.85+0.5*lum);
	vec3 moor = mix(mbody, mfin, fin);
	ALBEDO = mix(pearl, moor, uDark) + vec3(1.0,0.7,0.5)*uPulse*0.05;
	vec3 nm = texture(tex_n, UV).xyz;
	NORMAL_MAP = nm;
	NORMAL_MAP_DEPTH = mix(1.0, 0.35, fin);
	ROUGHNESS = mix(mix(0.5, 0.75, fin), mix(0.22, 0.5, fin), uDark);
	SPECULAR = mix(mix(0.35, 0.15, fin), mix(0.8, 0.3, fin), uDark);
	RIM = mix(0.35, 0.7, uDark);
	RIM_TINT = 0.6;
	BACKLIGHT = mix(vec3(0.3,0.17,0.1), vec3(0.05,0.04,0.08), uDark) + fin*mix(vec3(0.55,0.28,0.18), vec3(0.15,0.12,0.3), uDark);
	EMISSION = fin*mix(vec3(0.16,0.07,0.04), vec3(0.04,0.03,0.09), uDark)*(0.6+edge);
	ALPHA = mix(1.0, mix(0.55, 0.7, uDark), smoothstep(0.1, 0.8, edge));
}
