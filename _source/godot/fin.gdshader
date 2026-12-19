// NOT USED. No fish mesh in this build carries this shader. Every fish mesh carries
// res://proc.gdshader (one surface) plus two res://eye.gdshader meshes - verify with FT_DUMP=1,
// which prints each MeshInstance3D and its shader path. Three separate edits to this file and to
// fin.gdshader rendered BIT-IDENTICAL, 0 px changed, on Dec 12 before that was established.
// Editing here changes nothing. The dark moor's colour lives in proc.gdshader.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix;
uniform vec3 uCol; uniform vec3 uEdge; uniform vec3 uVein;
uniform float uAlpha; uniform float uT; uniform float uShim; uniform float uRayN;
uniform float uPhase; uniform float uAmp; uniform float uLimp; uniform float uBend;
uniform float uK; uniform float uFlap; uniform float uFlow;
varying vec2 vF; varying vec3 vW;
void vertex(){
	vec3 p = VERTEX; float u = UV.x, v = UV.y;
	float k = smoothstep(0.85,-1.0,p.x);
	float base = sin(uPhase+p.x*2.4)*uAmp*k*k;
	float flow = sin(uPhase*0.8-u*3.5+v*2.2+p.x*1.4)*uAmp*uFlow*u*u*1.9;
	p.z += (base+flow)*uK + uBend*pow(max(-p.x+0.2,0.),2.)*0.16;
	if(uFlap>0.5){ float s = sign(VERTEX.z); float fl = sin(uT*3.6+uPhase*0.4); p.z += s*fl*u*0.25; p.y += fl*u*0.06; }
	p.y -= uLimp*u*0.35;
	VERTEX = p; vF = UV;
	vW = (MODEL_MATRIX*vec4(p,1.)).xyz;
}
void fragment(){
	float u = vF.x, v = vF.y;
	vec3 N = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	vec3 V = normalize(VIEW);
	if(dot(N,V)<0.) N = -N;
	vec3 L = normalize((VIEW_MATRIX*vec4(-0.3,0.9,0.5,0.)).xyz);
	float dif = 0.3+0.8*max(dot(N,L),0.);
	float fold = 0.5+0.5*sin(v*4.2+u*3.1+sin(u*5.+v*2.)*1.2);
	float fold2 = 0.5+0.5*sin(v*9.-u*2.4);
	float sheen = pow(max(dot(N,-L),0.),2.)*0.25;
	float back = pow(1.-abs(dot(N,V)),2.)*0.3;
	float ray = 0.5+0.5*sin(v*uRayN+sin(u*4.)*0.4);
	float ridge = pow(ray,2.5);
	float a = uAlpha*(0.93+0.07*ridge)*(0.75+0.25*smoothstep(1.,0.,u));
	a *= smoothstep(1.03,0.88,abs(v));
	a *= 0.2+0.8*smoothstep(1.0,0.86,u);
	vec3 col = uCol*(dif+sheen)*(0.62+0.5*fold)*(0.92+0.16*fold2)*(0.9+0.2*ridge)+uEdge*back+uEdge*0.12*smoothstep(0.6,1.,u);
	col = mix(col,uVein,(1.-ridge)*0.04);
	float s = sin(vW.x*9.+vW.y*5.+uT*1.5)*sin(vW.y*7.-uT*1.1+vW.x*3.);
	col += max(s,0.)*uShim*0.12;
	ALBEDO = max(col,vec3(0.));
	ALPHA = clamp(a,0.,1.);
}
