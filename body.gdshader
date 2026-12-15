// NOT USED. No fish mesh in this build carries this shader. Every fish mesh carries
// res://proc.gdshader (one surface) plus two res://eye.gdshader meshes - verify with FT_DUMP=1,
// which prints each MeshInstance3D and its shader path. Three separate edits to this file and to
// fin.gdshader rendered BIT-IDENTICAL, 0 px changed, on Dec 12 before that was established.
// Editing here changes nothing. The dark moor's colour lives in proc.gdshader.
shader_type spatial;
render_mode unshaded, cull_disabled;
uniform vec3 uTop; uniform vec3 uBelly; uniform vec3 uRim;
uniform float uPearl; uniform float uShim; uniform float uT; uniform float uPulse;
uniform float uPhase; uniform float uAmp; uniform float uBend; uniform float uLimp;
varying vec3 vL; varying vec3 vW;
void vertex(){
	vec3 p = VERTEX; vL = VERTEX;
	float k = smoothstep(0.85, -1.0, p.x);
	p.z += sin(uPhase + p.x*2.4)*uAmp*k*k - sin(uPhase+0.9)*uAmp*0.25*(1.-k) + uBend*pow(max(-p.x+0.2,0.),2.)*0.16;
	p.y -= uLimp*k*0.25;
	VERTEX = p;
	vW = (MODEL_MATRIX*vec4(p,1.)).xyz;
}
void fragment(){
	vec3 N = normalize(NORMAL); vec3 V = normalize(VIEW);
	vec3 L = normalize((VIEW_MATRIX*vec4(-0.3,0.9,0.5,0.)).xyz);
	if(!FRONT_FACING) N = -N;
	vec3 Nf = normalize(cross(dFdx(VERTEX), dFdy(VERTEX))); if(dot(Nf,V)<0.) Nf = -Nf;
	N = normalize(mix(N,Nf,0.1));
	float ndl = dot(N,L)*0.5+0.5;
	float belly = smoothstep(0.0,-0.5,vL.y);
	vec3 base = mix(uTop,uBelly,belly);
	float head = smoothstep(0.55,0.95,vL.x);
	float fade = smoothstep(0.66,0.42,vL.x);
	vec2 g = vec2(vL.x*13., vL.y*13.+vL.z*5.+mod(floor(vL.x*13.),2.)*.5);
	g += vec2(sin(vL.y*9.+vL.z*4.),cos(vL.x*11.))*0.18;
	vec2 cid = floor(g); float hh = fract(sin(dot(cid,vec2(12.9898,78.233)))*43758.5453);
	vec2 f = fract(g)-.5;
	float edge = smoothstep(0.34,0.52,length(vec2(f.x*0.85,f.y)));
	float hi = smoothstep(0.15,-0.3,f.y)*smoothstep(0.5,0.1,length(f));
	base *= 1.-edge*0.07*fade; base *= 1.+(hh-0.5)*0.09*fade; base = mix(base,base*vec3(1.03,0.99,0.95),hh*0.5*fade);
	base += hi*0.05*fade*(0.4+uPearl);
	float gill = smoothstep(0.02,0.,abs(vL.x-0.56-0.3*vL.y*vL.y));
	base *= 1.-gill*0.22;
	float op = smoothstep(0.012,0.,abs(vL.x-0.6-0.28*vL.y*vL.y));
	float plate = smoothstep(0.0,0.05,vL.x-0.6-0.28*vL.y*vL.y)*smoothstep(0.25,0.12,vL.x-0.6-0.28*vL.y*vL.y);
	base += plate*0.05; base *= 1.-op*0.14;
	float mouth = smoothstep(0.02,0.,abs(vL.y+0.03-0.3*(vL.x-0.94)))*smoothstep(0.93,0.96,vL.x);
	base = mix(base,vec3(0.45,0.3,0.3),mouth*0.7);
	base *= 0.8+0.2*smoothstep(-0.55,0.1,vL.y);
	base = mix(base,base*vec3(1.0,0.97,0.94),head*0.5);
	float cheek = smoothstep(0.2,0.,length(vec2((vL.x-0.58)*1.3,vL.y+0.02)))*uPearl*smoothstep(0.,0.08,abs(vL.z)+0.05);
	base = mix(base,vec3(0.95,0.78,0.82),cheek*0.35);
	float sock = smoothstep(0.17,0.05,length(vec2(vL.x-0.72,vL.y-0.06)))*step(0.5,uPearl);
	base *= 1.-sock*0.16;
	float lip = smoothstep(0.05,0.,abs(vL.y+0.07-0.25*(vL.x-0.9)))*smoothstep(0.88,0.93,vL.x);
	base *= 1.-lip*0.12;
	float brow = smoothstep(0.05,0.,abs(vL.y-0.2-0.25*(vL.x-0.75)))*smoothstep(0.6,0.75,vL.x)*smoothstep(0.98,0.85,vL.x);
	base *= 1.-brow*0.12;
	vec3 Wn = normalize((INV_VIEW_MATRIX*vec4(N,0.)).xyz);
	vec3 shc = mix(vec3(0.34,0.36,0.5),vec3(0.72,0.58,0.56),uPearl);
	vec3 col = base*mix(shc,vec3(1.0),smoothstep(0.1,0.95,ndl))*(0.78+0.3*smoothstep(-0.5,0.8,Wn.y));
	float fr = pow(1.-max(dot(N,V),0.),2.2);
	col += uRim*fr*mix(0.5,0.32,uPearl);
	col += uPearl*vec3(1.0,0.62,0.45)*pow(1.-max(dot(N,V),0.),1.6)*0.12*smoothstep(-0.2,0.6,-ndl+0.8);
	col += uPearl*(fr*0.03+0.07*smoothstep(0.2,0.,abs(vL.x-0.5-0.2*vL.y)))*(0.5+0.5*sin(vec3(0.,2.1,4.2)+vL.x*4.+vL.y*3.+fr*6.));
	vec3 H = normalize(L+V);
	col += pow(max(dot(N,H),0.),mix(36.,60.,1.-uPearl))*mix(0.5,0.05,uPearl);
	float s = sin(vW.x*9.+vW.y*5.+uT*1.5)*sin(vW.y*7.-uT*1.1+vW.x*3.);
	// THE SKIN'S SPECULAR IS TINTED BLUE, AND THAT IS WHAT MAKES A WARM FISH READ LAVENDER (Dec 15 12:4x). Measured at 1.8-2.2 pupil radii
	// around the eye, the reference's skin is 0.756/0.594/0.539 - R minus B of +0.217, hue 15.4 degrees - and ours was 0.680/0.612/0.605,
	// R minus B of +0.075, hue 5.6 degrees. Our LUMINANCE was already right (0.643 against 0.647), so the whole gap is chromatic. The albedo
	// is warm (pearl top is 0.93/0.84/0.75) but this specular term adds vec3(.8,.9,1.) - BLUE-weighted, the one channel order that can pull a
	// peach toward lavender. It becomes a warm-neutral tint, so the highlight stops pushing blue into the skin.
	// PREDICTION before the render: R minus B +0.075 -> +0.14 to +0.20, hue 5.6 -> 12 to 16 degrees, luminance within 0.02 of 0.643.
	col += max(s,0.)*uShim*vec3(1.0,0.88,0.74)*0.22;
	col += uPulse*0.12;
	ALBEDO = max(col,vec3(0.));
}
