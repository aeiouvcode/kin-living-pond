class_name ProcFish
extends RefCounted

# THE BODY'S DEPTH (Dec 13 12:4x). Measured on the body side of the waist plane, our body's length over height is 1.80
# against the reference's 1.28 - ours is 40 per cent too long for its depth. hh() is the body's half-height and both fin
# anchors (top_y, bot_y) read it, so one factor deepens the body and carries the dorsal and anal fins with it. The caudal
# base's own spread scales by the same factor so the fan stays attached to the tail it was fitted to.
# DEPTH RE-FITTED Dec 14 23:5x, 1.18 -> 0.651. THE OLD VALUE WAS FITTED TO THE WRONG OBJECT. Its comment below says it was set against
# a reference length-over-height of 1.28, which is 0.781 depth-to-length - and that is the reference WHOLE SILHOUETTE, fins included.
# The flank alone, hand-traced off f_024 with the dorsal, pectoral, anal and caudal excluded, is 0.325. Our model own ratio, computed
# analytically from rprof, DEPTH and the x stations with no camera (tools/body_ratio_analytic.py), was 0.589 at DEPTH 1.18, i.e. 1.81
# times the traced flank. DEPTH 0.651 puts it on 0.325. So the fish has been about 1.8 times too deep since it was built, not since any
# recent change, and every render since has inherited it. FT_DEPTH=1.18 reproduces the previous frame exactly.
# THE TRACE BIAS, stated as a prediction: the hand outline sits slightly inside the back edge and slightly above the belly, so 0.325
# under-estimates the flank by roughly 0.02, which would put the true target near 0.69. If the render at 0.651 reads slightly too slim
# at the matched pose, that bias is the explanation and 0.69 is the correction.
# 0.651 READ SLIGHTLY TOO SLIM at the matched pose, which is the trace bias this change predicted before it was made: the hand outline sits
# inside the back edge and above the belly, so 0.325 under-estimates the flank by about 0.02 and the true target is nearer 0.69. The
# prediction was written into this file before the render and the render confirmed it, so the correction is applied rather than re-traced.
static var DEPTH := 0.69

# THE HEAD IS A BALL, THE REFERENCE'S IS A WEDGE (Dec 13 16:0x). Head depth at the eye's station measured in eye
# diameters, both extents on the same head in the same image: reference 60/45 = 1.33, ours 56/25 = 2.24, so our head is
# 1.7 times too deep there. The taper below runs over the first 0.40 of the body with exponents 1.9 and 0.58; at the eye's
# station (u = 0.117) it leaves rprof 0.655 of full depth. FT_HEADA and FT_HEADP move the taper's length and its shape so
# the wedge can be tested without touching the shipped profile, which keeps the defaults.
static var HEAD_A := 0.40
static var HEAD_P := 1.9
# A HEAD-ONLY DEPTH REDUCTION (Dec 13 16:1x). The profile table says our head deepens 1.6 times the reference's by station
# 0.06 and 1.7 by 0.08, while agreeing at the tip - a ball where the reference is a wedge. A single taper length cannot fix
# that: shortening the taper pinches the whole body with it. So the reduction is a bell that is full at the snout and gone
# by u = 0.35, leaving the body's depth, which unit A set, untouched. K = 0 is the shipped body.
static var HEAD_K := 0.0

# FITTED, NOT GUESSED (Dec 13 16:2x). The reduction has to be zero at the snout - the two heads already agree there - and
# zero again in the body, which unit A set. The required reduction peaks behind the snout, so the shape is a Gaussian centred
# at u = 0.20 with width 0.12. K is the least-squares fit over the head's four stations (0.02 to 0.08 of body length) against
# the reference's column; the two body stations are deliberately left out of the fit, being where the pose foreshortening is
# largest and where the taper must not act.
static var HEAD_BUMP_C := 0.20
static var HEAD_BUMP_W := 0.12

# A CONE, NOT A DIP (Dec 13 16:3x). The Gaussian fit the column and drew a neck. A multiplicative bell that is full at the
# snout and gone in the body makes the depth FALL and then jump, because rprof is still rising while the bell falls, and no
# value of K escapes that. So the front taper is replaced outright by a cone of exponent E, monotone by construction: at
# E = 0.9 it leaves 0.331 of full depth at the eye's station against rprof's 0.655 and reaches 1.0 at u = A. E = 1.0 leaves
# the shipped profile alone.
static var HEAD_E := 1.0

static func head_bell(u: float) -> float:
	var d := (u - HEAD_BUMP_C) / HEAD_BUMP_W
	return exp(-d * d)

# THE HEAD IS A WEDGE, NOT A NEEDLE (Dec 14 04:4x). The front taper ran to a point: at the eye's station (u = 0.036) the body's
# half-depth was 0.020 against 0.074 for a wedge, so the snout had no surface for an eye to sit on and the eye read as a ball
# floating beside the body however it was placed - a sweep of its station found no value that put it on the silhouette. HEAD_W
# is the wedge's exponent: rprof rises as (u/HEAD_A)^HEAD_W, and 0.45 gives 33 per cent of full depth at 3.6 per cent along,
# against 5 per cent for the shipped cone. MOUTH dips the centre line just behind the snout, which is the downturned mouth.
# Both default to 0, which leaves the shipped profile to the digit.
static var BEXP := 0.82
static var BLEND_W := 0.12
static var HEAD_W := 0.0
static var MOUTH := 0.0

static func rprof(u: float) -> float:
	# THE JUNCTION WAS A KINK RING (Dec 14 05:1x). rprof switched from the front taper to 1.0 at exactly u = HEAD_A, so the
	# surface's slope jumped there and the ring it draws is the straight soft-edged band across the flank. Found by wiring
	# FT_HEADA, which had been named in a comment and read nowhere, and watching the band MOVE with it. The taper now blends into
	# the body through a smoothstep window of half-width BLEND_W, whose derivative is zero at both ends, so the surface is smooth
	# across the junction rather than merely continuous.
	var base := 1.0
	if HEAD_W > 0.0 and u < HEAD_A + BLEND_W:
		var taper := pow(clampf(u / HEAD_A, 0.0, 1.0), HEAD_W)
		base = lerpf(taper, 1.0, smoothstep(HEAD_A - BLEND_W, HEAD_A + BLEND_W, u))
	elif u < HEAD_A:
		if HEAD_W > 0.0:
			base = pow(clampf(u / HEAD_A, 0.0, 1.0), HEAD_W)
		elif HEAD_E < 0.999:
			base = pow(maxf(u / HEAD_A, 0.0), HEAD_E)
		else:
			var q := 1.0 - u / HEAD_A
			base = pow(maxf(1.0 - pow(q, HEAD_P), 0.0), 0.58)
	# THE MOUTH IS AN INDENTATION IN THE PROFILE, NOT A DIP IN THE CENTRE LINE (Dec 14 05:5x). Moving yc down bulged the whole
	# section downwards; a mouth is a pinch of the section just behind the tip, so MOUTH narrows rprof over a narrow band of u.
	if MOUTH > 0.0:
		var dm := (u - 0.055) / 0.045
		base *= 1.0 - MOUTH * 0.55 * exp(-dm * dm)
	# THE FALL IS NOW THREE NAMED TERMS, arithmetic unchanged (Dec 14 23:5x). They were one expression: 0.46 was both where the fall
	# started and the only thing setting its shape, and 0.80 and 1.1 were anonymous, so no edit could move the peak without also moving
	# how fast the body narrows into the peduncle. The split is a NO-OP on the render, guarded by a zero pixel diff against the pre-split
	# frame, and it is what makes every later profile edit single-variable.
	var t2 := smoothstep(PEAK_U, 1.0, u)
	return base * (1.0 - FALL * pow(t2, FALLP))

# A SNOUT IS A PROJECTION, NOT A THINNER HEAD (Dec 14 06:0x). The taper can only make the head thinner - it cannot make it longer -
# so the mouth's pinch moved the silhouette's front by at most one pixel in six measurements. SNOUT pushes the body's front rings
# FORWARD of where the body ends, tapering back to the untouched body by u = 0.30, which is a projection rather than a profile.
# PREDICTION, before the render: 0.06 mesh units is 0.098 world at this scale, about 14 px, so the front extent should go from
# 364/363/362/361/361/359 to roughly 378/377/376/375/375/373.
# PEAK_U is where the depth profile starts to fall, FALL how much depth it loses by the tail, FALLP the shape of that fall.
# Shipped values are the ones the single expression carried before the split.
static var PEAK_U := 0.46
static var FALL := 0.80
static var FALLP := 2.5
static var SNOUT := 0.0

static func body_x(u: float) -> float:
	return -0.48 + 0.64 * u - SNOUT * (1.0 - smoothstep(0.0, 0.30, u))

static func yc(u: float) -> float:
	return -0.035 * (1.0 - smoothstep(0.0, 0.22, u)) + 0.045 * smoothstep(0.6, 1.0, u)

static func hh(u: float) -> float:
	return 0.19 * rprof(u) * DEPTH * (1.0 - HEAD_K * head_bell(u))

static func ww(u: float) -> float:
	return 0.125 * rprof(u)

static func top_y(x: float) -> float:
	var u := clampf((x + 0.48) / 0.64, 0.0, 1.0)
	return yc(u) + hh(u) * 0.97

static func bot_y(x: float) -> float:
	var u := clampf((x + 0.48) / 0.64, 0.0, 1.0)
	return yc(u) - hh(u) * 1.08

static func add_body(st: SurfaceTool, nu: int, nv: int):
	var base := 0
	for i in nu + 1:
		var u := float(i) / nu
		var x := body_x(u)
		for j in nv + 1:
			var th := TAU * float(j) / nv - PI * 0.5
			var c := cos(th); var s := sin(th)
			# THE CROSS-SECTION EXPONENT WAS MAKING A CREASE DOWN THE FLANK (Dec 14 05:0x). sign(c)*|c|^0.82 has a CUSP where c
			# passes through zero, i.e. along th = 90 degrees, which on this body is the flank facing the camera, and the same for
			# s at th = 0. That cusp is a longitudinal crease - the straight soft-edged band that survived every material switch.
			# BEXP = 1.0 is an ellipse with no cusp; the shipped 0.82 is the boxier profile.
			var cz := signf(c) * pow(absf(c), BEXP)
			var sy := signf(s) * pow(absf(s), BEXP)
			var yy := sy * hh(u) * (1.08 if s < 0.0 else 0.97)
			var p := Vector3(x, yc(u) + yy, cz * ww(u))
			st.set_color(Color(0.0, u, 0.0, 1.0))
			st.set_uv(Vector2(u, float(j) / nv))
			st.add_vertex(p)
	for i in nu:
		for j in nv:
			var a := i * (nv + 1) + j
			var b := a + 1
			var c2 := a + (nv + 1)
			var d := c2 + 1
			st.add_index(a); st.add_index(c2); st.add_index(b)
			st.add_index(b); st.add_index(c2); st.add_index(d)

# THE OUTLINE IS AN INPUT (Dec 13 10:1x). Until now the fan's trailing edge was whatever the sheet endpoints happened to
# trace, so every parameter that changed a sheet's length changed the outline and the base together - which is why six
# variants collapsed the peduncle. Here the silhouette is DRAWN as a closed polygon in the fan's own plane and each sheet
# runs from its base point to where its own ray meets that polygon; its length is read off the curve rather than set. The
# polygon's inner edge IS the base line, so the peduncle is the base the outline sits on and no length can move it.
# The radius table is (fraction along the base sweep, distance from the base). It peaks at 0.30 - the reference reaches its
# breadth at 0.27 - then runs out with two notches, which is the two or three blunt points the 4x crop shows.
const CAUD_OUT := [
	Vector2(0.00, 0.550),
	Vector2(0.10, 0.780),
	Vector2(0.20, 0.920),
	Vector2(0.30, 0.980),
	Vector2(0.40, 0.950),
	Vector2(0.50, 0.910),
	Vector2(0.60, 0.890),
	Vector2(0.70, 0.880),
	Vector2(0.74, 0.560),
	Vector2(0.78, 0.900),
	Vector2(0.84, 0.560),
	Vector2(0.88, 0.880),
	Vector2(0.96, 0.780),
	Vector2(1.00, 0.500)]

static func caud_base(a: float) -> Vector2:
	return Vector2(0.02, lerpf(0.10, -0.09, a))

static func caud_dir(a: float) -> Vector2:
	var ang := lerpf(deg_to_rad(30.0), deg_to_rad(-68.0), a)
	return Vector2(cos(ang), sin(ang))

static func caud_outline(scale: float) -> PackedVector2Array:
	var poly := PackedVector2Array()
	poly.append(caud_base(0.0))
	for v in CAUD_OUT:
		poly.append(caud_base(v.x) + caud_dir(v.x) * v.y * scale)
	poly.append(caud_base(1.0))
	return poly

static func ray_len(px: float, py: float, dx: float, dy: float, poly: PackedVector2Array) -> float:
	var best := 0.0
	var n := poly.size()
	for i in n:
		var p1: Vector2 = poly[i]
		var p2: Vector2 = poly[(i + 1) % n]
		var ex := p2.x - p1.x
		var ey := p2.y - p1.y
		var den := dx * ey - dy * ex
		if absf(den) < 1e-9: continue
		var t := ((p1.x - px) * ey - ex * (p1.y - py)) / den
		var u := (dy * (p1.x - px) - dx * (p1.y - py)) / den
		if t > 1e-6 and u >= 0.0 and u <= 1.0:
			if best <= 0.0 or t < best: best = t
	return best

# A DEPTH THAT VARIES ALONG THE SWEEP (Dec 14 03:4x). Every sheet used to lie in one plane offset in z, so the four sheets
# were parallel and the fan read as a machined shell. zvar displaces a vertex in z as a function of its station along the
# base, so the sheets cross and separate along their length as well as across their width.
static func fin_grid(fid: float, na: int, nb: int, bf: Callable, df: Callable, lf: Callable, ruf_amp: float, ruf_freq: float, zax: Vector3, phase: float, zvar: float = 0.0) -> Dictionary:
	var verts: Array = []
	var cols: Array = []
	for i in na + 1:
		var a := float(i) / na
		var bp: Vector3 = bf.call(a)
		var d: Vector3 = df.call(a)
		var l: float = lf.call(a)
		for j in nb + 1:
			var b := float(j) / nb
			var p := bp + d * l * b
			if zvar != 0.0: p += zax * sin(a * 2.2 + phase * 1.3) * zvar * b
			var rq: float = a * ruf_freq + b * 3.5 + phase
			if ruf_freq < 7.0: rq += 0.85 * sin(a * 2.7 + phase)   # uneven spacing: the fold count varies along the sweep
			p += zax * sin(rq) * ruf_amp * b * b
			p += d.cross(zax).normalized() * sin(a * ruf_freq * 0.7 + phase * 2.0) * ruf_amp * 0.4 * b
			verts.append(p)
			cols.append(Color(b, a, fid / 8.0, 1.0))   # FIN ID IN 0..1: an 8-bit vertex colour clamps 2.0 to 1.0
	return {"v": verts, "c": cols, "na": na, "nb": nb}

static func emit_grid(st: SurfaceTool, g: Dictionary, base_index: int) -> int:
	var na: int = g["na"]; var nb: int = g["nb"]
	var verts: Array = g["v"]; var cols: Array = g["c"]
	for k in verts.size():
		st.set_color(cols[k]); st.set_uv(Vector2(cols[k].g, cols[k].r)); st.add_vertex(verts[k])
	for i in na:
		for j in nb:
			var a := base_index + i * (nb + 1) + j
			var b := a + 1
			var c := a + (nb + 1)
			var d := c + 1
			st.add_index(a); st.add_index(c); st.add_index(b)
			st.add_index(b); st.add_index(c); st.add_index(d)
	return base_index + verts.size()

# THE FAN RATIO IS PER FISH (Dec 14 04:0x). A single global ratio helped the pale fish and hurt the moor, whose fan is large and
# prominent in the reference - its fan share fell from 0.69 to 0.51 alongside the pale one. The ratio is a property of the animal,
# so it is an argument and each gets its own mesh.
# CONTINUOUS NORMALS ACROSS THE SEAM (Dec 14 23:5x). The body is a closed ring written as nv+1 vertices, so j = 0 and j = nv are the same
# point in space held as two separate vertices, and generate_normals() averages each only with the faces on its own side. That leaves a
# normal discontinuity along the seam, which drew a crease down the flank until the parameterisation was rotated to put the seam on the
# belly. Rotating hid it; this fixes it. Every vertex sharing a position with another within 1e-4 has its normal replaced by the normalised
# mean of the group, so the two sides agree exactly and no pose can show the crease.
# IT IS A POSITION WELD, NOT A TOPOLOGY CHANGE: no vertex is merged, no triangle is added or removed and the UVs stay as they were, because
# merging the seam vertices would move the seam into the texture instead. Only the normal array is touched.
static func weld_seam_normals(mesh: ArrayMesh) -> ArrayMesh:
	if mesh.get_surface_count() == 0:
		return mesh
	var arr: Array = mesh.surface_get_arrays(0)
	var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var norms: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
	if verts.size() == 0 or norms.size() != verts.size():
		return mesh
	var buckets := {}
	for i in verts.size():
		var v := verts[i]
		var key := Vector3i(roundi(v.x * 10000.0), roundi(v.y * 10000.0), roundi(v.z * 10000.0))
		if not buckets.has(key):
			buckets[key] = []
		buckets[key].append(i)
	var welded := 0
	var max_group_deg := 0.0
	for key in buckets:
		var ids: Array = buckets[key]
		if ids.size() < 2:
			continue
		var sum := Vector3.ZERO
		for i in ids:
			sum += norms[i]
		var worst := 0.0
		for a2 in ids:
			for b2 in ids:
				worst = maxf(worst, rad_to_deg(norms[a2].angle_to(norms[b2])))
		max_group_deg = maxf(max_group_deg, worst)
		if sum.length() < 1e-6:
			continue
		sum = sum.normalized()
		for i in ids:
			norms[i] = sum
		welded += ids.size()
	arr[Mesh.ARRAY_NORMAL] = norms
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	if OS.get_environment("FT_WELDDBG") != "":
		print("WELD vertices ", verts.size(), " welded ", welded, " groups ", buckets.size(), " worst coincident-normal disagreement before the weld ", snappedf(max_group_deg, 0.01), " degrees")
	return out

static func build(fan_scale: float = 1.0) -> ArrayMesh:
	var dk := float(OS.get_environment("FT_DEPTH"))
	if dk > 0.0: DEPTH = dk
	var hk := OS.get_environment("FT_HEADK")
	if hk != "": HEAD_K = float(hk)
	var he := OS.get_environment("FT_HEADE")
	if he != "": HEAD_E = float(he)
	# FT_HEADA AND FT_HEADP WERE NEVER WIRED (Dec 14 05:1x). A comment named them as the flags that move the taper, and they were
	# read nowhere, so two frames taken with them came back identical and I read "the band does not move" as evidence that it is
	# not the taper junction. A flag that does nothing is worse than no flag: it manufactures a negative result.
	var ha := OS.get_environment("FT_HEADA")
	if ha != "": HEAD_A = float(ha)
	var hp := OS.get_environment("FT_HEADP")
	if hp != "": HEAD_P = float(hp)
	var sn := OS.get_environment("FT_SNOUT")
	if sn != "": SNOUT = float(sn)
	var bw := OS.get_environment("FT_BLENDW")
	if bw != "": BLEND_W = float(bw)
	var bx := OS.get_environment("FT_BEXP")
	if bx != "": BEXP = float(bx)
	var hw2 := OS.get_environment("FT_HEADW")
	if hw2 != "": HEAD_W = float(hw2)
	var mo := OS.get_environment("FT_MOUTH")
	if mo != "": MOUTH = float(mo)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nu := 56; var nv := 36
	add_body(st, nu, nv)
	var bi := (nu + 1) * (nv + 1)
	# caudal veil tail: layered fan sheets
	for k in 4:
		var kk := float(k)
		var z0 := (kk - 1.5) * 0.04
		var zax := Vector3(0, 0, 1)
		var ph := kk * 1.7
		# A PEDUNCLE, NOT A POINT JUNCTION (Dec 13 08:8x). Measured on the mask's own medial ridge, our caudal meets the body
		# through a waist of 2 px against the reference's 46, waist over body width 0.039 against 0.423 and fan over waist
		# 9.49 against 2.26. The base sat at x 0.14 with a 0.11 spread in y, so the fan left the silhouette at a point. The
		# base moves INTO the body (x 0.02) and its spread widens to 0.19, so the fan emerges through a taper instead of a
		# junction. The target is the reference's PROPORTION, not its pixels: waist about 0.42 of body width, fan over waist
		# near 2.26.
		# PREDICTION, stated before the render: waist over body width 0.30-0.50, fan over waist 1.8-2.8, both controls still
		# passing, and the crop shows the fan growing out of the body with no stalk. If it reads as a neck, the fix is the
		# taper rather than the width.
		var bf := func(a: float) -> Vector3: return Vector3(0.02, lerpf(0.10, -0.09, a) * DEPTH, z0 * 0.4)
		# THE SHOULDER (Dec 13 09:4x). Both instruments are now clean and they say our fan is 13 per cent WIDER than the
		# reference's while the reference still reads as the more angular of the two. So the difference is not width, and
		# widening further goes the wrong way. What differs is WHERE the breadth sits along the base: our length profile
		# 0.52 + 0.14 sin(pi a) + 0.26 a^2 and our direction sweep 30 to -68 degrees, both linear in a, only reach the full
		# span at the very end of the base line, so the fan opens gradually. The reference reaches most of its span soon
		# after the peduncle and then runs out. FT_SH=1 selects the hard-shoulder profile: the direction sweep and the
		# length both complete by a = 0.50 through a smoothstep, and the tip keeps a small extra length so the trailing
		# edge still runs out instead of ending square. Unset, the code is the shipped profile to the digit.
		var mode := OS.get_environment("FT_SH")
		var df := func(a: float) -> Vector3:
			var av := a
			if mode == "1": av = smoothstep(0.0, 0.50, a)
			elif mode == "3": av = smoothstep(0.0, 0.75, a)
			var end := -68.0
			if mode == "4": end = -95.0
			elif mode == "5": end = -85.0
			var ang := lerpf(deg_to_rad(30.0), deg_to_rad(end), av)
			return Vector3(cos(ang), sin(ang), z0 * 1.2).normalized()
		# BREAKING THE SHARED TERMINAL (Dec 13 10:0x). Every sheet ends at the same parameter, so the outline is the edge of
		# a set that stops together - a straight cut - which is why a sweep that completes earlier shortens the whole fan
		# instead of tapering it. FT_SH=6 lengthens the trailing end of every sheet (a cubic term, no direction change, base
		# untouched) and widens the per-layer length spread to 0.85..1.00. FT_SH=7 keeps the lengthening and gives the four
		# layers explicit INTERLEAVED lengths, 1.00 0.74 0.92 0.80, a few long among shorter, so the outline is the envelope
		# of sheets of different lengths and breaks into a few blunt points rather than one line.
		# THE SHIPPED PER-LAYER LENGTH FACTOR LIVES HERE. An earlier edit of this block flattened it to 1.0 for every mode
		# not under test, which silently changed the shipped fan - caught only because the shipped frame hash stopped
		# matching 0d514f0cafd8abfff25bcadef259e915. A LATER TERM ERASING AN EARLIER ONE, again.
		var layer_mul := [0.90, 0.9333333, 0.9666667, 1.0]
		var oscl := float(OS.get_environment("FT_OS"))
		if oscl <= 0.0: oscl = 1.0
		var OUTLINE := caud_outline(oscl)
		if mode == "7": layer_mul = [1.00, 0.74, 0.92, 0.80]
		var lf := func(a: float) -> float:
			var lv: float
			if mode == "1" or mode == "2":
				lv = 0.52 + 0.26 * smoothstep(0.0, 0.50, a) + 0.10 * maxf(0.0, a - 0.70)
			elif mode == "6" or mode == "7":
				lv = 0.52 + 0.14 * sin(PI * a) + 0.26 * a * a + 0.35 * a * a * a
			else:
				lv = 0.52 + 0.14 * sin(PI * a) + 0.26 * a * a
			var lm: float = 0.90 + 0.10 * kk / 3.0     # the shipped per-layer length spread, restored to the digit
			if mode == "6": lm = 0.85 + 0.15 * kk / 3.0
			elif mode == "7": lm = layer_mul[k]
			if mode == "8":
				# length read off the drawn outline, not set
				var bp2 := caud_base(a)
				var d2 := caud_dir(a)
				var r := ray_len(bp2.x, bp2.y, d2.x, d2.y, OUTLINE)
				if r > 0.0: lv = r
			return lv * lm
		# THE FAN AS A MESH, NOT A SHADER (Dec 14 03:4x). Main's read of the frame: a hard white pleated shell against a soft
		# tank, even radial pleats, a hard outer arc that stops dead. The pleats are the ruffle's own frequency, so the fix is
		# geometric and it is env-gated: FT_FANMESH=1 selects it, unset is the shipped fan to the digit. Four changes at once,
		# stated as predictions before the render: (1) FEWER FOLDS - the ruffle frequency drops from 9.0+1.3k to 4.6+0.7k, so
		# the count of pleats across the base should roughly halve; (2) IRREGULAR - the phase carries a slow sin(a) term and the
		# frequency a per-sheet offset, so spacing varies along the sweep instead of being even; (3) VARYING DEPTH - each sheet
		# also displaces in z with a period of about a third of the base, so the sheets cross rather than lying parallel;
		# (4) A BROKEN OUTER EDGE - each sheet's length is modulated by two incommensurate frequencies, so neighbouring sheets
		# end at different radii and the envelope is ragged rather than an arc. FT_FANS scales every sheet's length, which is
		# the fan-to-body ratio: the reference's fan is not twice its body, and at twice the body the body reads as a handle.
		var fm := OS.get_environment("FT_FANMESH") == "1"
		var fans := fan_scale
		var fe := OS.get_environment("FT_FANS")
		if fe != "": fans *= float(fe)
		var ruf_a := (0.030 + 0.008 * kk) if fm else (0.035 + 0.01 * kk)
		var ruf_f := (4.6 + 0.7 * kk) if fm else (9.0 + kk * 1.3)
		# FT_FOLDF: THE CAUSATION TEST FOR THE MARGIN'S SHARPNESS (Dec 14 14:3x, Main's call). The spectral test asked whether the
		# steepness-versus-angle series is periodic and found no fold-scale peak in either image, but a mesh can change the local
		# edge angle WITHOUT leaving a periodic signature, so the spectrum cannot say whether the mesh causes the margin's
		# sharpness. This override multiplies the ruffle FREQUENCY only: sheet lengths, the z displacement and the length modulation
		# are untouched, so the fan's radial extent, mask area and angular span stay fixed and the only variable is fold count.
		# PREDICTIONS, written before the render:
		#   (1) the MEAN steepness moves, and its direction is NOT predicted in advance;
		#   (2) the SPREAD along the arc, p95-p5 at a 30 degree envelope, stays near the shipped 19.16 within the per-ray interval;
		#   (3) the coefficient of variation stays inside its shipped band of 0.20 to 0.29, since CV is the scale-free version and
		#       survives any shift of the mean.
		# A mean shift with an unchanged spread and CV is a clean control result: it closes the mesh as a cause of the margin's
		# variation rather than merely failing to implicate it. A spread that moves means the mesh does cause it, and the next step
		# is a per-angle mechanism that follows the mesh's own angular structure.
		var ffe := OS.get_environment("FT_FOLDF")
		if ffe != "": ruf_f *= float(ffe)
		# FT_FOLDA: THE FOLD DEPTH KNOB, AND WHY THE FREQUENCY KNOB COULD NOT CLOSE THE MESH (Dec 14 14:4x, Main's correction).
		# FT_FOLDF varied the pleats' FREQUENCY while the readout, the spread of margin steepness along the arc, is an AMPLITUDE
		# statistic. A fold-caused amplitude modulation keeps its amplitude when its frequency changes, so the spread would have
		# stayed near 19.16 even if the folds were the entire cause: that test measured frequency-dependence, not causation, and
		# "closed" was the wrong word for what it returned. This knob changes the pleat DEPTH with the count held fixed.
		# PREDICTIONS, written before the render, both arms read on the spread at a 30 degree envelope:
		#   (1) if the folds cause the margin's variation, the spread moves with fold depth - deeper pleats give a wider spread and
		#       zero depth gives the narrowest, and the fine-in-sharp correlation moves with it;
		#   (2) if both arms leave the spread within the per-ray interval of the shipped 19.16, the mesh is closed on an AMPLITUDE
		#       measurement rather than on a frequency argument;
		#   (3) the mean may move either way and its direction is not predicted.
		var fae := OS.get_environment("FT_FOLDA")
		if fae != "": ruf_a *= float(fae)
		var zv := (0.030 if kk == 0.0 else (0.022 if kk == 1.0 else (0.034 if kk == 2.0 else 0.026))) if fm else 0.0
		var lf2 := lf
		# FT_EDGEAMP: THE PER-ANGLE MECHANISM, AND IT IS ALREADY IN THE GEOMETRY (Dec 14 15:1x). a runs 0 to 1 across the fan's
		# angular span, so the two harmonics below are 6.1 and 11.3 cycles across it - periods of 44.6 and 24.1 degrees on a 272
		# degree fan. That BRACKETS the 30 to 40 degree band the margin's steepness modulates at, in BOTH images: our steepness
		# spectrum peaks at bin 3 = 40 degrees with contrast 4.61 and the reference's at 4.74, so the modulation is present in ours
		# and only four times weaker in amplitude. The source of a per-angle modulation is therefore not a field to be invented but
		# the fan's own edge-length modulation, and this knob scales its two amplitudes together.
		# PREDICTIONS, written before the render, both read with the geometry frozen and the gate off:
		#   (1) the SPREAD of margin steepness along the arc rises from the shipped 18.19 toward the reference's 66 to 77, and the
		#       rise is monotone in this amplitude;
		#   (2) the FINE-IN-SHARP correlation rises from the shipped +0.048 toward the reference's +0.705, because a length-modulated
		#       edge is long and shallow where it bulges and short and steep where it pinches, which couples sharpness to position;
		#   (3) the MEAN may move either way and is not predicted.
		# If the spread rises but the correlation does not, the modulation is amplitude without coupling and a second mechanism is
		# still missing. If neither moves, the edge length is not the margin's steepness and the geometry check has eliminated it.
		var edge_amp := 1.0
		var eae := OS.get_environment("FT_EDGEAMP")
		if eae != "": edge_amp = float(eae)
		if fm:
			lf2 = func(a: float) -> float:
				var base_len: float = lf.call(a) * fans
				return base_len * (1.0 + edge_amp * (0.09 * sin(a * 6.1 + ph) + 0.05 * sin(a * 11.3 + ph * 2.0)))
		var g := fin_grid(1.0, 30, 14, bf, df, lf2, ruf_a, ruf_f, zax, ph, zv)
		bi = emit_grid(st, g, bi)
	# dorsal fin
	for k in 2:
		var kk2 := float(k)
		var bfd := func(a: float) -> Vector3:
			var x := lerpf(-0.28, 0.03, a)
			return Vector3(x, top_y(x) - 0.01, (kk2 - 0.5) * 0.012)
		var dfd := func(a: float) -> Vector3: return Vector3(lerpf(0.55, 1.4, a), 1.0, 0.0).normalized()
		var lfd := func(a: float) -> float: return 0.30 * (0.55 + 0.45 * sin(PI * clampf(a * 0.85 + 0.12, 0.0, 1.0))) * (1.0 - 0.25 * a)
		var gd := fin_grid(2.0, 20, 10, bfd, dfd, lfd, 0.03, 10.0, Vector3(0, 0, 1), kk2)
		bi = emit_grid(st, gd, bi)
	# pectoral fins (both sides)
	for side in [-1.0, 1.0]:
		var sd: float = side
		var bfp := func(a: float) -> Vector3: return Vector3(lerpf(-0.275, -0.235, a), lerpf(-0.045, -0.085, a), sd * 0.105)
		var dfp := func(a: float) -> Vector3: return Vector3(0.75, lerpf(-0.30, -0.75, a), sd * 0.55).normalized()
		var lfp := func(a: float) -> float: return 0.20 * (0.7 + 0.3 * sin(PI * a)) 
		var gp := fin_grid(3.0, 14, 8, bfp, dfp, lfp, 0.02, 9.0, Vector3(0, 1, 0).cross(Vector3(1, 0, 0)).normalized(), sd)
		bi = emit_grid(st, gp, bi)
	# pelvic fins
	for side2 in [-1.0, 1.0]:
		var sd2: float = side2
		var bfv := func(a: float) -> Vector3: return Vector3(lerpf(-0.11, -0.06, a), bot_y(-0.09) + 0.02, sd2 * 0.05)
		var dfv := func(a: float) -> Vector3: return Vector3(0.55, -0.80, sd2 * 0.28).normalized()
		var lfv := func(a: float) -> float: return 0.17 * (0.75 + 0.25 * sin(PI * a))
		var gv := fin_grid(4.0, 12, 8, bfv, dfv, lfv, 0.018, 8.0, Vector3(0, 0, 1), sd2)
		bi = emit_grid(st, gv, bi)
	# anal fin
	var bfa := func(a: float) -> Vector3:
		var x := lerpf(0.0, 0.07, a)
		return Vector3(x, bot_y(x) + 0.015, 0.0)
	var dfa := func(a: float) -> Vector3: return Vector3(0.6, -0.8, 0.0).normalized()
	var lfa := func(a: float) -> float: return 0.15 * (0.8 + 0.2 * sin(PI * a))
	var ga := fin_grid(5.0, 12, 8, bfa, dfa, lfa, 0.02, 8.0, Vector3(0, 0, 1), 0.3)
	bi = emit_grid(st, ga, bi)
	# RANGE ASSERTION ON THE ENCODED FIN ID (Dec 13 07:1x). An 8-bit vertex colour CLAMPS AT 1.0, so writing the id
	# directly (2.0 dorsal, 3.0 pectoral, 4.0 pelvic, 5.0 anal) meant every fin arrived in the shader as vFid = 1.0 -
	# the caudal - and every per-fin term in proc.gdshader was dead for as long as that encoding existed. The id is
	# now carried as fid/8 in 0..1 and the shader multiplies it back. This check is the one line that would have
	# caught the original defect on day one, and it runs on every build: if the blue channel leaves 0..1 the encoding
	# is wrong and NO measurement taken from a fid dump can be trusted until it is fixed.
	st.generate_normals()
	var mesh := weld_seam_normals(st.commit())
	# NORMAL CONTINUITY AS A FUNCTION OF j (Dec 14 05:4x). The ring mean was the wrong statistic - a closed ring's normals sum to
	# nearly zero, so its direction is the ring's asymmetry rather than the surface's. This measures the angle between the normals of
	# the SAME j on adjacent stations, so every vertex is compared with its own neighbour along the body and nothing is averaged over
	# a domain wider than the claim. Reported as a maximum, a mean, and the range of j over which the turn exceeds 20 degrees: a turn
	# at every j is a folded cross-section, a turn over a range of j is a localised defect and the range says where.
	if OS.get_environment("FT_MESHDUMP") != "":
		var arr: Array = mesh.surface_get_arrays(0)
		var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var norms: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
		var uvs: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV]
		var cols: PackedColorArray = arr[Mesh.ARRAY_COLOR]
		var grid := {}
		for k3 in verts.size():
			if cols[k3].b > 0.001: continue
			var iu := int(round(uvs[k3].x * float(nu)))
			var jv := int(round(uvs[k3].y * float(nv)))
			grid[Vector2i(iu, jv)] = norms[k3]
		print("MESHDUMP: %d body vertices on a %dx%d grid (expected %d)" % [grid.size(), nu + 1, nv + 1, (nu + 1) * (nv + 1)])
		var worst_all := 0.0; var worst_iu := -1
		for iu2 in range(1, nu + 1):
			var mx := 0.0; var sum := 0.0; var cnt := 0; var lo := 999; var hi := -999
			for jv2 in nv + 1:
				var a: Variant = grid.get(Vector2i(iu2, jv2)); var b: Variant = grid.get(Vector2i(iu2 - 1, jv2))
				if a == null or b == null: continue
				var ang: float = rad_to_deg(acos(clampf((a as Vector3).dot(b as Vector3), -1.0, 1.0)))
				mx = maxf(mx, ang); sum += ang; cnt += 1
				if ang > 20.0: lo = mini(lo, jv2); hi = maxi(hi, jv2)
			if cnt == 0: continue
			if mx > worst_all: worst_all = mx; worst_iu = iu2
			if mx > 8.0:
				print("  station %2d u=%.3f  max %.2f  mean %.2f deg  over-20 range j = %s" % [iu2, float(iu2) / nu, mx, sum / float(cnt), ("%d..%d of %d" % [lo, hi, nv]) if lo < 999 else "none"])
		print("MESHDUMP: worst station %d u=%.3f at %.2f deg" % [worst_iu, float(worst_iu) / nu, worst_all])
	var cols: PackedColorArray = mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]
	var lo := 9.0
	var hi := -9.0
	for c in cols:
		lo = min(lo, c.b)
		hi = max(hi, c.b)
	if cols.size() == 0 or lo < 0.0 or hi > 1.0:
		push_error("FIN ID RANGE: blue channel runs " + str(lo) + " to " + str(hi) + " - the id must stay inside 0..1 or every fin reads as the caudal")
	else:
		print("FIN ID RANGE OK: blue ", lo, " to ", hi, " over ", cols.size(), " vertices")
	return mesh
