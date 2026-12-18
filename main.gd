extends Node3D
# KIN goldfish, Godot port. Geometry is the same procedural fish exported from the Three.js build.

# OVERALL FIELD SIZE. After the field moved behind the fish, the top band measured p90 0.039
# against 0.044 before the move (and 0.042 in the reference), so the whole field is 12.8 per cent
# small. One constant, tuned on its own before the depth falloff is touched.
const FIELD_SCALE := 1.13
const CAMZ := 3.2
const BACK_Z := -12.0   # the backdrop plane. Every depth in the scene is a fraction of this,
                       # so deepening the tank is one number, not a search for absolute offsets
const FOV := 49.0
# DEPTH STATIONS, derived from the reference, not chosen. At FOV 49 in a 412 px frame the
# apparent width of a fish is proportional to 1/(CAMZ - z), and the reference's two fish
# measure 0.329 and 0.223 of frame width, which is z -2.9 and z -5.8. (Which species is which
# is a separate question: this build has the pearl near and the moor far.)
const NEAR_Z := -5.8   # THE MOOR'S STATION, AND IT IS THE FAR FISH (Dec 19). The pearl takes the near station at -2.9 and the
                       # moor stands back at -5.8, so this name no longer points at the near animal. The old note claimed 0.50 of frame
                       # width at -7.8; the composition sampler measured 0.352 there, and at -5.8 with SC_MOOR the moor measures 0.224
                       # of a 412-wide frame (0.235 in the committed code - the difference is the moor's 10 per cent pose spread, not the scale).
                       # 1/(CAMZ - z) is confirmed to +1.5 and +0.3 per cent (captures/2026-12-19).
const FAR_Z := -11.0
# STEERING WEIGHTS. The horizontal intention and the depth intention are normalised
# SEPARATELY and then weighted, so a commanded depth is a number that can be measured.
# Before this the whole vector was normalised once at the end, so the depth term was scaled
# by whatever the lateral magnitude happened to be - and commanding three world units of
# depth produced a byte-identical measurement.
const STEER_H := 1.0
const STEER_Z := 1.0
const STEER_Z_GAIN := 2.0   # depth error in world units that gives a full-scale depth intention
const STEER_Z_SETTLE := 0.40  # beyond this depth error the fish swims there rather than drifts
# THE STATION SPRING (Dec 18). The two hand-set region fish were pinned, not swimming: their steering target was
# computed from bb/hh and their clamp from the region, and the two disagreed, so each was pushed at full strength
# toward a point its own clamp forbids. The station is now the REGION'S CENTRE, the pull is a spring with a dead
# zone whose magnitude survives into the direction blend and the speed, and a damping term acts against the fish's
# own closing speed. See the block in _step for the measurement that named the defect.
const ST_BAND_K := 0.60   # comfort band = this fraction of the region's SMALLER half-extent, so it always fits inside
const ST_ACC := 8.0       # spring stiffness, 1/s^2: acceleration toward the station per world unit of overshoot
const ST_DAMP := 4.0      # damping, 1/s, against the fish's OWN velocity. 8 and 4 give zeta 0.71: a return with no overshoot
const ST_VMAX := 0.80     # cap on the spring's own recovery speed, world units per second
const FIN_PARAMS := [
	[2.4, 0, 1.0, 26, 1.0], [2.4, 0, 1.0, 22, 0.7], [1.2, 0, 1.0, 22, 1.0],
	[1.4, 0, 1.4, 12, 0.9], [1.4, 0, 1.4, 12, 0.9], [0.9, 0, 2.0, 10, 0.9], [0.9, 0, 2.0, 10, 0.9],
	[0.3, 1, 0.5, 16, 0.9], [0.3, 1, 0.5, 16, 0.9]]
const KINDS := {
	"moor": {"top": Vector3(0.012, 0.012, 0.018), "belly": Vector3(0.04, 0.04, 0.05), "rim": Vector3(0.16, 0.18, 0.26), "pearl": 0.0,
		"fin": Vector3(0.03, 0.03, 0.04), "vein": Vector3(0.12, 0.13, 0.2), "edge": Vector3(0.22, 0.25, 0.34), "alpha": 0.88, "ring": Color(0.88, 0.56, 0.17)},
	"pearl": {"top": Vector3(0.93, 0.84, 0.75), "belly": Vector3(1.0, 0.94, 0.88), "rim": Vector3(1.0, 0.82, 0.66), "pearl": 1.0,
		"fin": Vector3(0.94, 0.88, 0.82), "vein": Vector3(0.78, 0.62, 0.52), "edge": Vector3(1.0, 0.94, 0.88), "alpha": 0.8, "ring": Color(0.70, 0.60, 0.42)},
}
const FISH_SCALE := 0.16
# COMPOSITION SCALE, one number per fish (Dec 19). These replace the x1.45 pale lever, which was compensating for a station
# the fish no longer stands at: multiplying by 1.45 and then by 0.297 cancels to the same picture as one factor on the base.
# Both are measured, not chosen: at -5.8 and -2.9 with every other term untouched the sampler read 0.425 and 0.760 of frame
# width, and these factors take them to the reference's 0.223 and 0.329. The applying pass read moor 0.224 and pearl 0.328;
# the committed code, run fresh, reads moor 0.235 and pearl 0.344. Both are correct and the difference is pose, not scale:
# within one 60 s window the moor's box swings 83.9 to 99.4 px, about plus or minus 10 per cent, because a turning fish
# presents a different silhouette, while the pearl's swings about 2 per cent. Every mean in this file carries its spread.
const SC_MOOR := 0.5247
const SC_PEARL := 0.4329
# the fish's own drawn envelope as a multiple of its scale, measured once from the largest extent the shipped fan
# reaches (half_w 0.818 at f.sc printed below) and held fixed so geometry cannot feed back into the swim bound
const EXT_K := 3.80
const MODES := [
	{"top": Color(0.655, 0.688, 0.850), "bot": Color(0.622, 0.662, 0.834), "surf": 0.915, "blossoms": true, "balls": 0, "fish": [0, 1], "fs": 0.202, "rays": 0.7, "shim": 0.15, "caps": ["Here they come", "Feed them"], "dark": 0.0, "glass": 1.0},
	{"top": Color(0.42, 0.67, 0.93), "bot": Color(0.30, 0.52, 0.86), "surf": 0.80, "blossoms": false, "balls": 0, "fish": [1, 0], "fs": 0.195, "rays": 1.0, "shim": 0.3, "caps": ["Too touchy...", "Too touchy... they'll faint"], "dark": 0.0},
	{"top": Color(0.78, 0.79, 0.96), "bot": Color(0.66, 0.68, 0.93), "surf": 1.5, "blossoms": false, "balls": 12, "fish": [0, 1], "fs": 0.221, "rays": 0.4, "shim": 0.1, "caps": ["Play with them"], "dark": 0.0},
	{"top": Color(0.85, 0.86, 0.99), "bot": Color(0.76, 0.77, 0.97), "surf": 1.5, "blossoms": false, "balls": 9, "fish": [0, 1], "fs": 0.182, "rays": 0.3, "shim": 0.2, "caps": ["Touch & tilt", "Touch & tilt to wave"], "dark": 0.0, "bowl": true},
	{"top": Color(0.09, 0.09, 0.10), "bot": Color(0.0, 0.0, 0.0), "surf": 1.5, "blossoms": false, "balls": 9, "fish": [1, 2], "fs": 0.195, "rays": 1.2, "shim": 0.8, "caps": ["Clear water", "& shimmering goldfish"], "dark": 1.0, "glass": 2.0},
]

class Fish:
	var node: Node3D
	var body: MeshInstance3D   # the body mesh, whose local space is the space the fin shader bends in
	var mats: Array = []
	var body_mat: ShaderMaterial
	var pos := Vector3.ZERO
	var region := Vector4.ZERO   # x,y centre and z,w half-extents; z>0 means the region is enforced every frame
	# DEPTH WAS NEVER HELD (Dec 14 03:5x). The region clamped x and y and left z free, and the path swims in z: at the first
	# capture the pale fish stood at z = -5.84, not the -0.3 its station sets. So the whole depth unit measured a fish at an
	# unrecorded depth, and the 150 px the centre moved was a fish swimming away from the camera rather than the fan dominating
	# a box. zhold pins the station's depth and zslack leaves room for a little swim.
	var zhold := 0.0
	var zslack := 0.25
	# THE STATION AND THE BAND (Dec 18). station is the point the spring pulls toward, and it is set FROM the
	# region (centre x,y; z from zhold) so the pull and the clamp cannot describe different places. band is the
	# dead-zone radius: inside it the spring commands nothing at all and the fish's own path has the whole say.
	var station := Vector3.ZERO
	var band := 0.0
	var vel := Vector3.ZERO   # the fish's own velocity, smoothed, for the spring's damping term
	var sprv := Vector2.ZERO  # the spring's own velocity, the state of the second-order response
	var spr := 0.0            # the spring's speed this frame as a fraction of ST_VMAX, recorded for the sampler
	var tilt := 0.30   # how far the body axis may leave horizontal; a second attitude, not a random one
	# THE AXIS IS HELD IN Z TOO (Dec 14 04:0x). The y clamp kept the body near horizontal but said nothing about z, and the path
	# drove the pale fish to (0.003, -0.620, -0.784) - 52 degrees away from the camera plane, so the frame showed its back with
	# both eyes visible and no fan work could fix a read that was a face. ztilt keeps the body in the camera plane.
	var ztilt := 0.25
	var dir := Vector3(1, 0, 0)
	var quat := Quaternion.IDENTITY
	var speed := 0.2
	var phase := 0.0
	var amp := 0.1
	var bend := 0.0
	var target := Vector3.ZERO
	var tt := 0.0
	var startle := 0.0
	var flee := Vector3.ZERO
	var pulse := 0.0
	var wake_t := 0.0
	var seed := 0.0
	var kind := "pearl"
	var on := true
	var mouth_off := 0.95
	var sc := 0.16
	var act := 0
	var act_t := 0.0
	var follow: Fish = null
	var roll := 0.0
	var idle := 0.0
	var curious := 0.0
	var eyes: Array = []
	var eye_nodes: Array = []   # the eye MESHES, so the read-back can prove they ride the head at every timestamp
	var chain := PackedFloat32Array()
	var pers := 1.0
	var pending := -1.0
	var pend_from := Vector3.ZERO
	var coast := false
	var look := Vector3(0,0,1)

var fishes: Array = []
var pellets: Array = []
var ripples: Array = []
var specks: Array = []
var cam: Camera3D
var water_quad: QuadMesh
var water_mat: ShaderMaterial
var label: Label
var label_t := 0.0
var fed := 0
var t := 0.0
const FREEZE_T := 15.1
var step_acc := 0.0
var dbg := FileAccess.file_exists("res://debug.flag")
var down := false
var pointer_w := Vector3.ZERO
var lead: Fish = null
var drag_ripple_t := 0.0
var stirs: Array = []
var meshes := {}
var fin_shader: Shader
var body_shader: Shader
var ripple_shader: Shader
var rng := RandomNumberGenerator.new()
var model_mesh: Mesh
var model_mesh_pale: ArrayMesh
var model_a: Texture2D
var model_n: Texture2D
var model_shader: Shader
var mode := 0
var post_mat: ShaderMaterial
var ball_shader: Shader
var blossoms: Array = []
var balls: Array = []
var ripple_list: Array = []
var tilt := Vector2.ZERO
var tilt_auto := Vector2.ZERO
var caps: Array = []
var cap_i := 0
var dots: Array = []
var bowl_r := 0.3
var swipe_start := Vector2.ZERO
var flower_tex: Array = []
var petal_tex: ImageTexture
var flower_soft: Array = []
var petal_soft: ImageTexture
var ft_lf: FileAccess = null
var ft_warp: int = 0
var ft_fs: float = 0.0
var ft_sep: float = 0.0
var ft_dir: String = ""
var ft_shots: Array = []
# PER-MATERIAL INDEX DUMP (Dec 15 10:3x). FT_MATIDX is a comma list parallel to FT_SHOTS: 1 indexes every mesh and
# hides the 2D overlays, 2 hides every mesh and leaves the overlays. Two captures at the same timestamp then account
# for the frame between them. Inert unless FT_MATIDX is set.
var ft_matidx: Array = []
var matidx_shader: Shader
var matidx_prev: Array = []
var matidx_hidden: Array = []
var ft_fr: int = 0
var solo_dbg := false
var solo_printed := false
var hh := 1.1647
var hw := 0.65
var UU := 1.3
# FLOWER_SCALE, the size-compensated bake (Dec 13 04:0x). The unit disc leaves only 0.04 of radius for a shift
# before the far petal clips flat, which capped a1 at 0.053 against the reference's 0.132. The flower is therefore
# baked at 1/1.156 of its old size inside the same 256 px texture, which leaves room for a shift up to 0.13, and
# the QUAD is multiplied by the same 1.156 so the apparent size is unchanged. The cost is 14 per cent of texel
# density at the same drawn size, which is measured rather than asserted (LANE-RECORD, resolution cost).
const FLOWER_SCALE := 1.156

func _ready():
	rng.randomize()
	if OS.get_environment("FT_SEED") != "": rng.seed = int(OS.get_environment("FT_SEED"))
	rng.seed = 7
	fin_shader = load("res://fin.gdshader"); body_shader = load("res://body.gdshader"); ripple_shader = load("res://ripple.gdshader"); ball_shader = load("res://ball.gdshader")
	cam = Camera3D.new(); add_child(cam); cam.position = Vector3(0, 0, CAMZ); cam.fov = FOV; cam.current = true
	var env := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.02, 0.03, 0.05)
	# BACKDROP TEST (Dec 13 07:2x). A translucent fin composites over whatever is behind it, so a rib/gap luma ratio
	# measured against one backdrop cannot tell a material with no contrast from a material whose contrast the
	# backdrop is compressing toward parity. Two known backdrops solve that: with the fin's own colour C unchanged and
	# backdrop B, display = alpha*C + (1-alpha)*B, so the DIFFERENCE between a white and a black backdrop is exactly
	# (1-alpha) - the fin's transparency, per pixel - and the black-backdrop frame is alpha*C, the fin's own
	# contribution. Run with FT_NOWATER and FT_NOBLOSSOM so nothing but the fin sits between it and the backdrop.
	var fbg: String = OS.get_environment("FT_BG")
	if fbg == "black": e.background_color = Color(0.0, 0.0, 0.0)
	elif fbg == "white": e.background_color = Color(1.0, 1.0, 1.0)
	# THE FILL'S HUE MUST EQUAL THE KEY'S HUE (Dec 15 16:0x). Measured on the shadow/lit station, the
	# reference's shadow and lit side share a hue to within 0.2 degrees - one illuminant at two intensities.
	# Ours spans 98.9 degrees because the ambient is blue (0.5/0.52/0.6) while the key is white, so the
	# shadow is lit by a different colour from the lit side. FT_AMBW blends the ambient from the shipped blue
	# (0) to neutral at the same luminance (1). FT_AMBW=0 must be byte-identical to the shipped frame.
	var ambw := float(OS.get_environment("FT_AMBW")) if OS.get_environment("FT_AMBW") != "" else 0.0
	var ambt := Color(0.5, 0.52, 0.6).lerp(Color(0.54, 0.54, 0.54), clampf(ambw, 0.0, 3.0))
	# FT_AMB (Dec 15 10:5x). The ambient LEVEL had no override; only its colour did, which is why the lifted shadow
	# could be diagnosed but not tested. 0.8 is the shipped value and FT_AMB=0.8 must be byte-identical to it.
	var amben := float(OS.get_environment("FT_AMB")) if OS.get_environment("FT_AMB") != "" else 0.80   # SHIPPING-CONFIG: restored to the 11 Dec shipped value; the AMB12/AMB45 arms are reachable with FT_AMB
	# THE AMBIENT IS ROTATED WITH THE TINT (Dec 15 13:0x). Rotating only the surface left the fill and the key at their
	# original hues, so the rotation composed differently at each end and the split opened 0.4 -> 11.2. Every colour factor
	# takes the same rotation here and in proc.gdshader, so the composed output is the rotation of the original.
	var hrot := float(OS.get_environment("FT_HROT")) if OS.get_environment("FT_HROT") != "" else 0.0
	if hrot != 0.0: ambt = Color.from_hsv(fmod(ambt.h + hrot / 360.0, 1.0), ambt.s, ambt.v)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = ambt; e.ambient_light_energy = 0.0 if OS.get_environment("FT_NOAMB") != "" else amben
	env.environment = e; add_child(env)
	# FT_KEY (Dec 15 11:5x). The key had no override. The shadow is made of ambient + backlight + emission and the key adds
	# only on the lit side, so the key is the one knob that should move lit L and the swing while leaving the shadow and the
	# shadow/lit hue split where they are. 1.1 is the shipped value and must be byte-identical.
	var keyen := float(OS.get_environment("FT_KEY")) if OS.get_environment("FT_KEY") != "" else 1.10   # SHIPPING-CONFIG: restored; the 0.42 arm is reachable with FT_KEY
	# FT_KEYP / FT_KEYY (Dec 15 12:2x). The key's DIRECTION, as distinct from its intensity. The visible flank faces the
	# camera; at pitch -50 the light comes steeply from above, so most of that flank can sit near the terminator, which is
	# what a bottom-heavy luminance distribution looks like (median at 0.284 of its own range against the reference's
	# 0.581). A rotation has its own N dot L and should move the middle without moving the darkest occluded end, which an
	# intensity cannot do. -50 and -30 are the shipped values and must be byte-identical.
	var keyp := float(OS.get_environment("FT_KEYP")) if OS.get_environment("FT_KEYP") != "" else -50.0
	var keyy := float(OS.get_environment("FT_KEYY")) if OS.get_environment("FT_KEYY") != "" else -30.0
	var l := DirectionalLight3D.new(); l.rotation_degrees = Vector3(keyp, keyy, 0); l.light_energy = keyen; add_child(l)
	# SHADOW PROBE (Dec 14 05:0x). A thin fin sheet beside the body casts a straight soft-edged band of roughly constant width, which
	# is exactly what the unexplained line across the body looks like, so the shadow can be removed on its own.
	if OS.get_environment("FT_NOSHADOW") != "": l.shadow_enabled = false
	# THE CAST TESTS (Dec 13 13:2x). The body's R-B sits at -0.0522 against the reference's -0.0134 and five single-variable
	# tests have eliminated the albedo, the backlight, the rim, the roughness, the water, the post and the ambient. These two
	# are what is left: the scene's own light colour, and RIM_TINT.
	if OS.get_environment("FT_LIGHTW") != "": l.light_color = Color(1, 1, 1)
	if OS.get_environment("FT_LIGHTW2") != "":
		l.light_color = Color(1, 1, 1)
		e.ambient_light_color = Color(0.5, 0.5, 0.5)
	if OS.get_environment("FT_NOLIGHT") != "": l.light_energy = 0.0   # TEST B2: the directional light as well
	_build_water()
	_load_model()
	for v in 4:
		flower_tex.append(_make_flower(true, false, v)); flower_soft.append(_make_flower(true, true, v))
	petal_tex = _make_flower(false); petal_soft = _make_flower(false, true)
	# SINGLE-BLOSSOM INSTRUMENT (Dec 12 17:50): the field cannot give an isolated blossom, so dump the BAKED
	# TEXTURE and measure the silhouette on one object with an unambiguous boundary. Set FT_DUMPFLOWER to a path.
	if OS.get_environment("FT_DUMPFLOWER") != "":
		# FIELD VARIANT DUMP (Dec 13 02:5x): the field bakes FOUR flower textures and picks one per blossom, so
		# the single petal_tex dump could never see the variants that make up most of the canopy. Each is written
		# beside the requested path with a _vN suffix so the lobe count of every variant is measurable offline.
		var dp: String = OS.get_environment("FT_DUMPFLOWER")
		for v in 4:
			flower_tex[v].get_image().save_png("%s_v%d.png" % [dp.get_basename(), v])
		petal_tex.get_image().save_png(dp)
	# THE BAKED MESHES WERE PARSED AND THROWN AWAY (Dec 14 06:1x). This ran unconditionally at startup, loading 1.06 MB of JSON -
	# fish.json 530,784 bytes and fish_moor.json 531,764 - into meshes[], and then _make_fish returned the PROCEDURAL fish because
	# _load_model has already set model_mesh, so every byte was parsed for nothing. They are also 88 per cent of the 1.20 MB pck.
	# Guarded, and excluded from the export; the fallback mesh path stays in the source for anyone who turns the procedural build off.
	if model_mesh == null:
		for k in ["moor", "pearl"]:
			meshes[k] = _load_meshes("res://fish.json" if k == "pearl" else "res://fish_moor.json")
	var fish_counter := 0
	for k in ["moor", "pearl", "pearl2"]:
		if OS.get_environment("FT_ONLYMOOR") != "" and k != "moor": continue
		var f := _make_fish("pearl" if k == "pearl2" else k, fish_counter)
		f.node.set_meta("owner", k)   # ARM: NODEID - the matidx pass names an owner from this
		fish_counter += 1
		f.dir = Vector3(1 if rng.randf() < 0.5 else -1, 0, 0.2).normalized(); f.phase = rng.randf() * 6.0; f.seed = rng.randf() * 100.0
		f.quat = _basis_for(f.dir).get_rotation_quaternion()
		if k == "pearl2" and OS.get_environment("FT_HIDEFISH2") != "":
			f.node.visible = false
		# PEARL2 PLACED, STILL DORMANT (Dec 13 19:2x). It was built at the world origin at unit scale and switched off by the
		# mode's fish list, so any mode that ever includes its key would have put a 3.4x fish in the middle of the tank. It is
		# given the same scale as the two placed fish and a position a third fish would plausibly swim at, and left out of the
		# mode's list so nothing changes visually. Deleting it was the alternative and it touches four index-addressed
		# structures; placing it touches one line.
		if k == "pearl2":
			f.node.scale = Vector3(0.297344, 0.297344, 0.297344)
			f.node.position = Vector3(0.85, -0.12, -8.6)
		f.pers = rng.randf_range(0.8, 1.25); f.chain.resize(14)
		fishes.append(f)
	for i in 70:
		var m := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 0.006 + rng.randf() * 0.008; sm.height = sm.radius * 2; sm.radial_segments = 6; sm.rings = 3
		var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.albedo_color = Color(1, 1, 1, 0.35); mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		sm.material = mt; m.mesh = sm
		m.position = Vector3(rng.randf_range(-1.2, 1.2), rng.randf_range(-1.2, 1.2), rng.randf_range(-1.5, 0.8)); add_child(m)
		specks.append({"n": m, "v": rng.randf_range(0.01, 0.04), "s": rng.randf() * 6.0})
	# post layer: realistic water distortion, ripples, glass bowl
	var pl := CanvasLayer.new(); pl.layer = 5; add_child(pl)
	var cr := ColorRect.new(); cr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	post_mat = ShaderMaterial.new(); post_mat.shader = load("res://post.gdshader"); cr.material = post_mat; pl.add_child(cr)
	# FT_NOPOST (Dec 13 07:7x): hide the full-screen post pass. It reads hint_screen_texture and applies a multiplicative
	# grade plus additive terms, so it is a candidate for the factor-of-two disagreement between the alpha the shader
	# computes and the alpha recovered from a black-versus-white frame pair. Toggle rather than reason about it.
	if OS.get_environment("FT_NOPOST") != "": cr.visible = false
	var cl := CanvasLayer.new(); cl.layer = 20; add_child(cl)
	label = Label.new(); label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	label.anchor_top = 0.235; label.anchor_bottom = 0.235; label.offset_top = 0.0; label.offset_bottom = 74
	label.add_theme_font_size_override("font_size", 24); label.add_theme_color_override("font_color", Color(1, 1, 1, 0.92))
	# white text over pale pink blossoms disappears in the middle of a word: an outline, not a
	# heavier shadow, is what survives a background brighter than the water
	label.add_theme_constant_override("outline_size", 6)
	label.add_theme_color_override("font_outline_color", Color(0.30, 0.27, 0.40, 0.55))
	label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.55)); label.add_theme_constant_override("shadow_offset_x", 2); label.add_theme_constant_override("shadow_offset_y", 2)
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	cl.add_child(label)
	var hb := HBoxContainer.new(); hb.alignment = BoxContainer.ALIGNMENT_CENTER; hb.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	# TOUCH TARGETS (Dec 12 14:00): 56x50 design px is 42.7 x 38.2 CSS px on a 412 wide phone, under the
	# 44 px guidance on both axes, with 4 px between neighbours - a thumb landing between two modes is a
	# wrong state rather than a missed tap. 64x64 with 8 px separation is 49x49 CSS px and a 6 px gap, and
	# five of them still fit in 336 of the 540 design pixels.
	hb.offset_top = -84; hb.offset_bottom = -16; hb.add_theme_constant_override("separation", 8); cl.add_child(hb)
	var dimg := Image.create(32, 32, false, Image.FORMAT_RGBA8)
	for y in 32:
		for x in 32:
			var dd := Vector2(x + 0.5 - 16.0, y + 0.5 - 16.0).length()
			# a faint ring outside the filled dot, so the glyph reads as something you can tap rather
			# than as decoration, without making it heavy
			var dalpha: float = clampf((7.0 - dd) * 1.5, 0.0, 1.0)
			var dring: float = clampf((1.5 - absf(dd - 11.0)) * 1.3, 0.0, 1.0) * 0.42
			dimg.set_pixel(x, y, Color(1, 1, 1, maxf(dalpha, dring)))
	var dtex := ImageTexture.create_from_image(dimg)
	for i in MODES.size():
		var b := TextureButton.new(); b.texture_normal = dtex; b.ignore_texture_size = true; b.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
		b.custom_minimum_size = Vector2(64, 64); b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(_set_mode.bind(i)); hb.add_child(b); dots.append(b)
	_set_mode(0)
	if OS.get_environment("FT_MODE") != "": _set_mode(int(OS.get_environment("FT_MODE")))
	ft_warp = 900   # ARM: WARP900_MARKER deterministic 900-step sequence at 1/60 before the freeze
	ft_fs = float(OS.get_environment("FT_FS"))
	ft_sep = float(OS.get_environment("FT_SEP"))
	ft_dir = OS.get_environment("FT_SHOT")
	if OS.get_environment("FT_MATIDX") != "":
		matidx_shader = load("res://matidx.gdshader")
		for q2 in OS.get_environment("FT_MATIDX").split(","): ft_matidx.append(int(q2))
	for q in OS.get_environment("FT_SHOTS").split(","):
		if q != "": ft_shots.append(float(q))
	if ft_fs > 0.0:
		for f: Fish in fishes: f.sc = ft_fs
	var lg := OS.get_environment("FT_LOG")
	if lg != "": ft_lf = FileAccess.open(lg, FileAccess.WRITE)
	ft_nospr = OS.get_environment("FT_NOSPRING") != ""
	if OS.get_environment("FT_PERT") != "":
		# FIVE PER CENT IS THE CEILING, NOT A PREFERENCE. The offset is a fraction of the visible half-width at the
		# station's depth, so 10 per cent is 0.21 world units against the pale fish's region half-extent of 0.15: its
		# own guard skips that fish and the arm measures the moor alone while reporting a two-fish test. A clamp here
		# rather than a note in a runbook, because the runbook is not what runs.
		var pert_in := float(OS.get_environment("FT_PERT"))
		_pert = minf(pert_in, FT_PERT_CEIL)
		if pert_in > FT_PERT_CEIL:
			print("PERT CLAMPED %.0f%% -> %.0f%%: above %.0f%% the offset exceeds the pale region's half-extent and its guard skips that fish, so the arm would measure one fish and report two" % [pert_in * 100.0, _pert * 100.0, FT_PERT_CEIL * 100.0])
		_pert_t = float(OS.get_environment("FT_PERT_T")) if OS.get_environment("FT_PERT_T") != "" else 30.0
		_pert_hold = OS.get_environment("FT_PERT_HOLD") != ""

func _make_flower(flower: bool, soft := false, variant := 0) -> ImageTexture:
	# RESOLUTION TEST (Dec 12 10:13): bake at 256 to see whether the soft petals are an
	# upscaling artifact or a property of the shape functions. FT_TEXN overrides for the A/B.
	var n: int = int(OS.get_environment("FT_TEXN")) if OS.get_environment("FT_TEXN") != "" else 256
	# WASH OFF, for the controlled test of whether the warm/cool wash is what fills the groove. Hoisted out of the
	# pixel loop because OS.get_environment per pixel would dominate the bake. A debug path only: no default run
	# sets it, so nothing the user sees depends on it.
	var nowash: bool = OS.get_environment("FT_NOWASH") != ""
	var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
	# VARIETY: one texture repeated a few hundred times reads as a stamp. Three lobe counts,
	# three notch depths and three stamen counts, picked per blossom.
	# PETAL COUNT IS FIVE, ON EVERY VARIANT (Dec 13 03:0x). The table used to be [5,4,6,5] and the field drew
	# variant 1 on 55 per cent of blossoms and variant 2 on 20, so three quarters of the canopy carried four or
	# six petals. The reference is five on every countable blossom: five in f017, all five-petal, none four
	# (coordinates in LANE-RECORD.md). Petal count is the ONE property of this flower with a measured truth, so
	# it is the last thing that should be spent on variety. The variety lives in the centre instead - warm
	# amount -1, 0, 0.45, 1 and spoke counts 7, 6, 9, 8 - which the reference does not pin, plus per-blossom
	# rotation and size. If the field reads stamped, vary those, not this.
	var lobes: float = 5.0
	var seg := TAU / lobes
	# LOPSIDED, PER VARIANT (Dec 13 03:4x). The reference's blossom 2 has its yellow centre 3.8 px from the blob
	# centroid on a radius of about 45, so its flower sits off its own geometric centre by roughly eight per cent,
	# and its outline harmonic content shows it: a1 0.132 against a5 0.058. Ours is a1 0.010 against a5 0.082 -
	# symmetric about the texture centre, so perfectly regular, which is what makes it read as a stamp. This shifts
	# the whole flower inside its own quad, which is a rigid shift: it adds a FIRST harmonic and leaves the 5-fold
	# modulation and every other harmonic where they were. That is the prediction the change has to meet; if a2 to
	# a4 rise with a1, the shape got lumpy rather than uneven and the change is withdrawn.
	# AMPLITUDE IS LIMITED BY THE FRAME. The petal tip sits at 0.96 of the unit disc, so only 0.04 of radius is
	# available before the far lobe is clipped flat by the texture's own edge. The tip goes to 0.95 (a one per cent
	# shrink, well inside the size distribution's own spread) and the largest shift is 0.047, which lands at 0.997.
	# v1 PULLED IN FROM 0.130 TO 0.110 (Dec 13 04:1x, ordered). The reference's only two measurable blossoms read a1
	# 0.132 and 0.039, so the observed range is 0.039 to 0.132. v1 at 0.130 read a1 0.147, PAST the top of that
	# range - being short of the reference was the original defect, but overshooting it is a different error and it
	# extrapolates past the only measurement there is. 0.110 predicts a1 about 0.124, just under the high sample.
	# The other three are untouched so the spread stays; if a variant reads as deformed rather than natural, the
	# lever is that variant's shift, not the mechanism.
	var lopsided: Array = [Vector2(0.030, 0.000), Vector2(-0.0778, 0.0778), Vector2(0.000, -0.100), Vector2(0.070, 0.000)]
	for y in n:
		for x in n:
			var px := (x + 0.5) / n * 2.0 - 1.0; var py := (y + 0.5) / n * 2.0 - 1.0
			if flower:
				# scale first, then shift, so the shift is in the texture's own units and is not itself scaled
				px *= FLOWER_SCALE; py *= FLOWER_SCALE
				var off: Vector2 = lopsided[variant]
				px -= off.x; py -= off.y
			var r := sqrt(px * px + py * py); var th := atan2(py, px)
			var a := 0.0; var c := Color(1, 0.9, 0.93, 1)
			if flower:
				# PETAL SHAPE (Dec 12 10:11): a cosine lobe is pointed by construction, which is why the
				# blossoms read as starbursts. A cherry petal is BROAD and ROUNDED at the tip, PINCHED at
				# the base, with a small notch at the tip - so the outline is built in petal-local
				# coordinates: a lateral half-width that grows from the base to the tip, a rounded cap at
				# the outer radius, and a notch cut into the tip.
				var ang := fposmod(th + seg * 0.5, seg) - seg * 0.5   # signed offset from the petal centre
				var rel := absf(ang)                                  # 0 at the petal centre, seg/2 at the seam
				var d0 := 0.10
				var t: float = clampf((r - d0) / (0.94 - d0), 0.0, 1.0)
				var sector: float = r * sin(seg * 0.5)                # arc half-width of this petal's sector
				# narrowed (0.30 + 0.52) so the seam between petals stays visible instead of being
				# covered by the neighbour, which is what the first version of this arm did
				# OVERLAP (Dec 12 10:19): the petals used to be NARROWER than their own sector - 0.82 of it at
				# the rim - so every petal sat in its own slot with a gap either side and the blossom read
				# as a pinwheel of five separate blades. The reference's petals CROSS their neighbours:
				# each one runs past its own slot and lies over the next. Widened so the crossing begins
				# past t 0.74 while the base stays pinched. No extra cost: the pixel's own sector still
				# decides which petal paints it, which is what gives a consistent shingle order.
				# PASS 3 (Dec 12 10:21): pass 2 gave five lobes but the seams cut almost to the centre, so the
				# flower read as a clover with narrow blades. The reference's petals are BROAD and touch
				# over most of their length, with only a shallow dip between tips. Pinch kept at the base
				# (0.55) and the petals run past their own slot past t 0.75 (1.15 at the tip).
				# NO BASE GAP (Dec 12 13:20): at 0.55 of its own sector near the base, a petal left a wide
				# wedge between itself and its neighbour that NEITHER covered, and the water showed
				# through as a blue star. The base pinch is invisible now that the inner disc is filled
				# solid, so the petal runs at 0.90 of its sector at the base and past 1.0 from t 0.33:
				# no gap survives anywhere outside the solid centre.
				var half_w: float = sector * (0.90 + 0.30 * t)
				var lat: float = r * sin(ang)                         # lateral offset inside the petal
				var inside: float = half_w - absf(lat)
				# LOBED OUTLINE (Dec 12 10:20, pass 2): a cap at a FIXED radius makes the whole
				# blossom a disc whatever the petals do inside it, and pass 1 read as a round blob with
				# dark chevrons on it. The cap now falls away with lateral distance from the petal
				# centre, so each tip reaches 0.96 and the outline dips between petals: five lobes.
				# SILHOUETTE SCALLOP DEEPENED (Dec 12 17:40): the scallop was 0.09 of the radius at the petal seam,
				# which on a blossom of radius 12 px is about one pixel - so the outline read as a circle with lobes
				# painted INSIDE it, exactly as Main described from the matched-scale sheet. At small sizes the
				# perimeter is what the eye reads. 0.09 -> 0.22 puts roughly 2.6 px of scallop on a 12 px blossom,
				# which is a perimeter you can see, without going so far that the petals separate into blades.
				# SCALLOP DEEPENED (Dec 12 18:58, ordered, same unit as the body warmth). Desaturating the
				# seams cost about 15 per cent of the lobe amplitude, because part of the structure had been
				# carried by their chroma. The lobes now have to come from the BOUNDARY, so the dip between
				# petal tips goes from 0.22 to 0.34 of the radius. The two changes trade in opposite
				# directions on the silhouette, so they are measured together rather than one at a time.
				var rc: float = 0.95 - 0.34 * pow(clampf(absf(lat) / (sector * 1.15), 0.0, 1.0), 2.0)
				inside = minf(inside, (rc - r) * 26.0)                # lobed outer cap
				inside -= 0.085 * exp(-pow(lat / 0.075, 2.0)) * smoothstep(0.72, 0.94, r)   # tip notch
				a = clampf(inside * 26.0, 0.0, 1.0)
				# NEIGHBOUR COMPOSITE (Dec 12 13:19): the petals cross now, but the SEAM between two
				# of them was still a hole, and the water behind showed through it as a blue-grey slot -
				# visible at 5x as a star of background between the petals. A radial fill painted spokes
				# (a fill that varies with radius produces radial structure), so the fill is a function
				# of the GAP instead: the neighbouring petal is evaluated at the same radius on the far
				# side of the seam and its coverage is composited in. Both petals share the same colour,
				# so coverage alone closes the hole, and the seam still reads through the shadow below.
				var ang_nb: float = seg - rel
				var inside_nb_a: float = half_w - absf(r * sin(ang_nb))
				inside_nb_a = minf(inside_nb_a, (rc - r) * 26.0)
				a = maxf(a, clampf(inside_nb_a * 26.0, 0.0, 1.0))
				# SOLID CENTRE (Dec 12 13:20): the neighbour composite changed NOT ONE PIXEL, which
				# proves the petals already cover each other at the seam - so the star of background was
				# not a seam hole at all. It is the BASE GAP: at small radius a petal is only 0.55 of its
				# own sector wide, so between two adjacent petals there is a wide wedge that NEITHER
				# covers, and the water shows through it as a blue star. A cherry blossom's petals join
				# into a solid base, so the inner disc is filled solid with a narrow taper. The earlier
				# attempt at this failed because it faded across the WHOLE flower and painted radial
				# arms; this is a disc with a 6 per cent taper, which has no radial structure to paint.
				var solid: float = clampf((0.42 - r) * 18.0, 0.0, 1.0)
				a = maxf(a, solid)
				var tt := clampf(r / 0.95, 0.0, 1.0)
				# cherry pink: the reference's pale petal area measures rgb 0.96,0.86,0.92 (green is the
				# LOW channel, not blue), so this is a magenta pink and not a salmon one
				# VALUE ARM (Dec 12 10:08): the reference's petals are near WHITE, its water is a mid
				# blue, and the shadow between petals is a deeper PINK than either - a three-step ladder
				# inside one blossom. Ours had petals and background at almost the same lightness, so
				# the detail was drawn and invisible. Rim to white, centre stays pink.
				# the pink is held to the inner part of the petal so the broad outer petal stays near white,
				# which is the reference's ladder: pale petals, deeper pink only toward the centre
				# PETAL WARMTH (Dec 12 10:28), measured as a SEPARATION from the water so the water's own
				# cast cancels: on bright pixels (lum>225) the reference's blossoms sit 22 levels BELOW
				# its water on the red-minus-green axis (water G-R +9, bright pixels -13), while ours
				# sat only 7 levels below (water +9, bright pixels +2). Ours was not cyan in absolute
				# terms, it was NEUTRAL where the reference is warm. Green at the rim drops from 0.97 to
				# 0.90, about 18 levels, to open that separation.
				# BLUE (Dec 12 10:29): red-minus-blue over bright pixels is -16.4 for ours against -11.0 and
				# -7.2 for the reference, so the petals are 5 to 9 levels too blue. Same instrument as the
				# red-green fix, same shape of change: blue at the rim comes down 0.025, about 6 levels,
				# which predicts landing near -10 and inside the reference's range.
				# WHITE PETAL, PINK BASE (Dec 12 13:26): measured on the reference's cleanest blossoms, the
				# petal BODY is essentially WHITE with a hint of blue - 250,248,255 and 245,230,253 - and the
				# pink is a BASE property that has decayed to nothing by the outer third. Radial bands on
				# four reference blossoms give red-minus-green +9 to +19 at the centre falling to -3 to +3
				# at the tip. OURS was the other way round: the RIM colour itself was (1.0,0.90,0.965), i.e.
				# red-minus-green +26 at the very tip, so the whole petal was pink and the flower read
				# flat however deep the shadow went. Rim now white-blue, pink added toward the base only.
				# TUNED AGAINST THE REFERENCE'S RADIAL BANDS (Dec 12 13:27): the first version of this change
				# made the whole petal white and the pink fell off by pow(1-tt,5), which took red-minus-green
				# to -7 at mid radius where the reference sits at +8, i.e. it overshot into a greenish petal.
				# The reference's decay is gentle: +9 at the centre, +8 at mid, +5, +2 at the tip. A slower
				# exponent and a warmer base reproduce that ramp.
				# SHAPED PINK TRIED AND REVERTED (Dec 12 13:35): a radial bump was built to match the
				# reference's per-band profile, and it made the AGGREGATE worse - red-minus-green over all
				# bright pixels fell from +12.7 to +7.9 against the reference's +12.5 to +13.7, i.e. the
				# petals went visibly pale. The two instruments disagree (see the lane record); the
				# aggregate covers 30k-44k pixels and is the instrument the warmth and blue axes were
				# settled on, the per-band profile covers about 100 pixels in its outer bands. Kept the
				# monotone ramp and left the per-band shape as an open question rather than tuning to noise.
				var pink: float = pow(1.0 - tt, 1.6)
				# WARM WHITE, NOT NEUTRAL WHITE (Dec 12 13:29): the bright-pixel instrument (lum>0.85, the
				# same one used for the warmth and blue axes) says the reference's petals are a WARM
				# pink-white - red-minus-green +13.7 and +12.5 on f006/f007, red-minus-blue -3.6 and -8.7 -
				# while ours measured +1.6 and -16.3: 12 levels too green-dominant and 12 too blue. A neutral
				# white in the shader cannot produce that, because the blossom draws at about 0.65 effective
				# coverage over blue-grey water, which pulls every rendered petal toward the water's cast.
				# Solving the blend for the reference's rendered value gives a shader colour of roughly
				# 255,236,242 - a distinctly PINK white. That is what the reference's petal body actually is.
				# WARMTH RESTORED (Dec 12 14:10): the density change removed blossoms, and with them the pink
				# that was holding the field at red-minus-green +11.0; it came out at +10.0, which is 2.5
				# BELOW the reference's floor of +12.5 rather than inside its range. The warmth goes back into
				# the petal body, not into more blossoms, because blossoms are the knob that re-bridges the
				# canopy. Green at the rim comes down 0.015, about 4 levels, which predicts +12.5 rendered.
				# Blue is untouched, so red-minus-blue stays where it was settled.
				# BODY WARMTH (Dec 12 18:58, ordered). The seam desaturation left the petal body's own hue
				# exactly where it was: measured on the solo blossom the body renders R-G +0.007 while the
				# reference's flower carries warmth over 44 to 91 per cent of its area at R-G +0.115 to
				# +0.128. The reference is warm ACROSS the body; ours was cool across the body with the warmth
				# confined to the seams, which is why removing the seams left it dusty rather than white.
				# Green at the rim comes down 0.12 in ONE step and the response is measured rather than
				# predicted, because the rendered value depends on coverage over the water and that is not
				# known analytically. Field-level aggregate warmth is the guard: it sat at +11.0 against the
				# reference's +12.5, so it must move toward +12.5 and not past it.
				# BACKED OFF ON THE FIELD GUARD (Dec 12 18:59). Green at the rim 0.915 -> 0.795 moved the
				# field aggregate from R-G +11.4 to +15.6 levels against the reference's +12.5, which is an
				# overshoot, so the change comes back to the value a two-point solve through those two
				# measurements gives for +12.5: 0.915 - 0.26 * 0.12 = 0.884. CAVEAT RECORDED WITH THE NUMBER:
				# the bright-pixel population HALVED across that step, 27258 to 11116, so part of the +15.6
				# is a different set of pixels rather than a uniformly warmer field, and the interpolation
				# assumes a linearity the population change does not guarantee. The scallop stays at 0.34.
				# THE BACK-OFF WAS TRIED AND REVERTED, because it did not do what the guard intended. Green at
				# 0.884 measured field R-G +15.4 against 0.795's +15.6 - no improvement at all - while the
				# flower's warmth collapsed from 49 per cent of its area to 6 per cent. Two points 0.089 apart
				# in green differ by 0.2 levels of field aggregate, so the field instrument is NOT measuring
				# this axis linearly, and its bright-pixel population moved 27258 -> 11116 -> 22708 across the
				# three steps, i.e. THE GUARD'S OWN MEMBERSHIP DEPENDS ON THE CHANGE IT IS GUARDING. A
				# luminance-threshold aggregate cannot serve as a guard for a change that moves luminance
				# across that same threshold. 0.795 is kept because it is the point that matches the reference
				# on the instrument that compares like with like, and the field figure is reported as an
				# overshoot that could not be verified rather than as one that was cleared.
				# BLUE DOWN (Dec 12 19:01, ordered). The flower rendered (0.80, 0.78, 0.954) against the
				# reference's (0.937, 0.822, 0.908): red-minus-blue -0.154 against +0.029, 46 levels apart,
				# and the excess is entirely in BLUE. No amount of green fixes a lilac. Blue at the rim comes
				# down 0.045 in one step, the same order as the green step that moved R-G by 0.09 rendered,
				# and the response is measured rather than predicted. Pass condition: the flower's
				# red-minus-blue lands near the reference's +0.029. The field figure is a SCENE guard only -
				# it is dominated by blue water filling most of the frame and cannot adjudicate one flower.
				# RETARGETED AGAINST THE NEAR MATERIAL, WHICH IS THE ONLY VALID COMPARISON. Every colour step
				# this session was measured on a solo blossom carrying the FAR tint - albedo (0.86, 0.88, 1.0)
				# at alpha 0.72 - because albedo_color is set once in the build loop and its cluster sits at
				# z about -21. Forcing the NEAR values (albedo 1, alpha 0.97) on the same texture gave
				# (0.914, 0.748, 0.868) with R-G +0.166 and R-B +0.046 against the reference's +0.083 and
				# -0.029: TOO WARM on both axes, not too dark and not too blue. So green goes back up to 0.935
				# and blue to 1.0, which is the two-point solve through the measured transfer of about 0.6 : 1.
				c = Color(1.0, 0.935 - 0.055 * pink, 1.0 - 0.005 * pink, a)
				var vein := exp(-pow(rel / 0.05, 2.0)) * smoothstep(0.7, 0.1, r) * 0.18
				c.g -= vein; c.b -= vein * 0.6
				# PETAL SEPARATION (Dec 12 10:06): a shadow line between petals. The old 0.18 vein was
				# a hairline and vanished at draw size; this is 0.34 deep and 0.12 wide in texture space,
				# which is 4 to 6 px on screen at the 60-100 px a blossom now draws.
				# tapered: full depth only near the RIM, fading out by r 0.45. At full radial length the
				# separation read as umbrella spokes; the reference's petals separate at their edges.
				# OVERLAP SHADOW: with the petals crossing, the line you see is the NEIGHBOUR'S outer edge
				# lying across this petal, not a gap at our own sector boundary. The neighbour sits seg
				# away, so its lateral offset at this pixel is r*sin(seg-|rel|) and its half-width is
				# the same as ours at the same radius. Shadow where that edge crosses.
				var inside_nb: float = half_w - r * sin(seg - rel)
				# SEPARATION RESTORED (Dec 12 13:21): closing the base gap filled the seams with pale petal and
				# the flower went FLAT - the gaps had been doing the separating, as holes. A real blossom
				# separates its petals with a SHADOW, so with the holes gone the shadow can carry it:
				# stronger and deeper, which is safe now because it is a line along the seam rather than
				# the neighbour's edge crossing a gap.
				# SOFTER WIDER SEAM (Dec 12 13:27): at 0.078 wide the pink line read as crisp regular
				# SPOKES at 5x - a stripe per petal boundary rather than transmitted light. Widened.
				# SEAM FADES AT THE RIM (Dec 12 13:31): the pink-extent profile - red-minus-green on petal
				# pixels only (lum>0.85) in five radial bands - showed ours RISING toward the tip, 13.5 9.8
				# 7.1 10.7 13.7, where both reference blossoms FALL, 9.2 12.3 12.6 9.9 7.6 and 19.7 16.2
				# 13.1 11.2 8.4. The body's pink already dies by the tip, so the tip pink was the SEAM:
				# the shadow term is at full strength everywhere past r 0.72 and the five seams converge
				# there. Faded out toward the rim, which is also what stops it reading as a star of spokes.
				# A3 (Dec 12 13:53): seam depth 0.40 to 0.62, ordered on the boundary-gradient instrument
				# (per blossom 0.0258 against a 0.0147 target, frame-wide 0.0225 against 0.0212, filled-mask
				# definition). Narrowed at the same time from 0.095 to 0.070 because at 0.62 deep the seam read
				# as broad pink WEDGES between the petals rather than as a line, which is a width problem and
				# not a depth one. The rim fade is kept: a deeper seam without it would converge into spokes.
				var shadow := exp(-pow(inside_nb / 0.070, 2.0)) * smoothstep(0.28, 0.72, r) * (1.0 - smoothstep(0.86, 1.0, r)) * 0.62
				# and the shadow is a deeper PINK rather than a neutral darkening, which is what makes the
				# ladder read as three values instead of as a dimmer version of two
				# the shadow is multiplied by the petal's own alpha: at the petal EDGE alpha is partial,
				# so a full-strength deep pink there painted a coloured fringe along every seam - the
				# "pink dashes radiating past the petals" that the first render of this arm showed.
				# SHADOW COLOUR (Dec 12 10:24): the crossing shadow was lerping to 0.78,0.42,0.58, which is a
				# dusty rose only while the surrounding petal is pink. Over a near-white petal it reads as a
				# DARK BROWN CHEVRON, i.e. dirt on the flower rather than depth. A shadow between two
				# near-white petals is a desaturated pink one or two steps down, so the target colour is
				# lightened and the term is widened to read as shading rather than as a mark.
				# SHADOW VALUE (Dec 12 10:29): the colour went the right way and the VALUE did not. The lerp ran
				# to 65 per cent of the way toward a colour 0.25 below the petal in green - a 40-level drop -
				# so it read as a dark mark rather than as depth at drawn size. A shadow between two
				# near-white petals is 3 to 8 levels down: target lightened and the lerp capped at 0.45.
				# SEAM HUE (Dec 12 13:26): the seam target was a near-NEUTRAL pale mauve - saturation 0.13 -
				# which gives the tonal range back but makes the blossom look dusty. A line between petals
				# PETAL SEAM CONTRAST raised 0.40 -> 0.78. The seam colour was TRIED cooled to a pale lilac and that CUT
				# the lobe amplitude from 0.0181 to 0.0132, because the structure comes from the seam's luminance, not
				# its hue. Kept pink: R-G +0.054 against the reference's +0.048, i.e. 0.006 pinker for 65 per cent
				# more petal structure, which is the better trade and is measured rather than assumed. (Dec 12 17:25): the blossoms measured a 5-fold lobe amplitude of
				# 0.0110 against the reference's 0.0348 native and 0.0261 at matched scale - i.e. almost no five-lobed
				# shape survives to the screen, and the 3-fold amplitude was as strong as the 5-fold, which is what an
				# isotropic disc looks like. The lobes exist in the outline; they were washed out by a soft seam.
				# is light TRANSMITTING through the petal edge, so it is a deeper, more SATURATED version of
				# the petal's own hue, not a darker grey: same hue (322 deg), saturation raised from 0.13 to
				# 0.36, and the lerp capped lower so the value drop stays small.
				# SEAM DESATURATED, NOT DARKENED (Dec 12 18:56). Main looked at the matched-scale sheet and
				# named the saturated magenta wedges as the bigger error than the round outline: they read as a
				# LOGO printed on a pale disc rather than as a flower, and they read that way at every size the
				# field actually draws at. The seam colour was (0.94, 0.60, 0.80), saturation 0.36. It is now
				# (0.82, 0.66, 0.76), saturation 0.20, with LUMINANCE HELD: 0.719 against the old 0.724, because
				# the earlier attempt to cool this seam cut the lobe amplitude from 0.0181 to 0.0132 and showed
				# the structure lives in the luminance drop, not in the hue. So the chroma comes out and the
				# value drop stays.
				# TONAL GRADING: the lerp was clamped at shadow/0.40 while the shadow term reaches 0.62, so every
				# seam core saturated the clamp and painted a FLAT patch of the target colour. Dividing by the
				# term's own maximum makes the lerp proportional and gives the seam a gradient instead of a fill.
				# SEAM AMOUNT CUT TO 0.35 OF ITSELF (Dec 13 03:3x), and the reason is a measurement rather than a
				# look. On the solo object at the render's own radius the luma step across the groove measured
				# +0.202 on the variant drawn on 55 per cent of the canopy, against +0.023 on the reference's
				# isolated blossom: about eight times. A controlled bake with the warm/cool wash disabled made all
				# four variants read +0.202 identically, which confirms the wash is what was filling the groove on
				# the other three and that the groove's own strength was the same everywhere. The hue and the shape
				# of the lerp are unchanged; only how much of it lands is cut, so the structure the Dec 12 entry
				# warned lives in the luminance drop is reduced rather than removed. Predicted: 0.202 -> 0.07.
				c = c.lerp(Color(0.82, 0.66, 0.76), clampf(shadow / 0.62, 0.0, 1.0) * 0.35 * clampf(a * 2.5, 0.0, 1.0))
				# stamens: short yellow spokes from the centre, which the reference has and a flat
				# pink disc does not
				# CENTRE - CORRECTED Dec 12 17:05. The block that stood here claimed, from a per-blossom
				# instrument, that the reference has "NO yellow core at all on ten of twelve" blossoms, and
				# the centre colour was paled on the strength of it. THAT CLAIM WAS WRONG and it had been
				# shaping the baker since 13:36. A whole-frame count of pixels meeting R>0.75, G 0.55-0.92,
				# B<0.55, R-B>0.25 finds 379 to 508 per reference frame (0.055 to 0.073 per cent) at mean
				# RGB (0.84 0.61 0.43) - a saturated warm yellow - and the flowers in the 1:1 frames show
				# those centres plainly. Ours carried ONE pixel. Whatever the per-blossom instrument sampled,
				# it was not the centres. The centre now carries a yellow on the warm variants (see the
				# centre disk below, which is where the colour actually lands) and stays neutral on the cool
				# one, so the field keeps its white dominance.
				var spoke := absf(sin(th * [7.0, 6.0, 9.0, 8.0][variant]))
				if r < 0.24:
					var st := smoothstep(0.24, 0.08, r) * (0.55 + 0.45 * spoke)
					# YELLOW CENTRE RESTORED (Dec 12 16:55). The comment above paled this to (0.96,0.90,0.72) on the
					# strength of a per-blossom instrument that reported "NO yellow core at all on ten of twelve".
					# A whole-frame count disagrees: the reference carries 379 to 508 px per frame meeting
					# R>0.75, G 0.55-0.92, B<0.55, R-B>0.25 - 0.055 to 0.073 per cent of the frame - at mean RGB
					# (0.84 0.61 0.43), a saturated warm yellow. Ours carried ONE pixel. The eye agrees with the
					# count: the reference's flowers have visible yellow centres. So the earlier instrument was
					# sampling something other than the centres it claimed to sample, and its conclusion had been
					# spent in the code, exactly like the 0.156 dim.
					c = c.lerp(Color(0.86, 0.58, 0.30), st * 0.85)
				# STAMEN DOTS: discrete, on a ring at r 0.20, sized to survive mipmapping. The spokes
				# alone read as a soft glow; the reference has dots you could count.
				var dotn: float = [7.0, 6.0, 9.0, 8.0][variant]
				var dth: float = fposmod(th + TAU / (2.0 * dotn), TAU / dotn) - TAU / (2.0 * dotn)
				# WIDER, SOFTER PATCH (Dec 12 13:38): the reference's yellow, where it appears at all, is a
				# WASH rather than a dot - 7 and 16 per cent of the half-radius disc on the two blossoms of
				# twelve that have one, at peak yellowness +29 and +32. Ours was a dot covering 2 per cent.
				# Widened so the falloff does the work, with the peak left where it already matched.
				var dot: float = exp(-pow((dth * 0.20) / 0.028, 2.0) - pow((r - 0.20) / 0.055, 2.0))
				if dot > 0.12: c = c.lerp(Color(0.90, 0.68, 0.42), clampf(dot, 0.0, 1.0) * 0.34)
				# WARM WASH AT 0.6 OF THE RADIUS (Dec 12 13:40): the reference puts its warmth at 0.47 to
				# 0.60 of the blossom radius on eleven of twelve blossoms, not at the centre, and only on
				# some blossoms - its peak yellowness runs -46.5 to +32.5 across twelve. So the wash is
				# PER VARIANT rather than uniform: a third of the blossoms near-neutral, a third faint, a
				# third carrying it. Widening the SPREAD is the target, not raising the mean, and the dot
				# above was cut back at the same time because it was the wrong anchor.
				# BUT RARE, AND PALER (Dec 12 13:42): the per-blossom numbers matched the reference while the
				# FIELD got worse - a third of every blossom carried the warm variant, so the whole canopy
				# read yellow-cream and lost the white-dominance established earlier. A per-blossom statistic
				# cannot see how MANY blossoms carry a trait; that is a field property, and the reference
				# has it on about two blossoms in twelve. So the variant is now rare (see the variant pick
				# in the blossom builder) and the wash is paler and less olive.
				# SPREAD WIDENED ON THE NEUTRAL SIDE (Dec 12 13:45): the reference spans -46.5 to +32.5 across
				# twelve blossoms and ours spanned -9.5 to +22.5, so our distribution is too narrow and the
				# reference's extreme is COOL, not warm. A fourth variant carries a cool wash, which widens
				# the low end without putting warmth on any more blossoms and pulls the FIELD back from the
				# warm edge of the reference's range toward its middle.
				# NAMED FOR WHAT IT CONTROLS (Dec 13 03:1x). This was called warm_amt, which promised an
				# ordering it does not have: measured on the rendered solo frames at the same seed and scale,
				# the yellow-centre count runs 1 px on variant 0 (-1.00), 1 px on variant 1 (0.00), 87 px on
				# variant 2 (+0.45) and 67 px on variant 3 (+1.00) - so +0.45 gives MORE yellow than +1.00.
				# The name now says what the number is: the WEIGHT OF THE WASH LERP at r 0.60, signed, with
				# the sign choosing between a cool wash and a warm one. It is not a measure of yellowness and
				# must not be used as one. The measured per-variant yellow is the authority, and the fact that
				# it is not monotone in this number is recorded rather than explained.
				var wash_amt: float = [-1.0, 0.0, 0.45, 1.0][variant]
				var wash: float = exp(-pow((r - 0.60) / 0.18, 2.0))
				if nowash:
					pass
				elif wash_amt < 0.0:
					c = c.lerp(Color(0.93, 0.94, 1.0), wash * (-wash_amt) * 0.90)
				else:
					c = c.lerp(Color(0.97, 0.89, 0.66), wash * wash_amt * 0.45)
				# CENTRE DISK DESATURATED (Dec 12 13:41): with the dot cut back, the blossom's yellowest
				# point was still landing at 0.07-0.09 of the radius on two of four blossoms - and the
				# culprit was this disk, a saturated pink at (0.95,0.66,0.70) whose yellowness is +27,
				# above the measuring threshold and sitting dead centre. The reference's centre is
				# essentially neutral (its yellowest point is at 0.47-0.60 of the radius on eleven of
				# twelve blossoms), so the disk goes pale.
				# THE CENTRE DISK WAS OVERWRITING EVERYTHING ABOVE IT (Dec 12 16:58). The stamens, the dots and the
				# restored yellow lerp all write c at r < 0.24, and then this line replaced the whole pixel with a
				# pale pink at r < 0.11 - so no yellow centre could survive on any blossom, which is why three
				# different lerp strengths all rendered identically at 1 yellow px. The warm variants now carry a
				# yellow disk and the cool variant keeps the neutral one, so the FIELD keeps its white dominance
				# and the warm blossoms get the centre the reference's flowers have.
				if r < 0.17:
					c = Color(0.96, 0.82, 0.84, a) if wash_amt <= 0.0 else Color(0.89, 0.67, 0.42, a)
				# PETAL BODY MODULATION (Dec 13 04:2x). The a5 decomposition says our five-fold energy sits in the
				# BOUNDARY NOTCH (peak 0.090 to 0.183 at r/R 1.00) while both reference blossoms peak INSIDE at
				# 0.80 to 0.90 and fall at the rim, and in the band 0.70 to 0.80 the reference runs 0.038 to 0.113
				# against our 0.006 to 0.071. So the content has to move inward, not get deeper: a value gradient
				# inside each petal, brightest on its own centre line and darker toward its lateral edges, in a
				# band that is ZERO at the rim so the notch depth and the rim a5 cannot move with it.
				# TAPERED TO ZERO BY 0.90 (Dec 13 04:4x, ordered). The first version faded out over 0.86 to 0.99, so
				# the 0.90 annulus still carried 0.78 of the modulation and rose 0.015 to 0.018 when it was added -
				# a movement I had not predicted, in the band I was measuring. The band being modulated and the band
				# being measured have to be the same band.
				# THE BAND IS IN TEXTURE UNITS AND THE MEASUREMENT IS NOT (Dec 13 04:5x, the second attempt at this
				# boundary). The a5 annuli are fractions of the MEASURED MEDIAN RADIUS, and that median is 0.79 of a
				# texture unit, so annulus 0.90 is texture radius 0.71 - not 0.90. The first taper ended at 0.90 in
				# texture units, which still covered every measured annulus, which is why the 0.90 annulus kept its
				# 0.015 rise after a fix that was supposed to remove it. This one ends at texture 0.71, i.e. at
				# measured annulus 0.90, so the band modulated and the band measured are finally the same band.
				# MAPPED TO THE ANNULI THE REFERENCE ACTUALLY PEAKS AT. measured annulus f is texture radius 0.79f,
				# so the reference's 0.70 to 0.80 band is texture 0.553 to 0.632. This band covers exactly that and
				# tapers to nothing by texture 0.71 (measured 0.90) and by texture 0.50 (measured 0.63), which is
				# where the reference is quiet - 0.005 and 0.035 at its 0.60 annulus.
				# PLACED BY EMPIRICAL ANCHORS, after two attempts at deriving the mapping went wrong (Dec 13 05:0x).
				# The a5 annuli are fractions of the MEASURED MEDIAN RADIUS; the bake's r is in texture units where the
				# petal tip is 0.95 and the measured tip radius is Rmax. So the conversion is not 0.79 as I first
				# assumed - it is Rmax/0.95 per texture unit, about 0.888 - and both earlier bands landed inside the
				# measured 0.60 annulus, which lifted it to 0.049-0.053 against the reference's 0.005 to 0.035. The
				# band is now placed so that the annuli which MUST NOT MOVE (0.60, 0.90, 1.00) are outside it and the
				# annuli that must lift (0.70, 0.80) are inside it, checked on the next bake rather than argued.
				var band: float = smoothstep(0.56, 0.62, r) * (1.0 - smoothstep(0.70, 0.74, r))
				var latn: float = clampf(absf(lat) / maxf(half_w, 0.001), 0.0, 1.0)
				c = c * (1.0 - 0.16 * band * latn * latn)
				c.r *= 0.93 + 0.07 * (1.0 - r)
				# TRANSLUCENCY: a petal in water is a thin membrane, not a sticker. The centre stays
				# solid so the stamens hold; the petal body goes to 0.84 alpha so a dark fish behind
				# tints it rather than disappearing behind it.
				# TRANSLUCENCY at the RIM, where a petal is thinnest: the background and a fish behind it
				# tint the blossom instead of being hidden by it
				# PETAL OPACITY (Dec 12 10:22): measured, not guessed. The reference's outer petal reads
				# rgb 248,246,255 against a background of 186,195,237 - the petal sits 62 levels above
				# the water and is essentially white. Ours read 220,227,250 against 185,193,222: 35
				# levels up, and GREEN ABOVE RED, which is the water's cast showing through. Solving
				# 250a + 185(1-a) = 248 gives a = 0.97, so the membrane was far too thin: the reference's
				# blossoms are near-opaque, including where they cross the dark fish in f041-f050.
				# DEAD CODE FOUND AND FIXED (Dec 12 10:23): this line multiplied `a` AFTER the colour
				# had already been built with the old `a` at line 256, and the pixel written is `c`.
				# So the rim translucency NEVER reached the flower texture - every description of a
				# translucent flower rim in this lane has been describing something that was not
				# applied, on flowers; the single-petal sprites do set c.a and were unaffected.
				# The measurement says near-opaque is correct anyway (petal 248 against water 186),
				# so the term now writes to c.a with the solved value instead of a dead 0.84.
				c.a = a * lerpf(1.0, 0.97, smoothstep(0.50, 0.95, r))
				# SEAM FILL TRIED AND REVERTED (Dec 12 10:31): filling the gaps with a shadow pink
				# painted dark radial spokes - the umbrella failure again - and the blue-grey dashes
				# survived it (918 against 1110). TIP NOTCH NARROWED AND ALSO REVERTED: the dashes
				# survived that too, and the count rose to 1206. Both changes are out. The dashes do
				# not live in the flower's geometry or its shading.
				# NEUTRAL SURROUND (Dec 12 10:27): the pixels outside the petal keep whatever RGB the
				# formula left there, and `c.r *= 0.93 + 0.07*(1-r)` leaves them GREEN ABOVE RED by
				# 0.04. Bilinear filtering and the mip chain blend that surround into the visible edge,
				# which drags every petal rim toward green - the halo the cyan map shows around every
				# blossom. A fully transparent pixel must carry the petal's own colour, not a tinted one.
				if c.a < 0.004: c = Color(1.0, 0.97, 0.99, 0.0)
			else:
				# a PETAL, not an ellipse: tapered, curved, notched at the tip, with a darker rim and a
				# warmer base. A flat ellipse reads as a placeholder whatever you do to its bound.
				var t := clampf((py + 1.0) * 0.5, 0.0, 1.0)
				var bend := 0.22 * (t - 0.5) * (t - 0.5) - 0.055
				var u := px - bend
				var half_w := 0.52 * pow(sin(PI * clampf(t, 0.0, 1.0)), 0.65)
				var notch := 0.16 * exp(-pow(u / 0.13, 2.0)) * smoothstep(0.80, 1.0, t)
				var inside := half_w - absf(u) - notch
				a = clampf(inside * 26.0, 0.0, 1.0)
				var rim := clampf(inside * 9.0, 0.0, 1.0)
				var base := Color(0.95, 0.70, 0.80)
				var tip := Color(0.98, 0.88, 0.95)
				c = base.lerp(tip, smoothstep(0.0, 0.85, t))
				c = c.lerp(Color(0.86, 0.62, 0.76), (1.0 - rim) * 0.55)
				c.a = a
				if c.a < 0.004: c = Color(1.0, 0.88, 0.95, 0.0)
			img.set_pixel(x, y, c)
	if soft:
		# A 1/3 down-and-up blur is invisible once the texture is mipmapped and drawn at forty-odd
		# pixels: measured against a crisp control it moved 375 pixels of a 412x915 frame by more
		# than 4/255, about one pixel per blossom, and the overlap-gated version rendered BIT
		# IDENTICAL to the crisp one. The blur has to survive the mip chain, so it is coarse.
		# CYAN FIX (Dec 12 10:24): blurring the whole RGBA lowers ALPHA at the petal edge, because
		# the surround is transparent, and the water then shows through the petal - which is the
		# measured cyan (our outer petal 220,227,250 against water 185,193,222, green above red;
		# the reference's 248,246,255 against 186,195,237). So the blur is applied to the colour and
		# the CRISP alpha is put back: the petal keeps its opacity and the distance blur still reads.
		var w := img.get_width(); var h := img.get_height()
		var a0 := img.duplicate()
		for k in 2:
			img.resize(maxi(w / 6, 1), maxi(h / 6, 1), Image.INTERPOLATE_BILINEAR)
			img.resize(w, h, Image.INTERPOLATE_BILINEAR)
		for yy in h:
			for xx in w:
				var cc := img.get_pixel(xx, yy)
				cc.a = a0.get_pixel(xx, yy).a
				img.set_pixel(xx, yy, cc)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)

func _build_water():
	var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(3.0, 4.52); q.mesh = qm; water_quad = qm
	water_mat = ShaderMaterial.new(); water_mat.shader = load("res://water.gdshader"); q.material_override = water_mat
	q.position = Vector3(0, 0, BACK_Z); add_child(q)
	if OS.get_environment("FT_NOWATER") != "": q.visible = false   # TEST A: hide the water body itself

func _world_dims():
	hh = CAMZ * tan(deg_to_rad(FOV / 2.0))
	var vs := get_viewport().get_visible_rect().size
	hw = hh * vs.x / vs.y
	UU = minf(hw, hh) * 2.0

func _set_mode(i: int):
	mode = i; var m: Dictionary = MODES[i]
	_world_dims()
	var WLK := 1.10   # ARM: WLIFT10_MARKER water-only lift trimmed
	water_mat.set_shader_parameter("uTop", Vector3(m["top"].r, m["top"].g, m["top"].b)*WLK); water_mat.set_shader_parameter("uBot", Vector3(m["bot"].r, m["bot"].g, m["bot"].b)*WLK)
	water_mat.set_shader_parameter("uRays", m["rays"]); water_mat.set_shader_parameter("uSurf", m["surf"]); water_mat.set_shader_parameter("uDark", m["dark"])
	post_mat.set_shader_parameter("uBg", Vector3(m["top"].r, m["top"].g, m["top"].b))
	post_mat.set_shader_parameter("uWaterGrade", float(OS.get_environment("FT_WGRADE")) if OS.get_environment("FT_WGRADE") != "" else 1.0)
	bowl_r = 0.46 * UU
	post_mat.set_shader_parameter("uBowl", (bowl_r / (2.0 * hh)) if m.get("bowl", false) else 0.0)
	post_mat.set_shader_parameter("uNet", 0.25 if float(m["dark"]) > 0.5 else 1.0); post_mat.set_shader_parameter("uGlass", m.get("glass", 0.0)); post_mat.set_shader_parameter("uSurf", m["surf"])
	post_mat.set_shader_parameter("uCA", 0.0012 if m.get("bowl", false) else 0.002)
	for k in fishes.size():
		var f: Fish = fishes[k]
		f.on = m["fish"].has(k); f.node.visible = f.on
		f.sc = m["fs"] / 0.15 * FISH_SCALE
		# THE FISH'S SHARE OF THE FRAME (Dec 13 12:4x). Measured, the reference's fish occupy 0.0753 of its frame's area and
		# ours 0.0355 - half. FT_SIZE multiplies the scale; the area share moves as its square.
		var szf := float(OS.get_environment("FT_SIZE"))
		f.sc *= szf if szf > 0.0 else 1.38
		for mt in f.mats: mt.set_shader_parameter("uShim", m["shim"])
		if f.on:
			var b := _bounds(0.0)
			# each fish starts AT its depth station. Starting at z 0 and swimming back meant the
			# far fish spent the first half minute of every session in transit, which is longer
			# than the shot it has to be right in, and it is why the deepen alone did nothing.
			var zst: float = rng.randf_range(-0.3, 0.3)
			if not m.get("bowl", false):
				# the reference's MOOR is the larger fish (0.314 of frame width in the 23 frames where
				# both are in shot, and wider in 21 of those 23), so the moor takes the near station
				# and the pearl the far one. This build had them the other way round.
				if k == 0: zst = NEAR_Z
				elif k == 1: zst = FAR_Z
			f.pos = Vector3(rng.randf_range(-0.6, 0.6) * b.x, rng.randf_range(b.y, b.z) * 0.6, zst); f.speed = 0.15; f.tt = 0.0; f.startle = 0.0
			# PALE FISH GIVEN ITS OWN STATION AND SCALE (Dec 14 01:5x). Measured in the shipped frame it held 5,640 px against the
			# moor's 28,414 and its largest visible piece was its caudal fan at the frame's LEFT EDGE, so the brief's "pale cream fish,
			# large and close" was unmet by placement rather than by absence. NEAR_Z is the station the moor uses; the pale fish goes
			# slightly in FRONT of it, because close is a depth statement and depth is what gives size, softness and separation at once.
			# SEPARATION IS THE COMPOSITION (Dec 14 02:1x). Measured at 14 per cent with the pale fish behind the moor, and an
			# occluded subject's share is a measurement of the occlusion. In the reference the two are SEPARATED - pale in the upper
			# third, moor in the lower left, neither covering the other - so both stations are set rather than only the pale one.
			# REGIONS, not stations: the moor keeps the lower left, the pale fish the upper third, and the two rectangles do not
			# overlap at any y, so neither can cover the other whatever the path does.
			if k == 0:
				f.pos = Vector3(-0.55, -1.35, NEAR_Z)
				f.region = Vector4(-0.55, -1.35, 0.45, 0.42)
				f.zhold = NEAR_Z
				f.tilt = 0.18
				f.sc *= SC_MOOR
			if k == 1:
				# THE STATION, AND WHY IT MOVED TWICE (Dec 14 04:0x). It was z = -0.3 for the depth lever, and at that station the
				# animal was bigger than the water column: its box top sat at y = 31 to 47 of 915 against a waterline at about 70,
				# so the fan crossed out of the water, and its envelope of 1.638 world units exceeded the frame's half-width of
				# 0.771, so the keep-inside guard collapsed its lateral freedom to a single point. A fin out of the water is not a
				# composition choice, so the station comes back to z = -2.6, which keeps a 1.1x gain over the moor and leaves the
				# frame wide enough to place the fish rather than pin it. The region is set from the FISH POINT, not the box: at
				# z = -2.6 the visible half-height is 2.643 world units, so y = 1.06 projects the body point to about 274 px of 915,
				# inside the upper third, and the half-extents hold it in a band where its box top stays under the surface.
				f.pos = Vector3(0.30, 1.06, -2.9)   # THE PEARL TAKES THE NEAR STATION (Dec 19); the moor stands back at -5.8
				# THE REGION IS SET FROM THE READ-BACK (Dec 14 04:2x). The clamp now holds the fish exactly at its boundary, and the
				# path pushes it to the region's lower-right corner, so the corner is what places the animal: with the old centre the
				# body point landed at y 312 against the 305 line and the box ran to x 261 with the fish pinned at 0.45. Centre 1.12
				# puts the lower edge at 0.94, about 298 px, and half-extent 0.15 in x puts the corner at 0.35, which keeps the box
				# off the right edge.
				f.region = Vector4(0.20, 1.12, 0.15, 0.18)
				f.zhold = -2.9
				f.ztilt = 0.25
				f.tilt = 0.62
				# THE x1.45 PALE LEVER IS GONE (Dec 19). It was added when this fish stood at -7.2 and had to read at that depth;
				# with the station forward at -2.9 it had nothing left to compensate for, and a 1.45 boost cancelled by a 0.297 factor
				# is two wrongs that multiply to a right answer. SC_PEARL states the scale once. FT_PALESC stays as the env lever that
				# measures the build with and without it.
				var psc := 1.0
				var pe := OS.get_environment("FT_PALESC")
				if pe != "": psc = float(pe)
				f.sc *= SC_PEARL * psc
			# THE STATION COMES FROM THE REGION, NOT FROM bb/hh (Dec 18). The pale's region is small because it was
			# tuned as a POSITION (a corner that put the animal in the upper third), so the band it derives is small
			# too: 0.09 world units, about 11 px at its depth. That is a property of the region, and widening it is a
			# composition change, so it is measured and reported rather than quietly widened here.
			if f.region.z > 0.0 and not m.get("bowl", false):
				f.station = Vector3(f.region.x, f.region.y, f.zhold)
				f.band = ST_BAND_K * minf(f.region.z, f.region.w)
	for p in pellets: p["n"].queue_free()
	pellets.clear()
	for b in blossoms: b["n"].queue_free()
	blossoms.clear()
	if m["blossoms"]:
		var head_r := 0.10
		# DENSITY. Measured with one detector on the reference's blossom frames (r-b > 0.08,
		# r > 0.55): blossom pixels cover 3.3 to 5.2 per cent of the frame, and the LARGEST single
		# connected mass covers 1.5 to 4.2 per cent, because the blossoms overlap each other.
		# The count was never the problem: they were spread at roughly even spacing, which is the
		# garland error rotated ninety degrees. Groups now overlap by construction.
		var cl: Array = []
		# PLACED IN SCREEN SPACE, not world space. A world y bound puts every blossom at a depth
		# dependent height: the visible half-height at z is hh * pz, so a back cluster at y = 0.8hh
		# lands only halfway up the frame and the whole population pools low. The reference is
		# top-heavy - 15.7 per cent of its blossom area in the top two bands against 2.2 in the bottom
		# two - so the cluster heights are drawn as fractions of the visible half-height and pushed
		# toward the top: dense in the upper third, thinning through the middle, a scatter at the floor.
		# FOUR STRATA, EXPLICIT COUNTS. Copying a 4:3 reference band for band into a 9:19.5 frame
		# puts its near-empty middle over a third of this tank: the shape has to be stretched down,
		# not repeated. So the top keeps the four groups that were carrying the frame, and the middle,
		# the fish line and the floor each get their own, with the right-hand fish-line group kept
		# sparse and loose on purpose - that stretch carries the depth and a cluster there would read
		# as another canopy.
		# ONE COUNT CONTROL FOR EVERY STRATUM (Dec 17 04:1x). The count was set in SIX places (nm = ... at 937, 940, 944, 947,
		# 953, 957) and a probe that changed one of them moved coverage 0.277 -> 0.287 - it was not an ablation. Every stratum now
		# multiplies its own shape by this one scalar, so FT_CCOUNT=0.5 halves the canopy and the strata keep their proportions.
		# This is a correctness fix: the knob must be one number before any density result is quotable.
		var cscale := float(OS.get_environment("FT_CCOUNT")) if OS.get_environment("FT_CCOUNT") != "" else 1.0
		var ncl := 20
		for ci in ncl:
			var fx: float
			var fy: float
			var nm: int
			var sw: float
			var zlo: float = -2.3
			var zhi: float = -0.7
			if ci < 7:
				# RAGGED CANOPY EDGE (Dec 12 14:00): at fy 0.34..0.80 across all seven top groups the canopy's
				# lower boundary came out as one straight-ish line and the top band read as a SHEET - its largest
				# connected mass was 26,180 px, 74.9 per cent of that band's bright pixels. Two of the seven now
				# hang lower and the rest sit higher, so the edge is ragged and the mass breaks up.
				# SECOND PASS (Dec 12 14:01): the first attempt made it WORSE - the top band's largest
				# connected mass went from 74.9 to 92.2 per cent, because hanging two clusters lower
				# CONNECTED the canopy instead of breaking it, and the counts went up rather than down.
				# A connected mass is broken by GAPS, not by ragged edges, so the seven groups are now
				# spread into distinct horizontal slots with jitter, and each is smaller.
				# TEN SLOTS TRIED AND REVERTED (Dec 12 14:06): ten smaller slots restored the upper band's
				# coverage to 31.7 per cent but the largest connected mass went straight back to 91.7, because
				# the extra slots fill the gaps that were doing the breaking. Coverage and connectivity are
				# the same knob: the seven-slot version below is the one that satisfies the mass target.
				fy = rng.randf_range(0.20, 0.82)
				fx = -0.80 + 1.60 * (float(ci) / 6.0) + rng.randf_range(-0.10, 0.10)
				nm = int(round(float(8 + int(rng.randf() * 6.0)) * cscale)); sw = rng.randf_range(0.05, 0.10)
			elif ci < 10:
				fy = rng.randf_range(0.02, 0.38); fx = rng.randf_range(-0.80, 0.80)
				nm = int(round(float(6 + int(rng.randf() * 2.0)) * cscale)); sw = rng.randf_range(0.06, 0.13)
			elif ci < 14:
				fy = rng.randf_range(-0.08, -0.34)
				if (ci % 2) == 0:
					fx = -rng.randf_range(0.30, 0.78); nm = int(round(float(20 + int(rng.randf() * 6.0)) * cscale)); sw = rng.randf_range(0.06, 0.12)
				else:
					# sparse and loose: two or three blossoms strung out, not a group
					fx = rng.randf_range(0.34, 0.78); nm = int(round(float(8 + int(rng.randf() * 4.0)) * cscale)); sw = rng.randf_range(0.20, 0.32)
			elif ci < 16:
				# EXTENDED DOWNWARD (Dec 12 14:00): the bottom third carried 5.5 per cent bright coverage
				# against 27.8 in the top, so the fall had no source. These two groups reach further down and
				# sit closer to the camera, which is what makes them read at 1:1 rather than dissolving.
				fy = rng.randf_range(-0.34, -0.66); fx = rng.randf_range(-0.72, 0.72)
				nm = int(round(float(26 + int(rng.randf() * 9.0)) * cscale)); sw = rng.randf_range(0.06, 0.14)
				zlo = -1.95; zhi = -0.45
			else:
				fy = rng.randf_range(-0.62, -0.88); fx = rng.randf_range(-0.72, 0.72)
				nm = int(round(float(27 + int(rng.randf() * 10.0)) * cscale)); sw = rng.randf_range(0.06, 0.13)
				zlo = -1.95; zhi = -0.45
			cl.append({"fx": fx,
				"fy": fy,
				"z": -7.153 + 1.4516 * rng.randf_range(zlo, zhi),
				"s": sw * hw,
				"n": nm,
				"front": (ci % 3) == 2,
				"ang": rng.randf() * PI, "sq": rng.randf_range(0.35, 0.9),
				"petal_every": 4 + int(rng.randf() * 3.0)})
		for ci in cl.size():
			var c: Dictionary = cl[ci]
			for k in int(c["n"]):
				var front: bool = c["front"]
				# THE FIELD LIVES BEHIND BOTH FISH. The reference draws the fish in front of every
				# blossom, so the field moved from z -2.65..0.45 to -11.0..-6.5 and the backdrop from
				# -6 to -12; the fish did not move. The jitter is in the OLD units and is mapped with
				# the same transform so the field's internal depth variation survives.
				# DOUBLE TRANSFORM FOUND (Dec 12 14:15): c["z"] is ALREADY in world units - it was mapped
				# when the cluster was built - and this line mapped it a second time, so the whole field
				# landed at z -22 to -19 while the depth cue is calibrated for -11 to -6.5. Every blossom
				# therefore evaluated near = 0: the cue was present and saturated, the far alpha and the
				# blurred texture applied to almost the whole field, and that is why it reads flat. The
				# stored z is used directly now, and the group's size compensation is taken against the
				# cluster's own depth, which leaves apparent size unchanged.
				var zold: float = rng.randf_range(-0.35, 0.35)
				var z: float = (-6.5 + zold) if front else float(c["z"]) + zold
				# the group's own spread is in world units too, so it scales by the same depth ratio;
				# without this the clusters collapse into tight clumps at the new depth and the field
				# reads sparse even though every blossom is the right apparent size
				# APPARENT SIZE HELD AT THE PREVIOUS BUILD'S, derived rather than guessed: the old build's
				# rsc0 was (CAMZ - z_old)/(CAMZ - zc_old) with z_old about -21.5 and zc_old about -2.24,
				# i.e. 4.54, at a camera distance of 24.7, so its apparent radius was 0.184 of nominal.
				# Reproducing that against the CORRECTED z means scaling the quad with the distance.
				var rsc0: float = 0.235 * (CAMZ - z)
				var is_flower: bool = (k % int(c["petal_every"])) != 0
				var mi := MeshInstance3D.new(); var qm := QuadMesh.new(); mi.mesh = qm
				# focus cue by depth: the far blossoms use the blurred texture and a cooler, fainter
				# tint, so the tank reads as deep rather than as one sheet of decals
				var near: float = clampf(inverse_lerp(-11.0, -6.5, z), 0.0, 1.0)
				# WARM VARIANT MADE RARE (Dec 12 13:42): equal thirds put the warm wash on a third of every
				# blossom and the canopy went yellow-cream. The reference carries it on about two blossoms
				# in twelve, so the pick is weighted rather than uniform.
				var fpick: float = rng.randf()
				var fi: int = 0 if fpick < 0.12 else (1 if fpick < 0.67 else (2 if fpick < 0.87 else 3))
				var tex_c: ImageTexture = flower_tex[fi] if is_flower else petal_tex
				var tex_s: ImageTexture = flower_soft[fi] if is_flower else petal_soft
				# FAR BLOSSOMS are blurred because distance blurs them, which is a lens cue and is kept.
				# The NEAR field is not blurred by distance: the occlusion cue belongs to a blossom that
				# is actually in front of a fish, and it is switched per frame in _update_blossoms.
				var far: bool = near < 0.45
				var tex: ImageTexture = tex_s if far else tex_c
				var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.albedo_texture = tex
				# HUE, not count. Measured with a no-blossom control render, the build's blossoms came out at
				# mean rgb 0.83,0.80,0.89 - COOLER than the water, so they were invisible despite covering
				# more of the frame than the reference's do. The reference's blossoms measure 0.85,0.68,0.67,
				# i.e. warm by +0.175 against a lavender water. The albedo below is scaled per channel from
				# that measurement, and the far alpha floor is up because 0.42 let the water through.
				# DEPTH CUE DEEPENED (Dec 12 14:19): the cue existed but was too shallow to see - measured on the
				# blossoms' own pixels, near and far read 0.843 and 0.853 luminance, i.e. a ratio of 0.99, because
				# the far alpha floor of 0.85 over water only moved the composite by about two per cent. Far is now
				# dimmer in albedo AND more transparent, which is what water between the camera and the blossom
				# actually does, and the soft texture starts at 0.45 of the depth range instead of 0.35.
				# ABSORPTION TRIED AND REVERTED (Dec 12 14:28): far albedo 0.80/0.82 at alpha 0.62 is the physically
				# right shape for water absorption, and it did not earn its place. On the isolated-blossom instrument
				# it moved the far group's p90 by 0.007, inside the error; and it pushed the field colour out of the
				# reference's range on the neutral side (R-B -1.8, -0.5, -0.0 against -3.6 to -9.9) because the dimmed
				# far blossoms dropped below the brightness mask and left the near ones carrying the measurement.
				# A change that cannot be shown to work and costs a settled property is not kept.
				mt.albedo_color = Color(lerpf(0.86, 1.0, near), lerpf(0.88, 1.0, near), lerpf(1.0, 1.0, near), lerpf(0.72, 0.97, near))
				mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mt.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; mt.cull_mode = BaseMaterial3D.CULL_DISABLED; mt.render_priority = 50   # must stay BELOW the fish body 60 (see _make_model_fish): the canopy is behind the fish in z but draws last, which is what painted blossoms over the moor
				mi.material_override = mt; add_child(mi)
				mi.visible = OS.get_environment("FT_NOBLOSSOM") == ""   # SHIPPING-CONFIG: the MAP BUILD hide is now opt-in
				# size from the reference, not from a cap: a blossom is roughly a fifth of the frame
				# width, far larger than the old half-head cap allowed
				# the reference's blossoms measure 0.07 to 0.13 of frame width, so the quad is half the
				# old size and there are four times as many: same area, a clump instead of confetti.
				# The spread within a group is what gives the field depth - one size reads flat.
				# SIZE FOLLOWS THE BAND, AND ONLY THE BAND. Measured on one hue mask applied to both
				# images with the pale fish excluded (it counts as a blossom otherwise - a 0.26-wide run
				# at y=440 on the reference is the fish's body, which is what made the reference look like
				# a 2.6x fall). p90 run width per band, median of three times:
				#   reference 0.042 / 0.032 / 0.027 = 1.56x
				#   band only 0.044 / 0.046 / 0.032 = 1.38x
				#   band + pz^0.6 0.049 / 0.056 / 0.027 = 1.82x, and the MIDDLE became the largest
				#   band squared + depth 0.051 / 0.051 / 0.019 = 2.62x, floor far under the reference
				# A depth term moves the one band that already differs further from the reference, so it
				# is eliminated rather than re-tuned. Top and floor match within noise; the middle differs
				# and the reference's middle is itself the unstable band.
				var sby: float = clampf((float(c["fy"]) + 0.85) / 1.7, 0.0, 1.0)
				# SCALE ARM (Dec 12 10:05): the run-width instrument fragmented detailed blossoms and read
				# them as SMALL, so the band lerp's upper end was tuned against a broken statistic. Component
				# widths say the reference is 0.081 at the top, 0.065 middle, 0.030 floor against ours
				# 0.044 / 0.053 / 0.031 - so the canopy is 1.8x too small. Convex lerp to hit all three.
				# THE BLOSSOM SIZE SPREAD (Dec 14 22:5x). Measured with tools/blossoms.py on the shipped frame and two reference
				# frames of the same setup: our blossom radii span 6.0 px from p10 to p90 against the reference's 22.7 and 21.2 - our
				# population is four times more uniform in apparent size, which is what makes the canopy read as one repeated sprite
				# rather than a field at many depths. The per-blossom multiplier was a flat +-30 per cent; FT_BSPREAD replaces it with a
				# LOG-UNIFORM draw of half-width bspread, so the spread is set by construction and stated rather than tuned. Unset keeps
				# the original draw EXACTLY - one rng draw either way - so the shipped frame is bit-identical and the guard must MATCH.
				# DEFAULT NOW 1.5 (Dec 14 23:5x). The shipped draw was a flat +-30 per cent, which spans 6.8 px from p10 to p90 per blossom at matched width
				# against the reference's 16.1 (mean of five frames of the blossom tank, per-blossom after splitting merged blobs - see tools/blossoms.py). 1.5 is
				# the SMALLEST setting that reaches the reference on the merge-free measure: pooled lobe span 13.5, 95 per cent CI 10.7 to 16.4, against the
				# reference's 16.1, 13.2 to 18.9. 2.0 is not distinguishable from it on the span (15.0, 10.6 to 19.4) but costs 40 per cent more mutual overlap
				# between drawn blossoms at an identical drawn count - 3,227 touching pairs against 2,296 at seed 12 - and its seed spread is 2.4 times wider
				# (sd 2.8 against 1.2). FT_BSPREAD=0 returns the flat draw EXACTLY, one rng draw either way, so the frame before this change is still
				# reproducible and the guard hash it was recorded with still names it.
				var bspread := float(OS.get_environment("FT_BSPREAD")) if OS.get_environment("FT_BSPREAD") != "" else 0.8   # CANOPY VARIATION: 0.8, not the Dec 14 arm value of 1.5 - 1.5 was chosen on a merge-free SPAN statistic and it puts flowers up to 4.5x the base into the frame, which reads as a wall. The default had been 0.0 (identical flowers, reads as texture)
				var size_f: float = rng.randf_range(0.70, 1.30)
				if bspread > 0.0:
					size_f = exp(rng.randf_range(-bspread, bspread))
				# UPPER TAIL CAPPED: a log-uniform draw is unbounded above and the band lerp multiplies it by up to 2.10
				# again, so a handful of flowers came out six times the median and filled the frame (LANE-RECORD Dec 17 03:3x).
				# 2.0 keeps the variation and removes the wall.
				size_f = minf(size_f, 2.0)
				var r := size_f * head_r * (0.55 if OS.get_environment("FT_BSCALE_NEW") != "" else 1.8)   # CANOPY SIZE: 1.8x is the lower end of the factor the world-space ratio implies (0.117 measured against a 0.21-0.40 target); 0.55 was the 12 Dec halving * lerpf(0.40, 2.10, pow(sby, 1.6)) * (1.0 if is_flower else 0.62)   # PROBE: 0.55 is the 12 Dec halving; FT_BSCALE_OLD restores it
				# apparent size is proportional to 1/(CAMZ - z), so the radius is scaled by the depth
				# ratio to keep every blossom the size it was before the field moved
				# PER CLUSTER, not per blossom. Reading the factor from the blossom's own z stretched
				# the field's size distribution by 46 per cent (2.4x at the near edge of the new range,
				# 3.5x at the far edge) and the frame read as confetti: the density did not change, the
				# grain did. Within a cluster the relative sizes now stay exactly as they were, and the
				# compensation still holds because a cluster's depth is what sets its apparent size.
				r *= rsc0 * FIELD_SCALE
				# ORIENTATION ARM (Dec 12 10:09): the reference shows blossoms at many angles, some
				# nearly edge-on. The old bound was +-0.52 rad on both axes, which reads frontal. A
				# fifth of blossoms now go to +-0.90 rad; the rest keep the old bound, because below
				# about 0.55 of apparent width a pale quad reads as a bright scratch and that is the
				# failure this bound was set against.
				# TILT REVERTED (Dec 12 10:10): with the petals still narrow spikes, a +-0.90 rad tilt
				# compresses them into slivers - the arm made the field worse, so the wide tilt waits
				# until the petal shape is fixed. The rng draw stays so the sequence is unchanged.
				var _twide: bool = rng.randf() < 0.20
				var tmax: float = 0.52
				var surf: bool = rng.randf() < 0.02 and is_flower
				# every blossom used to face the camera square on, which is why they read as one decal
				# repeated. Each has its own resting orientation on both axes and its own warm/cool tint.
				# RANGE NARROWED (Dec 12 10:28, pass 2): once green was out of the axis, the old
				# 0.88..1.12 range swung red against blue by 12 per cent each way, so low-tint blossoms
				# went BLUE-VIOLET and high-tint ones went PEACH. The reference's blossoms do not vary
				# that far in hue. Half the range, which keeps the variety and removes the swing.
				var tint: float = rng.randf_range(0.95, 1.05)
				# CYAN, THE ACTUAL CAUSE (Dec 12 10:25). The per-blossom variety tint multiplied RED by
				# `tint` and GREEN by (1 - (tint-1)*0.6). For tint below 1 that RAISES green while lowering
				# red: at the low end of the 0.88..1.12 range the albedo becomes 0.81, 1.01, 1.0, i.e.
				# GREEN DOMINANT, which on a near-white texture is a mint petal. Predicted G-R of +0.198,
				# about 50 levels of 255, against a measured maximum of 49 in the frame. The axis is now
				# red against blue - warm to cool - with green untouched, so the variety survives and no
				# blossom can go green. Two controls ruled out the earlier suspects: forcing the crisp
				# texture instead of the blurred one moved the sampled pixel by 1 level, and forcing the
				# material alpha to 1.0 moved it by 3.
				mt.albedo_color = Color(mt.albedo_color.r * tint, mt.albedo_color.g, mt.albedo_color.b * (2.0 - tint), mt.albedo_color.a)
				# packed inside one blossom's own radius: offsets are gaussian about the group centre,
				# so most members sit on top of each other and only the tails reach the edge
				# an elongated group at its own angle: a circular spread of this many blossoms reads as a
				# vertical column once they start drifting, and the reference's groups lie along a diagonal
				var ga: float = float(c["ang"])
				# CLUSTER SPREAD (Dec 12 12:40): the blossoms were packed six to nine inside one blossom's
				# own radius - nearest neighbour 5.1 px for a 25 px blossom - so most of the count was
				# hidden behind the rest and the field read as stacked discs. The spacing-to-size ratio
				# was 0.60 against the reference's 1.70 to 2.40. Offsets are doubled, which is a
				# single-variable change: size and count untouched.
				var gx: float = clampf(rng.randfn(0.0, 1.0), -1.6, 1.6) * float(c["s"]) * 2.2 * rsc0
				var gy: float = clampf(rng.randfn(0.0, 1.0), -1.6, 1.6) * float(c["s"]) * 2.2 * float(c["sq"]) * rsc0
				var ox: float = gx * cos(ga) - gy * sin(ga)
				var oy: float = gx * sin(ga) + gy * cos(ga)
				var pzc: float = (CAMZ - z) / CAMZ
				var px0: float = float(c["fx"]) * hw * pzc + ox
				var py0: float = float(c["fy"]) * hh * pzc + oy
				# CAPTION BAND (Dec 12 12:44): the band was kept clear of the FISH and never of the
				# BLOSSOMS, because until the spread arm the canopy never reached it - a guard that was
				# never wrong, only unexercised, and the second population arrived later. The label sits
				# at 23.5 per cent from the top and runs to 23.5 per cent plus 74 px, which in these
				# screen-fraction units is fy 0.368 to 0.530. A blossom whose own radius reaches into
				# that band is pushed to the nearer side, so the canopy keeps its shape above and below
				# and the caption sits in open water the way the reference's captions do.
				var sy: float = py0 / (hh * pzc)
				var rb: float = r / (hh * pzc)
				if sy > 0.368 - rb and sy < 0.530 + rb:
					if (sy - (0.368 - rb)) < ((0.530 + rb) - sy):
						py0 = (0.368 - rb - 0.012) * hh * pzc
					else:
						py0 = (0.530 + rb + 0.012) * hh * pzc
				blossoms.append({"n": mi, "mat": mt, "tc": tex_c, "ts": tex_s, "far": far, "soft": far, "a0": mt.albedo_color.a, "c0": mt.albedo_color, "x": px0, "y": py0, "cx": px0, "cy": py0, "z": z, "vx": 0.0, "vy": 0.0, "r": r, "rot": rng.randf() * 6.3, "rv": rng.randf_range(-0.5, 0.5), "ph": rng.randf() * 9.0, "surf": surf, "petal": not is_flower, "var": (fi if is_flower else -1),
					"t0": rng.randf_range(-tmax, tmax), "t1": rng.randf_range(-tmax, tmax)})
				# RESTING TILT IS BOUNDED BY THE APPARENT WIDTH, not by taste: at +-0.52 rad plus the
				# +-0.20 rad sway the worst case is 0.72 rad off the view axis, so no blossom is squashed
				# below 0.55 of its width. Below that a pale quad reads as a bright scratch.
	# MERGE PREDICTOR (Dec 14 23:4x, asked for before the seed run). A wider size draw does not change how many blossoms are DRAWN, only how big they
	# are, so a falling detected count at high bspread cannot be the knob changing the population - it has to be blossoms touching and reading as one
	# blob. This prints the drawn count and, from the drawn list itself, how many pairs are close enough to merge, so the detector's lobe count can be
	# checked against a prediction made by construction instead of against itself. NO rng draw is taken here, so the shipped frame is unchanged and the
	# guard must still MATCH. Pairs are counted at three cutoffs because the merge boundary is not sharp: two masks touch at 1.00 of r1+r2 and are
	# certainly one blob by 0.70.
	if OS.get_environment("FT_BDUMP") != "":
		var nf := 0
		var npet := 0
		for b in blossoms:
			if bool(b["petal"]): npet += 1
			else: nf += 1
		var ks := [1.00, 0.85, 0.70]
		var pairs := [0, 0, 0]
		for bi in range(blossoms.size()):
			for bj in range(bi + 1, blossoms.size()):
				var dx: float = float(blossoms[bi]["x"]) - float(blossoms[bj]["x"])
				var dy: float = float(blossoms[bi]["y"]) - float(blossoms[bj]["y"])
				var d := sqrt(dx * dx + dy * dy)
				var rr: float = float(blossoms[bi]["r"]) + float(blossoms[bj]["r"])
				for bk in range(3):
					if d < float(ks[bk]) * rr: pairs[bk] += 1
		print("BDUMP drawn=", blossoms.size(), " flowers=", nf, " petals=", npet, " touching pairs at 1.00/0.85/0.70 of r1+r2: ", pairs[0], "/", pairs[1], "/", pairs[2])
	# SINGLE-BLOSSOM INSTRUMENT (Dec 12 18:10): one blossom, centred, motionless, at its FIELD SIZE, on the
	# flat water. The boundary is then the alpha edge of one object - nothing to isolate, no cluster to
	# contaminate, no asset to misread. This is a RENDER path, not a texture dump, because the first attempt
	# measured petal_tex and discovered it holds one petal rather than a flower.
	if OS.get_environment("FT_SOLOBLOSSOM") != "" and blossoms.size() > 0:
		# IT MUST BE A FLOWER, NOT A PETAL. The field builds both, and blossoms[0] turned out to be a
		# petal-type member: the render showed a tall soft ellipse 16 x 30 px with no lobes at all,
		# which is one petal, not a blossom. Measuring a silhouette from that is the same mistake the
		# FT_DUMPFLOWER texture made - the object was never a flower.
		# PINNED VARIANT (Dec 13 03:2x). The gate used to keep the FIRST flower-type blossom, which is an
		# arbitrary draw: the play-size pair happened to land on the cool variant and its neutral centre
		# then read as a field defect. A frame used as evidence must name the variant it photographed, so
		# FT_SOLOVAR pins it and the print below always states which one was kept.
		var wantvar: int = -1
		var vstr: String = OS.get_environment("FT_SOLOVAR")
		if vstr != "":
			wantvar = int(vstr)
		var keep: int = -1
		for bi in range(blossoms.size()):
			if bool(blossoms[bi]["petal"]): continue
			if wantvar >= 0 and int(blossoms[bi]["var"]) != wantvar: continue
			keep = bi; break
		if keep < 0 and wantvar >= 0:
			print("SOLOVAR ABORT: no flower-type blossom of variant ", wantvar, " in this field")
			for bi in range(blossoms.size()):
				if not bool(blossoms[bi]["petal"]):
					print("   available variant ", int(blossoms[bi]["var"]))
			keep = -1
			for bi in range(blossoms.size()):
				if not bool(blossoms[bi]["petal"]):
					keep = bi; break
		if keep < 0:
			print("SOLOBLOSSOM ABORT: no flower-type blossom in the field, only petals")
		else:
			for bi in range(blossoms.size()):
				if bi != keep: blossoms[bi]["n"].queue_free()
			var kb: Dictionary = blossoms[keep]
			blossoms = [kb]
			print("SOLOBLOSSOM kept index ", keep, " of ", blossoms.size(), " petal=", kb["petal"], " variant=", kb["var"], " pinned=", wantvar)
		var b0: Dictionary = blossoms[0]
		# PLACEMENT THROUGH THE FIELD'S OWN CONVERSION, not guessed world units. The field computes
		# px0 = fx * hw * pzc + ox, so a blossom asked for at screen-fraction fx, fy is placed by the
		# same expression with ox = oy = 0. There is then no second conversion to disagree with it.
		# THE SOLO BLOSSOM WAS A FAR ONE AND THAT INVALIDATED THE COLOUR COMPARISON. Its own z put it at
		# z about -21, which is outside the near range, so _update_blossoms gave it albedo (0.86, 0.88, 1.0)
		# at alpha 0.72 - the FAR tint, by design. Rendered = texture x albedo x alpha over water, and that
		# reproduces the measured (0.779, 0.688, 0.882) from the texture (1.0, 0.795, 0.910) exactly. So the
		# "0.15 too dark on every channel" gap against the reference was the far tint, not the flower. Placed
		# at z = -6.5 the blossom is a NEAR one: albedo (1,1,1), alpha 0.97, and the comparison is finally
		# like with like.
		# THE MATERIAL, not the z, is what carries the far tint: albedo_color and alpha are set once in the
		# build loop, so moving z afterwards changed nothing (the colour stayed bit-identical). The solo
		# gate now sets the NEAR values directly - albedo (1,1,1), alpha 0.97 - which is what a blossom in
		# the front of the tank actually renders with, and the only comparison that is like with like.
		b0["z"] = -6.5
		b0["a0"] = 0.97
		(b0["mat"] as StandardMaterial3D).albedo_color = Color(1.0, 1.0, 1.0, 0.97)
		var sfx: float = -0.30
		var sfy: float = 0.72
		var spz: float = (CAMZ - float(b0["z"])) / CAMZ
		b0["x"] = sfx * hw * spz; b0["y"] = sfy * hh * spz
		b0["cx"] = b0["x"]; b0["cy"] = b0["y"]
		b0["vx"] = 0.0; b0["vy"] = 0.0; b0["rot"] = 0.0; b0["rv"] = 0.0
		# FACING DERIVED FROM THE ORIENTATION-BEARING TERM. The petal fade sets
		# alpha = a0 * smoothstep(0.32, 0.58, nz), nz the z component of the quad normal, so a tilt
		# that drives nz to zero makes the petal invisible however bright it is. Rotation about X by
		# theta sends the normal (0,0,1) to (0, -sin theta, cos theta), so nz = |cos theta|: t0 = 0
		# gives nz = 1 and t0 = +-PI/2 gives nz = 0. The -PI/2 pitch was invisible by construction.
		b0["t0"] = 0.0; b0["t1"] = 0.0
		solo_dbg = true
		print("SOLOBLOSSOM fx=", sfx, " fy=", sfy, " world=(", b0["x"], ", ", b0["y"], ") r=", b0["r"], " n=", blossoms.size())
	for b in balls: b["n"].queue_free()
	balls.clear()
	for j in m["balls"]:
		var rr: float = [0.05, 0.08, 0.11, 0.16, 0.21][int(pow(rng.randf(), 1.3) * 5)] * UU * (1.15 if m["dark"] > 0.5 else 1.0) * (0.7 if m.get("bowl", false) else 1.0)
		# NO BLACK SPHERES (Dec 14 04:3x). 40 per cent of the balls were drawn near-black - uCol (0.08,0.08,0.12) - and an opaque
		# black sphere in a tank reads as an eye and nothing else. Main's ruling: remove them or restyle them as pale translucent
		# bubbles. They are pale now in every mode, which is also what the reference's bubbles look like: paler than the water,
		# soft-edged, never darker than the medium they sit in.
		var white: bool = true
		var z := rng.randf_range(-0.25, 0.3) * UU
		var lim: float = bowl_r * 0.7 if m.get("bowl", false) else hw * 0.7
		var mi := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(rr * 2, rr * 2); mi.mesh = qm
		var sm := ShaderMaterial.new(); sm.shader = ball_shader
		sm.set_shader_parameter("uCol", Vector3(0.96, 0.96, 1.0) if white else Vector3(0.08, 0.08, 0.12)); sm.set_shader_parameter("uWhite", 1.0 if white else 0.0)
		sm.render_priority = 2 if z > 0.02 * UU else -1
		mi.material_override = sm; add_child(mi)
		if OS.get_environment("FT_NOBALL") != "": mi.visible = false   # hide-candidate hook for the (217,267) artifact
		balls.append({"n": mi, "x": rng.randf_range(-lim, lim), "y": rng.randf_range(-hh * 0.7, hh * 0.7), "z": z, "vx": 0.0, "vy": 0.0, "r": rr})
	for s in specks: s["n"].visible = (m["dark"] > 0.5 or mode == 1) and OS.get_environment("FT_NOSPECK") == ""
	for k in dots.size(): dots[k].self_modulate = Color(1, 1, 1, 1.0 if k == mode else 0.45) if (m["dark"] > 0.5 or mode == 1) else Color(0.35, 0.35, 0.6, 1.0 if k == mode else 0.45)
	caps = m["caps"]; cap_i = 0
	if m["dark"] > 0.5:
		label.add_theme_color_override("font_color", Color(1, 1, 1, 0.95)); label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.5))
	else:
		# the reference's captions are white in every scene: RYUKIN in letter-spaced caps, the rest in
		# white italic. White it is; italic needs a font file the build does not ship, so the colour
		# is matched and the slant is not.
		label.add_theme_color_override("font_color", Color(1, 1, 1, 0.95)); label.add_theme_color_override("font_shadow_color", Color(0.25, 0.25, 0.45, 0.30))
	say(caps[0], 3.0)

func _load_meshes(path: String) -> Array:
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	var out := []
	for m in data:
		if not m.has("pos") or m.get("n", 1) == 0: continue
		var P := PackedFloat32Array(m["pos"])
		var verts := PackedVector3Array(); verts.resize(P.size() / 3)
		for k in verts.size(): verts[k] = Vector3(P[k * 3], P[k * 3 + 1], P[k * 3 + 2])
		var idxs := PackedInt32Array()
		var ia = m["idx"]; idxs.resize(ia.size())
		for k in ia.size(): idxs[k] = int(ia[k])
		var has_uv: bool = m.get("uv") != null
		var mesh: ArrayMesh
		if has_uv:
			var U = m["uv"]; var uvs := PackedVector2Array(); uvs.resize(verts.size())
			for k in verts.size(): uvs[k] = Vector2(U[k * 2], U[k * 2 + 1])
			var arr := []; arr.resize(Mesh.ARRAY_MAX)
			arr[Mesh.ARRAY_VERTEX] = verts; arr[Mesh.ARRAY_TEX_UV] = uvs; arr[Mesh.ARRAY_INDEX] = idxs
			mesh = ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		else:
			var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
			for v in verts: st.add_vertex(v)
			for i in idxs: st.add_index(i)
			st.generate_normals(); mesh = st.commit()
		mesh.custom_aabb = AABB(Vector3(-6, -6, -6), Vector3(12, 12, 12))
		out.append({"mesh": mesh, "uv": has_uv, "ro": int(m.get("ro", 0)), "mp": m["mp"], "ms": m["ms"]})
	return out

func _find_mesh(n: Node) -> MeshInstance3D:
	if n is MeshInstance3D: return n
	for c in n.get_children():
		var r := _find_mesh(c)
		if r: return r
	return null

func _load_model():
	# A PER-FISH FAN RATIO (Dec 14 04:0x). FT_FANS scaled the shared mesh, so the pale fish's fan came down and the moor's came
	# down with it - 0.69 to 0.51 - helping the animal that needed it and hurting the one that did not. The ratio is a property of
	# the animal, so it is a second mesh rather than a global constant: the moor keeps the full fan, the pearl gets 0.60.
	model_mesh = ProcFish.build(1.0)
	model_mesh_pale = ProcFish.build(0.60)
	model_shader = load("res://proc.gdshader")

func _make_model_fish(kind: String, fish_idx: int = 0) -> Fish:
	var f := Fish.new(); f.kind = kind; f.node = Node3D.new(); add_child(f.node)
	var pivot := Node3D.new(); pivot.rotation.y = PI; pivot.scale = Vector3.ONE * 3.8; f.node.add_child(pivot)
	var mi := MeshInstance3D.new(); mi.mesh = (model_mesh_pale if kind == "pearl" else model_mesh); mi.position = Vector3.ZERO; mi.extra_cull_margin = 2.0
	var sm := ShaderMaterial.new(); sm.shader = model_shader
	# FISH DRAWS AFTER THE CANOPY (Dec 17 02:3x). The blossom field is already BEHIND both fish in z (-10.5..-8.2 for the
	# clusters, -6.5 for the front stratum, against NEAR_Z -2.9 and FAR_Z -5.8), but every transparent material draws in
	# render_priority order and the blossoms carry 50, so they painted over the fish regardless of depth. This value must stay
	# ABOVE the blossom field's render_priority (main.gd:1027) or the canopy covers the moor again. Raising the blossoms' own
	# priority is not an option: 50 is what keeps them above the post overlay (395503c).
	sm.render_priority = 60
	sm.set_shader_parameter("uDark", 1.0 if kind == "moor" else 0.0)
	# THE FISH INDEX AND THE DUMP GATE, SET WHERE THE FISH IS ACTUALLY PAINTED (Dec 15 16:4x). _make_fish
	# returns _make_model_fish for the procedural path, and THIS sm is the material that reaches the render -
	# setting the uniforms on the body material in _make_fish changed nothing, which is how this was found.
	sm.set_shader_parameter("uFishIdx", float(fish_idx))
	sm.set_shader_parameter("uPaleLift", float(OS.get_environment("FT_PALE")) if OS.get_environment("FT_PALE") != "" else 0.60)   # SHIPPING-CONFIG: restored from 0.00
	sm.set_shader_parameter("uLimbK", float(OS.get_environment("FT_LIMB")) if OS.get_environment("FT_LIMB") != "" else 0.0)   # PROBE: LIMB13 ablation, default OFF
	sm.set_shader_parameter("uPearlChroma", float(OS.get_environment("FT_PC")) if OS.get_environment("FT_PC") != "" else 0.32)
	sm.set_shader_parameter("uPearlG", float(OS.get_environment("FT_PG")) if OS.get_environment("FT_PG") != "" else -1.0)
	sm.set_shader_parameter("uBackK", float(OS.get_environment("FT_BACK")) if OS.get_environment("FT_BACK") != "" else 1.0)
	sm.set_shader_parameter("uHueRot", float(OS.get_environment("FT_HROT")) if OS.get_environment("FT_HROT") != "" else 28.0)
	sm.set_shader_parameter("uCont", float(OS.get_environment("FT_CONT")) if OS.get_environment("FT_CONT") != "" else 0.80)   # ARM: CONT08_MARKER
	sm.set_shader_parameter("uContP", float(OS.get_environment("FT_CONTP")) if OS.get_environment("FT_CONTP") != "" else 0.62)
	sm.set_shader_parameter("uThickDbg", float(OS.get_environment("FT_THICK")) if OS.get_environment("FT_THICK") != "" else 0.0)
	# THE SHADING BASELINE IS RAYS (Dec 13 11:5x). The bright gaps between the caudal's rays were the single biggest
	# difference between our fan and the reference's surface, and shade 1 removes them at a rim cost of 0.03 px, inside
	# noise. The gradient does not ship with it: it buys body density at a tip softness of 0.15 px that the reference does
	# not have. FT_SHADE=0 still reproduces the pre-rays frame for comparison.
	sm.set_shader_parameter("uShade", float(OS.get_environment("FT_SHADE")) if OS.get_environment("FT_SHADE") != "" else 1.0)
	# THE RIM NARROWS TO 0.94..1.0 (Dec 13 12:2x). Measured 3.53 per cent of body width against the reference's 3.02,
	# down from 6.00, and the crop shows no cut edge at this setting. The reference figure is a lower bound on crispness
	# because its frame carries compression and motion blur, so landing slightly above it is the conservative side.
	# FT_RIM=0 still reproduces the pre-narrowing frame, 1 and 3 the other two variants tried.
	sm.set_shader_parameter("uRim", float(OS.get_environment("FT_RIM")) if OS.get_environment("FT_RIM") != "" else 2.0)
	# THE MEMBRANE SCATTER IS CUT TO A QUARTER (Dec 13 13:0x). On the corrected mask - ours and the reference's both
	# defined as the fish's dark pixels, L < 0.45 - surf 1 lands p90 0.213 against the reference's 0.213 and p99 0.402
	# against 0.379. FT_SURF=0 restores the old frame.
	sm.set_shader_parameter("uSurf", float(OS.get_environment("FT_SURF")) if OS.get_environment("FT_SURF") != "" else 1.0)
	# THE BODY'S SURFACE IS BROKEN UP AT TWO SCALES (Dec 13 13:4x). Judged on the crop: one smooth sweep from bright to
	# dark across a perfectly smooth ellipsoid is what read as polished plastic. FT_HL=0 restores the previous frame.
	sm.set_shader_parameter("uHl", float(OS.get_environment("FT_HL")) if OS.get_environment("FT_HL") != "" else 3.0)
	sm.set_shader_parameter("uRimT", float(OS.get_environment("FT_RIMT")) if OS.get_environment("FT_RIMT") != "" else -1.0)
	sm.set_shader_parameter("uScaleTex", load("res://scale.png"))
	# FT_DBGV (Dec 15 14:0x). uDbg had no environment override, so the body/fin discriminator at
	# proc.gdshader:579 - body magenta, fin green - could not be shot. It is needed now because the
	# SPAN that was supposed to referee the thickness proxy is contaminated by fin: a column's run of
	# fish-hue pixels can include fin, which adds span without adding body depth. 2 selects the
	# body/fin discriminator.
	var dbg := float(OS.get_environment("FT_DBGV")) if OS.get_environment("FT_DBGV") != "" else 0.0
	if OS.get_environment("FT_UVDBG") != "": dbg = 1.0
	if OS.get_environment("FT_BRANCH") != "": dbg = 2.0
	if OS.get_environment("FT_ALPHADBG") != "": dbg = 4.0
	if OS.get_environment("FT_FINHIDE") != "": dbg = 5.0
	if OS.get_environment("FT_FIDDBG") != "": dbg = 6.0
	if OS.get_environment("FT_RAYDBG") != "": dbg = 8.0
	if OS.get_environment("FT_NORMDBG") != "": dbg = 9.0
	sm.set_shader_parameter("uNoFog", 1.0 if OS.get_environment("FT_NOFOG") != "" else 0.0)
	sm.set_shader_parameter("uFanVal", float(OS.get_environment("FT_FANVAL")) if OS.get_environment("FT_FANVAL") != "" else 0.0)
	sm.set_shader_parameter("uHideBody", 1.0 if OS.get_environment("FT_HIDEBODY") != "" else 0.0)
	sm.set_shader_parameter("uHideFins", 1.0 if OS.get_environment("FT_HIDEFINS") != "" else 0.0)
	sm.set_shader_parameter("uNoCut", 1.0 if OS.get_environment("FT_NOCUT") != "" else 0.0)
	sm.set_shader_parameter("uAFade", float(OS.get_environment("FT_AFADE")) if OS.get_environment("FT_AFADE") != "" else 0.55)
	# THE PALE FIN'S ALBEDO STRIATION DEPTH. THIS is the material the fish mesh actually carries (FT_DUMP=1: every fish mesh
	# is one proc.gdshader surface plus two eye.gdshader meshes, and nothing carries fin.gdshader). Setting it on the fin-material
	# block near line 1370 reaches no mesh, which is why two renders with it there came back bit-identical.
	sm.set_shader_parameter("uRayMod", float(OS.get_environment("FT_RAYMOD")) if OS.get_environment("FT_RAYMOD") != "" else 1.0)
	sm.set_shader_parameter("uAlphaMod", float(OS.get_environment("FT_ALPHAMOD")) if OS.get_environment("FT_ALPHAMOD") != "" else 1.0)
	# THE FINE-CONTRAST GAIN (Dec 14 18:0x, Main's instruction: build a GAIN, not a mapping). One number that multiplies the pale
	# fin's striation depth in BOTH channels it lives in - albedo (uRayMod) and alpha (uAlphaMod) - about their means. It is a
	# uniform multiplier on fine contrast: it has no idea where it is on the fin, so it cannot over-crisp one arc and leave another
	# alone, and if it is wrong at a given gain it is wrong by the same factor everywhere, which one look at one crop corrects.
	# The mapping hypothesis - fine amplitude as a function of local sharpness - was withdrawn with the placement finding, and any
	# term that branches on local geometry to decide how much contrast to add is that hypothesis coming back without its evidence.
	# Default 1.0 is the shipped frame to the digit, so the guard hash must still MATCH with this knob present and unset.
	var fgain := float(OS.get_environment("FT_FINEGAIN")) if OS.get_environment("FT_FINEGAIN") != "" else 1.0
	if OS.get_environment("FT_FINEGAIN") != "":
		sm.set_shader_parameter("uRayMod", fgain)
		sm.set_shader_parameter("uAlphaMod", fgain)
	# THE STRIATION'S RESIDUAL LEVEL, set here because a shader cannot read the environment. FT_RAYRES takes any fraction about
	# the measured mean 0.4464 so our frame can be read at ANY striation level and the reference compared at a matched residual;
	# FT_NORAY is the 0 case kept for the arm that was already named.
	var rres := float(OS.get_environment("FT_RAYRES")) if OS.get_environment("FT_RAYRES") != "" else 1.0
	if OS.get_environment("FT_NORAY") != "": rres = 0.0
	sm.set_shader_parameter("uRayRes", rres)
	sm.set_shader_parameter("uDbg", dbg)
	var sc := 0.95
	if OS.get_environment("FT_SCALE") != "": sc = float(OS.get_environment("FT_SCALE"))
	sm.set_shader_parameter("uScale", sc)
	var ss := 1.0 if kind == "pearl" else 0.0
	var sse := OS.get_environment("FT_SCALESOFT")
	if sse != "": ss = float(sse)
	sm.set_shader_parameter("uScaleSoft", ss)
	var sbr := 2.0
	var sbe := OS.get_environment("FT_SCALEBREAK")
	if sbe != "": sbr = float(sbe)
	sm.set_shader_parameter("uScaleBreak", sbr)
	sm.set_shader_parameter("uNoSpec", 1.0 if OS.get_environment("FT_NOSPEC") != "" else 0.0)
	sm.set_shader_parameter("uSpecB", float(OS.get_environment("FT_SPECB")) if OS.get_environment("FT_SPECB") != "" else 0.40)
	sm.set_shader_parameter("uRoughB", float(OS.get_environment("FT_ROUGHB")) if OS.get_environment("FT_ROUGHB") != "" else 0.45)
	sm.set_shader_parameter("uRimB", float(OS.get_environment("FT_RIMB")) if OS.get_environment("FT_RIMB") != "" else 0.30)
	sm.set_shader_parameter("uThickDbg", float(OS.get_environment("FT_THICK")) if OS.get_environment("FT_THICK") != "" else 0.0)
	sm.set_shader_parameter("uNoNorm", 1.0 if OS.get_environment("FT_NONORM") != "" else 0.0)
	sm.set_shader_parameter("uSeamShift", float(OS.get_environment("FT_SEAMSHIFT")) if OS.get_environment("FT_SEAMSHIFT") != "" else 0.0)
	sm.set_shader_parameter("uNoTex", 1.0 if OS.get_environment("FT_NOTEX") != "" else 0.0)
	sm.set_shader_parameter("uNoGrad", 1.0 if OS.get_environment("FT_NOGRAD") != "" else 0.0)
	sm.set_shader_parameter("uNoCaust", 1.0 if OS.get_environment("FT_NOCAUST") != "" else 0.0)
	sm.set_shader_parameter("uMouthLine", float(OS.get_environment("FT_MOUTHLINE")) if OS.get_environment("FT_MOUTHLINE") != "" else 0.0)
	if OS.get_environment("FT_WIRE") != "": get_viewport().debug_draw = Viewport.DEBUG_DRAW_WIREFRAME   # the pale body carries the ceramic read; the moor is near-black and keeps its texture
	sm.set_shader_parameter("uBodyGrad", 1.0 if OS.get_environment("FT_BODYGRAD") != "" else 0.0)
	sm.set_shader_parameter("uOperc", 0.0 if OS.get_environment("FT_OPERC") == "0" else 1.0)
	sm.set_shader_parameter("uOpercU", float(OS.get_environment("FT_OPERCU")) if OS.get_environment("FT_OPERCU") != "" else 0.41)
	sm.set_shader_parameter("uOpercW", float(OS.get_environment("FT_OPERCW")) if OS.get_environment("FT_OPERCW") != "" else 0.015)
	sm.set_shader_parameter("uOpercD", float(OS.get_environment("FT_OPERCD")) if OS.get_environment("FT_OPERCD") != "" else 0.26)
	# FT_FANTRANS is the transmission AMPLITUDE, not a toggle: unset is 0.0, the shipped frame, and 0.55 reproduces the old toggle-on arm.
	sm.set_shader_parameter("uFanTrans", float(OS.get_environment("FT_FANTRANS")) if OS.get_environment("FT_FANTRANS") != "" else 0.0)
	# THE ZEROING PASS (Dec 14 13:2x): the two base-kind terms that had no switch. Main's correction: zero a term rather than
	# scaling it, because scaling proves only that a term is not a modulation. FT_RIMADD=0 removes the additive rim light at the
	# fan's margin, FT_BASEGRAD=0 holds the pale fin's albedo at its base colour. Both default to 1.0, which is the shipped
	# expression to the digit, and the guard's hash is what proves it.
	sm.set_shader_parameter("uRimAdd", float(OS.get_environment("FT_RIMADD")) if OS.get_environment("FT_RIMADD") != "" else 1.0)
	sm.set_shader_parameter("uBaseGrad", float(OS.get_environment("FT_BASEGRAD")) if OS.get_environment("FT_BASEGRAD") != "" else 1.0)
	mi.material_override = sm; pivot.add_child(mi); f.body = mi
	# DEBUG SILHOUETTE PASS (Dec 13 09:1x). Under FT_DEBUGMESH the fish is drawn by dbg.gdshader instead: unshaded,
	# opaque, no prepass - a different program that reads the same vertex buffer, so the shape question is answered by
	# the geometry rather than by the material whose translucency has been corrupting the mask. Placed AFTER the real
	# material is assigned: the first attempt put it before and was silently overwritten, and the dump rendered the
	# normal fish, which is why the picture has to be looked at and not just the pixel count. The shipped build never
	# sets the flag, and that is checked by matching the shipped frame hash rather than asserted.
	if OS.get_environment("FT_DEBUGMESH") != "":
		var dm := ShaderMaterial.new(); dm.shader = load("res://dbg.gdshader")
		dm.set_shader_parameter("uDark", 1.0 if kind == "moor" else 0.0)
		dm.set_shader_parameter("uSel", float(OS.get_environment("FT_FISHSEL")) if OS.get_environment("FT_FISHSEL") != "" else -1.0)
		dm.set_shader_parameter("uBodyOnly", 1.0 if OS.get_environment("FT_BODYONLY") != "" else 0.0)
		mi.material_override = dm
	f.mats.append(sm); f.body_mat = sm; f.mouth_off = 1.9
	var eshader: Shader = load("res://eye.gdshader")
	# THE EYE SITS ON THE FLANK, NOT IN FRONT OF IT (Dec 14 04:4x). z = 0.100 put the sphere well clear of a body whose
	# half-width at the eye's station is 0.041, so it floated toward the camera; 0.045 puts its centre just outside the surface.
	# THE EYE'S STATION (Dec 14 16:2x). The operculum measurement put the eye at 0.203 of body length from the snout tip against the
	# reference's 0.266..0.298. With SNOUT at 0.0 the fraction is (x + 0.48)/0.64, so 0.283 - the reference's midpoint - is x = -0.2989.
	# THE SEAT MOVES WITH IT, and that is the same variable, not a second one: the body's half-width at the eye's height grows from
	# 0.0815 to 0.0980 between those two stations, so holding z at 0.09 would sink the iris 0.008 into the flank. The standoff is kept
	# at the 0.0085 it has now. PREDICTION, before the render: the eye moves toward the tail by 0.051 of body length, the cheek between
	# the eye and the cover falls from 0.207 to 0.128, and the iris stays seated with its current standoff.
	# THE LENS SEAT (Dec 15 11:2x). The sphere's radius is 0.0707 and no seat could embed a ball that wide in a head this shallow, so the eye is
	# flattened to a lens at uEyeFlat 0.30 and its centre brought to 0.095. Measured: the sphere's silhouette is gone, the crop reads as an almond
	# clipped by the skin rather than a ball on it, and the luminance profile moves 0.172 / 0.202 / 0.258 -> 0.452 / 0.527 / 0.655 against the
	# reference's 0.267 / 0.508 / 0.572 - the flattening lifts luminance because the surface faces the camera instead of standing edge-on, which is
	# the third lever identified earlier and the only one of the three that needed no new term.
	# THE LENS DEPTH IS 0.125, MEASURED INSIDE THE EYE'S OWN MASK (Dec 15 11:5x). 0.095 buried the face: the visible eye was 298 px with the pupil at
	# 154, a pupil-to-eye ratio of 0.52, and the pale ring was inside the head. Swept at matched scale, measured inside the magenta mask:
	#   z 0.095 -> 298 px eye, ratio 0.52 | 0.107 -> 536, 0.51 | 0.125 -> 762, 0.37 | 0.145 -> 783, 0.37
	# The reference's iris is about 869 px with the pupil at 311, a ratio of 0.36. So 0.125 meets the ratio and gets 88 per cent of the area, and 0.145
	# adds 21 px - THE CURVE SATURATES, and it is STEEP between 0.095 and 0.125, which means a small depth error changes the eye's character a lot.
	var ey_z := 0.125
	var ez := OS.get_environment("FT_EYEZ")
	if ez != "": ey_z = float(ez)
	var ey_y := 0.045
	var ey_off := OS.get_environment("FT_EYEY")
	if ey_off != "": ey_y = float(ey_off)
	# SEATED ON THE HEAD'S FRONT EDGE (Dec 14 04:5x). Swept by pixels against the body's own mask on the wedge head: the eye's
	# station runs 340..355 at x = -0.33, 346..359 at -0.35, 354..370 at -0.40 and 361..376 at -0.43, against a body box whose
	# front edge is x = 363. So -0.35 puts the iris ON the silhouette, four pixels inside its front edge, which is what a fish's
	# eye looks like; further forward and it floats past the edge again, further back and the body swallows it.
	var ey_x := -0.2989
	var ex := OS.get_environment("FT_EYEX")
	if ex != "": ey_x = float(ex)
	for e in [[Vector3(ey_x, ey_y, ey_z), 1.0], [Vector3(ey_x, ey_y, -ey_z), -1.0]]:
		var em := ShaderMaterial.new(); em.shader = eshader
		var c: Vector3 = e[0]; var sd: float = e[1]
		em.set_shader_parameter("uCenter", c); em.set_shader_parameter("uOut", Vector3(0, 0, sd)); em.set_shader_parameter("uDark", 1.0 if kind == "moor" else 0.0)
		# THE BODY LEARNS WHERE THE EYE IS (Dec 15 09:5x), so the skin around it can be shaded without touching the eye sphere. Set from the
		# NEAR eye only (sd >= 0), because the far one is behind the head and its falloff would land on the flank in the wrong place.
		if sd >= 0.0 and f.body_mat != null:
			f.body_mat.set_shader_parameter("uEyeC", c)
			var sk := OS.get_environment("FT_SOCKET")
			if sk != "": f.body_mat.set_shader_parameter("uSocket", float(sk))
			var sr := OS.get_environment("FT_SOCKETR")
			if sr != "": f.body_mat.set_shader_parameter("uSocketR", float(sr))
		em.set_shader_parameter("uEyeVal", 1.0 if OS.get_environment("FT_EYEVAL") != "" else 0.0)
		var ec := OS.get_environment("FT_EYECUT")
		var edb := OS.get_environment("FT_EYEDEBUG")
		if edb != "": em.set_shader_parameter("uIrisDebug", float(edb))
		var efl := OS.get_environment("FT_EYEFLAT")
		if efl != "": em.set_shader_parameter("uEyeFlat", float(efl))
		var ifr := OS.get_environment("FT_IRISFRES")
		if ifr != "": em.set_shader_parameter("uIrisFres", float(ifr))
		var ilum := OS.get_environment("FT_IRISLUM")
		if ilum != "": em.set_shader_parameter("uIrisLum", float(ilum))
		var ids := OS.get_environment("FT_IRISDESAT")
		if ids != "": em.set_shader_parameter("uIrisDesat", float(ids))
		if ec != "": em.set_shader_parameter("uEyeCut", float(ec))
		var er := OS.get_environment("FT_EYEROUGH")
		if er != "": em.set_shader_parameter("uEyeRough", float(er))
		var es := OS.get_environment("FT_EYESPEC")
		if es != "": em.set_shader_parameter("uEyeSpec", float(es))
		var esp := OS.get_environment("FT_EYESPECP")
		if esp != "": em.set_shader_parameter("uEyeSpecP", float(esp))
		# THE CATCHLIGHT'S EMISSION SCALE, sweepable (Dec 15 03:2x). The default lives in the shader at 0.02; this hook exists so the
		# margin over the iris mean can be measured as a SLOPE rather than a point, which is what Main asked for and what the falsified
		# roughness hypothesis taught: one value proves nothing about a lever.
		var ee := OS.get_environment("FT_EYEEMIT")
		if ee != "": em.set_shader_parameter("uEyeEmit", float(ee))
		var rw := OS.get_environment("FT_RIMW")
		if rw != "": em.set_shader_parameter("uRimW", float(rw))
		var ea := OS.get_environment("FT_EYEARC")
		if ea != "": em.set_shader_parameter("uEyeArc", float(ea))
		var eac := OS.get_environment("FT_EYEARC_C")
		if eac != "": em.set_shader_parameter("uEyeArcC", float(eac))
		# THE EYE (Dec 13 13:5x). The reference's eye is large and round and carries a catchlight; it is what makes the fish
		# read as alive rather than as a shape. The shader already draws an iris, a pupil and two catchlights, so the lever is
		# the size the eye is drawn at. FT_EYE scales the radius.
		# THE EYE'S RELATIVE SIZE IS 2.28 (Dec 15 07:3x). Body area normalises framing, resolution and camera distance at once, and the two
		# bodies already agree (reference 40,210 px against ours 42,662, ratio 0.94), so the size deficit is the EYE'S and not the fish's.
		# Pupil diameter over sqrt(body area) was 0.0436 for ours against 0.0993 for the reference - a factor of 2.28. At eye_k 2.28 the
		# render measures 0.1016, which is the target met. PREDICTION before the render was pupil 9x9 -> about 20.5x20.5 and the amber field
		# 15x13 -> about 34x30; the pupil came out 21x21 and the internal face/pupil ratio did not change because both scale together.
		# WHAT THIS EXPOSES RATHER THAN FIXES: at 1x the eye was too small to judge its colour, and at 2.28x the amber reads as a saturated
		# orange disc with a hard edge against the reference's pale gold rim. The face is also FLAT - the iris colour is constant from 0 to
		# 1.36 rad and only then ramps - so eye_geo's falloff fit gets worse, rms 0.203 -> 0.220, because a flat disc has no dome to fit.
		var eye_k := float(OS.get_environment("FT_EYE"))
		if eye_k <= 0.0: eye_k = 2.28
		var sp := SphereMesh.new(); sp.radius = 0.031 * eye_k; sp.height = 0.062 * eye_k; sp.radial_segments = 48; sp.rings = 24   # 24 was visibly faceted on a 33 px disc, and a bright thin ring EXPOSES faceting where a dark edge hid it
		# THE EYES HAVE BEEN AT THE FISH'S ORIGIN, NOT ON ITS HEAD. ei.position was Vector3.ZERO and uCenter only drives the
		# shader's iris direction, so both spheres sat inside the body at the pivot and nothing placed them at the head. That
		# is why radius and z offset did nothing to what the camera sees. FT_EYEPOS puts them where uCenter says they are.
		if OS.get_environment("FT_NOEYES") != "": continue
		var ei := MeshInstance3D.new(); ei.mesh = sp; ei.material_override = em
		# THE EYES RIDE THE HEAD (Dec 14 04:1x). Their local position was the pivot's ORIGIN unless FT_EYEPOS was set, so both
		# spheres sat inside the body at the fish's own origin, and what the frame showed as a detached eye was the eye ball in
		# the wrong place - the body extends to the right of its origin, so the eye hung in clear water to its left. The eyes are
		# already children of the pivot, which is the body's local frame, so the fix is the position rather than the parenting.
		# THE EYE IS PLACED BY THE SHADER, NOT BY THE NODE (Dec 14 04:3x). eye.gdshader's vertex() rebuilds every vertex around
		# uCenter - it places the sphere at uCenter in the MESH's own space. Setting the node's position to the same uCenter
		# therefore adds a SECOND offset and puts the eye at 2*c, past the snout and in open water. That doubled offset is the
		# black disc beside the pale fish, and it was my change, not a decorative ball. The node stays at the origin.
		ei.position = Vector3.ZERO
		ei.extra_cull_margin = 2.0; pivot.add_child(ei); f.mats.append(em); f.eyes.append(em); f.eye_nodes.append(ei)
	return f

func _make_fish(kind: String, fish_idx: int = 0) -> Fish:
	if model_mesh != null: return _make_model_fish(kind, fish_idx)
	var f := Fish.new(); f.kind = kind; f.node = Node3D.new(); add_child(f.node)
	var K: Dictionary = KINDS[kind]
	var fin_i := 0; var first := true
	for m in meshes[kind]:
		var mi := MeshInstance3D.new(); mi.mesh = m["mesh"]; mi.position = Vector3(m["mp"][0], m["mp"][1], m["mp"][2]); mi.scale = Vector3(m["ms"][0], m["ms"][1], m["ms"][2])
		if m["uv"]:
			var P: Array = FIN_PARAMS[fin_i]; fin_i += 1
			var sm := ShaderMaterial.new(); sm.shader = fin_shader
			if OS.get_environment("FT_MAGENTA3") != "":
				sm.set_shader_parameter("uCol", Vector3(1.0, 0.0, 1.0)); sm.set_shader_parameter("uEdge", Vector3(1.0, 0.0, 1.0)); sm.set_shader_parameter("uVein", Vector3(1.0, 0.0, 1.0))
			else:
				sm.set_shader_parameter("uCol", K["fin"]); sm.set_shader_parameter("uEdge", K["edge"]); sm.set_shader_parameter("uVein", K["vein"])
			sm.set_shader_parameter("uAlpha", K["alpha"] * P[4]); sm.set_shader_parameter("uK", P[0]); sm.set_shader_parameter("uFlap", P[1])
			sm.set_shader_parameter("uFlow", P[2]); sm.set_shader_parameter("uRayN", float(P[3])); sm.set_shader_parameter("uShim", 0.2)
			# THE PALE FIN'S ALBEDO STRIATION DEPTH, default 1.0 = the shipped expression. See proc.gdshader's uRayMod note.
			sm.set_shader_parameter("uRayMod", float(OS.get_environment("FT_RAYMOD")) if OS.get_environment("FT_RAYMOD") != "" else 1.0)
			sm.render_priority = fin_i % 3
			mi.material_override = sm; f.mats.append(sm)
		elif first:
			first = false
			var bm := ShaderMaterial.new(); bm.shader = body_shader
			# THE FISH INDEX, CARRIED FROM THE SCENE'S OWN LIST (Dec 15 16:3x). Not derived from appearance.
			bm.set_shader_parameter("uFishIdx", float(fish_idx))
			# uThickDbg was only ever set on the FIN material (main.gd:1353), so the body branch never saw it and
			# the index dump could not fire on a body. Set here too; FT_THICK passes its numeric value.
			bm.set_shader_parameter("uThickDbg", float(OS.get_environment("FT_THICK")) if OS.get_environment("FT_THICK") != "" else 0.0)
			bm.set_shader_parameter("uTop", K["top"]); bm.set_shader_parameter("uBelly", K["belly"]); bm.set_shader_parameter("uRim", K["rim"])
			bm.set_shader_parameter("uPearl", K["pearl"]); bm.set_shader_parameter("uShim", 0.2)
			bm.set_shader_parameter("uMag", 1.0 if OS.get_environment("FT_MAGENTA") != "" else 0.0)
			mi.material_override = bm; f.mats.append(bm); f.body_mat = bm
		else:
			var sm2 := StandardMaterial3D.new()
			match m["ro"]:
				1:
					sm2.albedo_color = Color(0.04, 0.03, 0.025); sm2.roughness = 0.08; sm2.metallic_specular = 1.0
				2:
					sm2.albedo_color = K["ring"]; sm2.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; sm2.cull_mode = BaseMaterial3D.CULL_DISABLED
				3:
					sm2.albedo_color = Color(0.08, 0.06, 0.05); sm2.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; sm2.cull_mode = BaseMaterial3D.CULL_DISABLED
				_:
					if OS.get_environment("FT_MAGENTA2") != "":
						sm2.albedo_color = Color(1.0, 0.0, 1.0)
					else:
						sm2.albedo_color = Color(0.69, 0.5, 0.5) if kind == "pearl" else Color(0.08, 0.08, 0.12)
					sm2.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			mi.material_override = sm2
		f.node.add_child(mi)
	return f

func _basis_for(d: Vector3) -> Basis:
	var z := d.cross(Vector3.UP)
	if z.length() < 0.25: z = Vector3(0, 0, 1)
	z = z.normalized()
	var y := z.cross(d).normalized()
	return Basis(d, y, z)

func say(s: String, dur := 2.0):
	label.text = s; label_t = dur

func _bounds(z: float) -> Vector3:
	var pz := (CAMZ - z) / CAMZ
	var m: Dictionary = MODES[mode]
	var yt := hh * 0.78
	if m["surf"] < 1.0: yt = (m["surf"] - 0.5) * 2.0 * hh - 0.17 * UU * 0.6
	# keep the caption band clear: the label sits at 23.5% from the top, so fish stop below it
	yt = minf(yt, hh * 0.30)
	return Vector3(hw * 0.26 * pz, -hh * 0.78 * pz, yt * pz)

func _world_from_screen(p: Vector2) -> Vector3:
	var o := cam.project_ray_origin(p); var n := cam.project_ray_normal(p)
	return o + n * (-o.z / n.z)

func _spawn_ripple(p: Vector3, size := 0.7):
	var vs := get_viewport().get_visible_rect().size
	var sp := cam.unproject_position(p)
	ripple_list.append({"uv": Vector2(sp.x / vs.x, sp.y / vs.y), "age": 0.0, "amp": clampf(size / 0.7, 0.4, 1.6)})
	if ripple_list.size() > 8: ripple_list.pop_front()

func _drop_food(p: Vector3):
	while pellets.size() > 28:
		var old: Dictionary = pellets.pop_front(); old["n"].queue_free()
	_spawn_ripple(p, 0.9)
	for i in 8:
		var m := MeshInstance3D.new(); var sp := SphereMesh.new(); var r := rng.randf_range(0.016, 0.026)
		sp.radius = r; sp.height = r * 2.0; sp.radial_segments = 14; sp.rings = 8
		var mt := StandardMaterial3D.new(); var k := rng.randf_range(-0.06, 0.06)
		mt.albedo_color = Color(0.80 + k, 0.52 + k, 0.26); mt.roughness = 0.55; mt.emission_enabled = true; mt.emission = Color(0.35, 0.17, 0.07); sp.material = mt; m.mesh = sp
		m.scale = Vector3(1.0, rng.randf_range(0.7, 0.95), rng.randf_range(0.85, 1.1))
		m.position = p + Vector3(rng.randf_range(-0.10, 0.10), rng.randf_range(0.0, 0.08), rng.randf_range(-0.12, 0.12)); add_child(m)
		pellets.append({"n": m, "age": 0.0, "s": rng.randf() * 6.0, "r": r, "v": Vector3(rng.randf_range(-0.12, 0.12), rng.randf_range(-0.15, 0.0), rng.randf_range(-0.05, 0.05)), "w": Vector3(rng.randf_range(-3, 3), rng.randf_range(-3, 3), rng.randf_range(-3, 3)), "floor": 0.0, "base": m.scale})

func _flow_at(wp: Vector3) -> Vector2:
	var out := Vector2.ZERO
	for st in stirs:
		var sp: Vector3 = st["p"]
		var d2 := (wp.x - sp.x) * (wp.x - sp.x) + (wp.y - sp.y) * (wp.y - sp.y)
		var fall := exp(-d2 / 0.30) * exp(-float(st["age"]) * 1.6)
		var sv: Vector2 = st["v"]
		out += sv * fall
	return out.limit_length(1.2)

func _ripple_push(wp: Vector3) -> Vector2:
	var vs := get_viewport().get_visible_rect().size
	var asp := vs.x / vs.y
	var sp := cam.unproject_position(wp)
	var pp := (Vector2(sp.x / vs.x, sp.y / vs.y) - Vector2(0.5, 0.5)) * Vector2(asp, 1.0)
	var out := Vector2.ZERO
	for r in ripple_list:
		var c: Vector2 = (r["uv"] - Vector2(0.5, 0.5)) * Vector2(asp, 1.0)
		var dv := pp - c; var d := dv.length() + 1e-5
		if r["age"] < 0.2: continue
		var front: float = r["age"] * 0.55
		var w: float = exp(-pow((d - front) * 9.0, 2.0)) * float(r["amp"]) * exp(-float(r["age"]) * 1.5)
		out += Vector2(dv.x, -dv.y) / d * w
	return out

func _unhandled_input(ev):
	var pressed := false; var released := false; var moved := false; var sp := Vector2.ZERO
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		sp = ev.position; pressed = ev.pressed; released = not ev.pressed
	elif ev is InputEventMouseMotion and down:
		sp = ev.position; moved = true
	else:
		return
	var w := _world_from_screen(sp)
	if pressed:
		down = true; pointer_w = w; swipe_start = sp
		var hit: Fish = null; var hd := 1e9
		for f: Fish in fishes:
			if not f.on: continue
			var d := _ray_dist(sp, f.pos)
			if d < 0.3 and d < hd: hd = d; hit = f
		_spawn_ripple(w, 0.8)
		if hit:
			_poke(hit, w)
		else:
			lead = null
			var m: Dictionary = MODES[mode]
			if m["balls"] == 0 and w.y < _bounds(0.0).z + 0.05: _drop_food(w); say("Dinner!", 1.2)
	elif moved:
		var dv := w - pointer_w
		if dv.length() > 0.004:
			stirs.append({"p": w, "v": Vector2(dv.x, dv.y) * 22.0, "age": 0.0})
			if stirs.size() > 14: stirs.pop_front()
		pointer_w = w
	elif released:
		down = false; lead = null
		var dx := sp.x - swipe_start.x
		if absf(dx) > 110.0 and absf(sp.y - swipe_start.y) < 80.0: _set_mode((mode + (1 if dx < 0 else MODES.size() - 1)) % MODES.size())

func _ray_dist(sp: Vector2, p: Vector3) -> float:
	var o := cam.project_ray_origin(sp); var n := cam.project_ray_normal(sp)
	var v := p - o; var t2 := v.dot(n)
	return (o + n * t2 - p).length()

func _poke(f: Fish, w: Vector3):
	f.startle = 1.2; f.flee = (f.pos - w); f.flee.z = rng.randf_range(-0.3, 0.3)
	if f.flee.length() < 0.01: f.flee = Vector3(1, 0.2, 0)
	f.flee = f.flee.normalized(); f.pulse = 1.0
	_spawn_ripple(f.pos, 1.2)
	for o: Fish in fishes:
		if o != f and o.on and o.pos.distance_to(f.pos) < 1.3:
			o.pending = o.pos.distance_to(f.pos) * 0.5 + rng.randf_range(0.05, 0.45); o.pend_from = f.pos
	if mode == 1 or mode == 0: say(["Too touchy...", "Hey!", "Rude."][rng.randi() % 3], 1.5)

func _matidx_owner(m: Node) -> String:
	var n := m
	while n != null:
		if n.has_meta("owner"): return str(n.get_meta("owner"))
		n = n.get_parent()
	return "world"


func _matidx_role(m: MeshInstance3D) -> String:
	# BODY IS OBJECT IDENTITY, NOT GEOMETRY (Dec 17 02:3x). The code names one mesh per fish as its body; everything else
	# under that fish is fan. No threshold, so no way to choose an answer with one.
	for f: Fish in fishes:
		if f.body == m: return "body"
	return "fan"


func _matidx_key(m: MeshInstance3D) -> String:
	var mat = m.material_override
	if mat == null and m.mesh != null and m.mesh.get_surface_count() > 0:
		mat = m.mesh.surface_get_material(0)
	if mat == null: return _matidx_owner(m) + "/none"
	var kind := "none"
	if mat is ShaderMaterial and mat.shader != null:
		var rp: String = mat.shader.resource_path
		kind = rp.get_file() if rp != "" else "shader(embedded)"
	else:
		kind = mat.get_class()
	var own := _matidx_owner(m)
	if own == "world": return own + "/" + kind
	return own + "/" + _matidx_role(m) + "/" + kind


func _matidx_apply(mode: int) -> void:
	for rec in matidx_prev: rec[0].material_override = rec[1]
	matidx_prev.clear()
	for n in matidx_hidden: n.visible = true
	matidx_hidden.clear()
	var meshes: Array = []
	var canv: Array = []
	var stack: Array = [self]
	while stack.size() > 0:
		var nd = stack.pop_back()
		if nd is MeshInstance3D: meshes.append(nd)
		elif nd is CanvasItem: canv.append(nd)
		for ch in nd.get_children(): stack.append(ch)
	if mode == 2:
		for m in meshes:
			matidx_hidden.append(m); m.visible = false
		for c in canv: print("MATIDX CANVAS %s visible=%s" % [str(c.get_path()), str(c.visible)])
		print("MATIDX mode 2: overlays only, %d meshes hidden" % meshes.size())
		return
	for c in canv:
		matidx_hidden.append(c); c.visible = false
	var keys: Array = []
	for m in meshes:
		var k := _matidx_key(m)
		if not keys.has(k): keys.append(k)
	keys.sort()
	var idx_of := {}
	for i in keys.size(): idx_of[keys[i]] = i + 1
	var counts := {}   # ARM: NODEID - counted BEFORE the override; after it every key re-resolves to the matidx shader
	for m in meshes:
		var kc := _matidx_key(m)
		counts[kc] = int(counts.get(kc, 0)) + 1
	for m in meshes:
		var k := _matidx_key(m)
		var prev = m.material_override
		var sm := ShaderMaterial.new(); sm.shader = matidx_shader
		sm.set_shader_parameter("uIdx", float(idx_of[k]))
		matidx_prev.append([m, prev])
		m.material_override = sm
	for k in keys:
		print("MATIDX %2d %-34s %d nodes" % [idx_of[k], k, int(counts.get(k, 0))])
	for f: Fish in fishes:
		var nb := 0
		for m in meshes:
			if _matidx_owner(m) == "pearl" and f.body == m: nb += 1
		print("MATIDX body node %s present=%s" % [str(f.body), str(nb > 0)])
	print("MATIDX mode 1: %d materials over %d meshes, %d canvas items hidden" % [keys.size(), meshes.size(), canv.size()])


# PER-CLASS ISOLATION DUMP (Dec 17 00:5x). One frame per class, others hidden and painted magenta first, so a mesh that
# fails to hide announces itself. Written by the desktop pack under xvfb; a web build has no filesystem.
func _mask_dump_all(dir: String) -> void:
	var meshes: Array = []
	var stack: Array = [self]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is MeshInstance3D: meshes.append(n)
		for c in n.get_children(): stack.append(c)
	var iso: Shader = load("res://isolation.gdshader")
	var classes := {}
	for m in meshes:
		var k := _matidx_key(m)
		if not classes.has(k): classes[k] = []
		classes[k].append(m)
	var names: Array = classes.keys(); names.sort()
	print("MASKMASK %d classes over %d meshes -> %s" % [names.size(), meshes.size(), dir])
	for k in names:
		var members: Array = classes[k]
		for m in meshes:
			var sm := ShaderMaterial.new(); sm.shader = iso
			var mine: bool = members.has(m)
			sm.set_shader_parameter("uCol", Vector3(1, 1, 1) if mine else Vector3(1, 0, 1))   # magenta canary
			var prev = m.material_override
			m.material_override = sm
			m.visible = mine
			matidx_prev.append([m, prev])
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		var fn: String = dir.path_join(String(k).replace("/", "__") + ".png")
		img.save_png(fn)
		var px := img.get_data()
		print("MASKMASK wrote %s" % fn)
	# BODY-ONLY AND FIN-ONLY, using the per-vertex fin id that procfish.gd already writes into the vertex colour's blue
	# channel. No geometry change: the signal was already there.
	for role in [1, 2]:
		for m in meshes:
			var kk := _matidx_key(m)
			var mine2: bool = (kk == "pearl/body/proc.gdshader")
			var sm2 := ShaderMaterial.new(); sm2.shader = iso
			sm2.set_shader_parameter("uCol", Vector3(1, 1, 1) if mine2 else Vector3(1, 0, 1))
			sm2.set_shader_parameter("uRole", float(role))
			var prev2 = m.material_override
			m.material_override = sm2
			m.visible = mine2
			matidx_prev.append([m, prev2])
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir.path_join("pearl_role%d.png" % role))
		print("MASKMASK wrote %s" % dir.path_join("pearl_role%d.png" % role))
	for rec in matidx_prev: rec[0].material_override = rec[1]
	matidx_prev.clear()
	for m in meshes: m.visible = true
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join("normal.png"))
	print("MASKMASK wrote %s" % dir.path_join("normal.png"))
	print("MASKMASK done")


# PERTURBATION ARM (Dec 18). The acceptance test is not a pass count: a station is moved and the fish has to come
# back. FT_PERT is the fraction of the visible HALF-WIDTH at the station's own depth (so the displacement is a
# screen quantity, not a world one), applied once at FT_PERT_T seconds, inward, so a legal station stays legal.
# FT_PERT_HOLD=1 freezes the path target after the move, which makes the return attributable to the spring instead
# of to the path, and FT_NOSPRING=1 is the ablation: same perturbation, no spring.
const FT_PERT_CEIL := 0.05
var ft_nospr := false
var _pert := 0.0
var _pert_t := 0.0
var _pert_done := false
var _pert_hold := false

func _pert_apply():
	for f: Fish in fishes:
		if not f.on or f.region.z <= 0.0: continue
		var pzc: float = (CAMZ - f.station.z) / CAMZ
		# AWAY from the fish, so the fish is genuinely left outside its band; toward the frame centre would hand it a
		# station it is already near and measure nothing.
		var dx: float = _pert * hw * pzc * (-1.0 if f.pos.x >= f.station.x else 1.0)
		var nx: float = f.station.x + dx
		if nx < f.region.x - f.region.z or nx > f.region.x + f.region.z:
			print("PERT SKIP %s: a %.0f%% offset puts the station at x %.3f, outside its own region %.3f..%.3f, so the clamp would answer the test instead of the spring. The region is too small to carry it." % [f.kind, _pert * 100.0, nx, f.region.x - f.region.z, f.region.x + f.region.z])
			continue
		f.station.x = nx
		print("PERT %s t=%.3f dx=%.4f station=(%.4f,%.4f) band=%.4f region_x=%.3f..%.3f" % [f.kind, t, dx, f.station.x, f.station.y, f.band, f.region.x - f.region.z, f.region.x + f.region.z])

# COMPOSITION SAMPLER (Dec 18). One CSV row per fish per 0.5 s of SIMULATION time: the swim point, the station, the
# distance to it, the band, the spring command, and two independent screen boxes - the union of the mesh AABBs and
# the parametric spine/fan sample _ft_row uses, because the fin shader bends geometry the rest AABB does not contain.
# The acceptance test is counted from this file, not from a chosen frame, and it is per fish, so a pale fish crossing
# an edge is visible here even though a luminance-based analyzer under-reports it.
var _samp_f: FileAccess = null
var _samp_next := 0.0

func _ft_sample():
	if _samp_f == null:
		_samp_f = FileAccess.open(OS.get_environment("FT_SAMPLE"), FileAccess.WRITE)
		if _samp_f == null: return
		_samp_f.store_string("t,fi,kind,px,py,pz,sx,sy,sz,dist,band,spr,bx0,by0,bx1,by1,cx0,cy0,cx1,cy1,W,H" + String.chr(10))
	if t < _samp_next: return
	_samp_next = t + 0.5
	var vs: Vector2 = get_viewport().get_visible_rect().size
	for fi in fishes.size():
		var f: Fish = fishes[fi]
		if not f.on: continue
		var b: Rect2 = _fish_screen_bbox(f)
		var X: Transform3D = f.body.global_transform if f.body != null else f.node.global_transform
		var cx0 := 1e9; var cy0 := 1e9; var cx1 := -1e9; var cy1 := -1e9
		for k in 11:
			var si: float = 0.02 + 0.096 * float(k)
			var idx: int = mini(int(round(si * 13.0)), 12)
			var fan: float = clampf((si - 0.58) / 0.40, 0.0, 1.0)
			var zr: float = 0.10 + 0.34 * fan
			for zi in [-1.0, 0.0, 1.0]:
				var pt: Vector3 = X * Vector3(-0.48 + 0.96 * si, 0.0, f.chain[idx] + zr * float(zi))
				var sp: Vector2 = cam.unproject_position(pt)
				cx0 = minf(cx0, sp.x); cx1 = maxf(cx1, sp.x); cy0 = minf(cy0, sp.y); cy1 = maxf(cy1, sp.y)
		var dd: float = Vector2(f.station.x - f.pos.x, f.station.y - f.pos.y).length()
		_samp_f.store_string(("%.3f,%d,%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.3f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.0f,%.0f" + String.chr(10)) % [t, fi, f.kind, f.pos.x, f.pos.y, f.pos.z, f.station.x, f.station.y, f.station.z, dd, f.band, f.spr, b.position.x, b.position.y, b.position.x + b.size.x, b.position.y + b.size.y, cx0, cy0, cx1, cy1, vs.x, vs.y])

var _posdbg := false
func _process(dt: float):
	if OS.get_environment("FT_FREEZE") != "": dt = 0.0   # ARM: FREEZE_MARKER, now gated so it cannot ship (see LANE-RECORD Dec 17 02:0x)
	if OS.get_environment("FT_DUMP") != "" and not _dumped:
		_dumped = true
		_dump_tree(self, 0)

	if ft_warp > 0:
		var wn: int = ft_warp
		ft_warp = 0
		for i in range(wn):
			t += 1.0 / 60.0
			for f: Fish in fishes:
				if f.on: _step(f, 1.0 / 60.0)
			if ft_sep > 0.0: _ft_sep()
			if OS.get_environment("FT_POS") != "" and int(t * 60.0) % 30 == 0:
				var b0: Rect2 = _fish_screen_bbox(fishes[0]); var b1: Rect2 = _fish_screen_bbox(fishes[1])
				print("POS t=%.2f f0 x=%.3f y=%.3f z=%.3f cx=%.0f w=%.0f | f1 x=%.3f y=%.3f z=%.3f cx=%.0f w=%.0f | sep=%.0f" % [t, fishes[0].pos.x, fishes[0].pos.y, fishes[0].pos.z, b0.get_center().x, b0.size.x, fishes[1].pos.x, fishes[1].pos.y, fishes[1].pos.z, b1.get_center().x, b1.size.x, absf(b0.get_center().x - b1.get_center().x)])
			_update_pellets(1.0 / 60.0); _update_blossoms(1.0 / 60.0); _update_balls(1.0 / 60.0)
			if ft_lf != null: _ft_row()
		if ft_lf != null: ft_lf.close()
		# dumped AFTER the warp, so the layout is the one being measured
		if OS.get_environment("FT_BDUMP") != "" and not _bdumped:
			_bdumped = true
			_bdump()
	t += dt
	if OS.get_environment("FT_FREEZE") != "" and FREEZE_T > 0.0: t = FREEZE_T
	if not _posdbg and t > 1.0:
		_posdbg = true
		print("POSDBG z0=%.2f z1=%.2f sc0=%.3f sc1=%.3f camz=%.2f fov=%.1f" % [fishes[0].pos.z, fishes[1].pos.z, fishes[0].sc, fishes[1].sc, CAMZ, FOV])
	_world_dims()
	water_mat.set_shader_parameter("uT", t)
	# size the backdrop from the CURRENT field of view, not a constant tuned for 40 degrees:
	# the visible extent at the backdrop's depth is 2*hw*pz by 2*hh*pz, and a fixed 4.52 leaves
	# black bars the moment the FOV widens
	var pzq: float = (CAMZ - BACK_Z) / CAMZ
	water_quad.size = Vector2(2.0 * hw * pzq, 2.0 * hh * pzq)
	label_t -= dt; label.modulate.a = clampf(label_t, 0.0, 1.0)
	if label_t <= -4.0 and caps.size() > 1:
		cap_i = (cap_i + 1) % caps.size(); say(caps[cap_i], 3.0)
	# tilt: accelerometer when present, otherwise a slow sway that the pointer can lean
	var acc := Input.get_accelerometer()
	tilt_auto = Vector2(sin(t * 0.37), cos(t * 0.29)) * 0.25
	if acc.length() > 0.5: tilt = tilt.lerp(Vector2(acc.x, acc.y) / 9.8, clampf(dt * 5.0, 0, 1))
	else:
		tilt = tilt.lerp(tilt_auto, clampf(dt * 2.0, 0, 1))
		if down: tilt = tilt.lerp(Vector2(pointer_w.x / hw, pointer_w.y / hh) * 0.5, clampf(dt * 3.0, 0, 1))
	if down and lead == null:
		var bd := 1e9
		for f: Fish in fishes:
			if not f.on: continue
			var d := f.pos.distance_to(pointer_w)
			if d < bd: bd = d; lead = f
	for st in stirs: st["age"] += dt
	stirs = stirs.filter(func(st): return st["age"] < 1.4)
	if down:
		drag_ripple_t -= dt
		if drag_ripple_t <= 0.0: drag_ripple_t = 0.16; _spawn_ripple(pointer_w, 0.45)
	step_acc = minf(step_acc + dt, 0.1)
	while step_acc >= 1.0 / 60.0:
		step_acc -= 1.0 / 60.0
		for f: Fish in fishes:
			if f.on: _step(f, 1.0 / 60.0)
	# THE FIXED MEASUREMENT POSE IS NOW GATED (Dec 18). It was unconditional at the 17 Dec tip and pins both fish at
	# (0,0.42) and (0,-0.38) every frame, so the swim never runs: a composition measured on the tip describes a pose,
	# not the build, and the pin is why the tip looks stable while the served build drifts. FT_PIN=1 reproduces it.
	if OS.get_environment("FT_PIN") != "":
		for fi3 in fishes.size():
			var fp: Fish = fishes[fi3]
			if not fp.on: continue
			fp.pos = Vector3(0.0, 0.42, 0.0) if fi3 == 0 else Vector3(0.0, -0.38, 0.0)
			fp.dir = Vector3(-1, 0, 0) if fi3 == 0 else Vector3(1, 0, 0)
			var q3 := _basis_for(fp.dir).get_rotation_quaternion()
			fp.node.global_transform = Transform3D(Basis(q3).scaled(Vector3.ONE * fp.sc), fp.pos)
			for mt3 in fp.mats:
				mt3.set_shader_parameter("uT", t); mt3.set_shader_parameter("uPhase", 0.0)
				mt3.set_shader_parameter("uAmp", 0.5); mt3.set_shader_parameter("uBend", 0.0)
				mt3.set_shader_parameter("uLimp", 0.0); mt3.set_shader_parameter("uShim", fp.seed + t)
			if fp.body_mat: fp.body_mat.set_shader_parameter("uPulse", 0.0)
	_update_pellets(dt); _update_blossoms(dt); _update_balls(dt); _update_post(dt)
	for s in specks:
		var n: MeshInstance3D = s["n"]; n.position.y += s["v"] * dt; n.position.x += sin(t * 0.5 + s["s"]) * 0.01 * dt
		if n.position.y > 1.4: n.position.y = -1.4
	water_mat.set_shader_parameter("uTilt", tilt)
	if OS.get_environment("FT_SAMPLE") != "": _ft_sample()
	ft_fr += 1
	if OS.get_environment("FT_MASKMASK") != "" and t >= 15.0 and not _dumped:
		_dumped = true
		await _mask_dump_all(OS.get_environment("FT_MASKMASK"))
	if ft_matidx.size() > 0 and t >= 15.0:   # ARM: NODEID - fires after the warp; a web build renders too few frames for a counter
		_matidx_apply(ft_matidx.pop_front())
	if ft_shots.size() > 0 and ft_fr >= int(ft_shots[0]):
		ft_shots.pop_front()
		if ft_dir != "":
			var im: Image = get_viewport().get_texture().get_image()
			im.save_png("%s/f_%05.2f.png" % [ft_dir, t])
			# THE HASH GATE (Dec 14 05:3x). Three instrument failures this session had one shape: the instrument did not act and its
			# silence read as a measurement - a wireframe flag that renders identically, a taper flag named in a comment and read
			# nowhere, a harness that quit after one capture. Every capture now prints its own sha256, so a discriminator's "no
			# change" only counts when its hash differs from the baseline's. A run whose hash matches did not test anything.
			var fh := HashingContext.new(); fh.start(HashingContext.HASH_SHA256)
			fh.update(FileAccess.get_file_as_bytes("%s/f_%05.2f.png" % [ft_dir, t]))
			print("FT_CAPTURE t=%.3f frame=%d file=%s/f_%05.2f.png sha256=%s" % [t, ft_fr, ft_dir, t, fh.finish().hex_encode()])
			if ft_shots.size() > 0:
				print("FT_SHOTS REMAINING after this capture: %s (a queue that never empties means the numbers were out of range)" % str(ft_shots))
			if OS.get_environment("FT_FPOS") != "":
				# THE FISH POINT, NOT THE BOX CENTRE (Dec 14 03:3x). The region was being tested on the projected centre of the
				# warm-mass box, which the fan dominates, so a 1.44x depth change moved that centre 150 px further than the
				# world-to-frame arithmetic predicted. The point the swim path actually moves is f.pos, and a region clamp acts on
				# exactly that point, so its projection is the measure a region can be held to. The box centre stays as a diagnostic.
				var vpp := get_viewport().get_visible_rect().size
				for fi2 in fishes.size():
					var f3: Fish = fishes[fi2]
					if not f3.on: continue
					var spb: Vector2 = cam.unproject_position(f3.pos)
					var spm: Vector2 = cam.unproject_position(f3.pos + f3.dir * f3.sc * f3.mouth_off)
					print("FT_POS fish=%d kind=%s body=(%.1f,%.1f) mouth=(%.1f,%.1f) vp=(%.0f,%.0f) world=%s dir=%s sc=%.3f" % [fi2, f3.kind, spb.x, spb.y, spm.x, spm.y, vpp.x, vpp.y, str(f3.pos), str(f3.dir), f3.sc])
					# THE EYE READ-BACK (Dec 14 04:1x). A detached eye looks right in the frame you happen to capture, so its local
					# offset is printed at every timestamp: a constant local offset is the proof it rides the head, and the screen
					# distance from the body point is what the frame shows.
					for e3 in f3.eye_nodes:
						var en: MeshInstance3D = e3
						var loc: Vector3 = f3.node.global_transform.affine_inverse() * en.global_position
						var se: Vector2 = cam.unproject_position(en.global_position)
						var gs: Vector3 = en.global_transform.basis.get_scale()
						var rpx: float = (cam.unproject_position(en.global_position + cam.global_transform.basis.x * gs.x * 0.031 * 3.0) - se).length()
						print("FT_EYE fish=%d local=%s screen=(%.1f,%.1f) from_body=%.1f px vis=%s gscale=%s rad=%.1f px" % [fi2, str(loc), se.x, se.y, (se - spb).length(), str(en.is_visible_in_tree()), str(gs), rpx])
			if OS.get_environment("FT_FRUSTUM") != "":
				# THE SUBJECT TEST (Dec 13 18:5x). "The pearl fish is out of shot" is a description; this prints the number
				# that makes it a measurement - each fish's viewport position and whether it is inside the frustum.
				var vp := get_viewport().get_visible_rect().size
				for fi in fishes.size():
					var f: Fish = fishes[fi]
					var wp: Vector3 = f.node.global_position
					var sp: Vector2 = cam.unproject_position(wp)
					var inside: bool = cam.is_position_in_frustum(wp)
					var ndc := Vector2((sp.x / vp.x) * 2.0 - 1.0, (sp.y / vp.y) * 2.0 - 1.0)
					var xf: Transform3D = f.node.global_transform
					print("FRUSTUM fish=%d kind=%s ndc=(%.3f,%.3f) inside=%s origin=%s scale=%s" % [fi, f.kind, ndc.x, ndc.y, inside, str(xf.origin), str(xf.basis.get_scale())])
					# THE HIDING MECHANISM (Dec 13 19:0x). Three different answers with three different futures: hidden itself,
					# hidden by an ancestor, or range-culled. Print all three rather than guessing.
					var n2: Node = f.node
					while n2 != null:
						var vr: String = ""
						if n2 is GeometryInstance3D:
							var gi: GeometryInstance3D = n2
							vr = " visibility_range=(%s..%s) fade=%s" % [str(gi.visibility_range_begin), str(gi.visibility_range_end), str(gi.visibility_range_fade_mode)]
						var it: String = "n/a"
						if n2 is Node3D: it = str((n2 as Node3D).is_visible_in_tree())
						print("   chain %s (%s) visible=%s in_tree=%s%s" % [n2.name, n2.get_class(), str(n2.visible), it, vr])
						n2 = n2.get_parent()
		# ONE CAPTURE PER RUN WAS THIS LINE (Dec 14 03:5x). The quit sat inside the capture block, so the first shot ended the
		# process whatever the queue still held, and the "a list of frames captures once" defect recorded earlier was blamed on
		# out-of-range values. It was not: the queue was fine and the process was gone. Six timestamps now cost one run.
		if ft_shots.size() == 0:
			get_tree().quit()

func _update_post(dt: float):
	var arr := PackedVector4Array(); arr.resize(8)
	for r in ripple_list: r["age"] += dt
	ripple_list = ripple_list.filter(func(r): return r["age"] < 2.2)
	for i in ripple_list.size():
		var r: Dictionary = ripple_list[i]
		arr[i] = Vector4(r["uv"].x, r["uv"].y, r["age"], r["amp"])
	post_mat.set_shader_parameter("uR", arr)
	var vs := get_viewport().get_visible_rect().size
	post_mat.set_shader_parameter("uAsp", vs.x / vs.y); post_mat.set_shader_parameter("uT", t); post_mat.set_shader_parameter("uTilt", tilt)
	if MODES[mode].get("bowl", false): post_mat.set_shader_parameter("uBowl", bowl_r / (2.0 * hh))

var _soft_n := [0]
var _frame_n := 0
var _gated: Array = []

func _update_blossoms(dt: float):
	var b3 := _bounds(0.0)
	_soft_n[0] = 0
	_frame_n += 1
	if _frame_n % 60 == 0: _gated.clear()
	for b in blossoms:
		var pz: float = (CAMZ - b["z"]) / CAMZ
		b["vx"] += (sin(t * 0.37 + b["ph"] * 2.0) * 0.02 + tilt.x * 0.02) * dt
		b["vy"] += (cos(t * 0.29 + b["ph"]) * 0.015 + ((0.85 * hh * pz - b["y"]) * 0.8 if b["surf"] else tilt.y * 0.02 - (0.005 if b["petal"] else 0.0))) * dt
		for f: Fish in fishes:
			if not f.on: continue
			# HEAD KEEP-OUT. Blossoms in front of the fish are the depth cue and may cross the body and
			# the tail, but a flower over the eye takes the subject's face away. The reference keeps
			# the moor's head clear while its back and tail fan are crossed, so this is deliberate.
			if b["z"] > f.pos.z - 0.2:
				var hp: Vector3 = f.pos + f.dir * f.sc * 1.9
				var hx: float = b["x"] - hp.x; var hy: float = b["y"] - hp.y
				var hd: float = sqrt(hx * hx + hy * hy) + 1e-4
				var HR: float = f.sc * 2.4
				if hd < HR:
					var push: float = (HR - hd) * 2.0
					b["vx"] += hx / hd * push * dt * 4.0; b["vy"] += hy / hd * push * dt * 4.0
					# a dense group can out-vote a soft push, so deep inside the head zone the blossom
					# is moved to the boundary rather than nudged: the eye must stay readable
					var HR2: float = f.sc * 1.6 + float(b["r"]) * 0.5
					if hd < HR2:
						var s2: float = HR2 / hd
						b["x"] = hp.x + hx * s2; b["y"] = hp.y + hy * s2
			var dx: float = b["x"] - f.pos.x; var dy: float = b["y"] - f.pos.y; var d2 := dx * dx + dy * dy
			var R := f.sc * 1.4
			if d2 < R * R and absf(b["z"] - f.pos.z) < 0.5:
				var d := sqrt(d2) + 1e-4; var k := (1.0 - d / R) * (0.1 + f.speed * 0.6) * 1.2
				b["vx"] += dx / d * k * dt * 4.0; b["vy"] += dy / d * k * dt * 4.0; b["rv"] += (dx / d) * 0.3 * dt
		if down:
			var ddx: float = b["x"] - pointer_w.x; var ddy: float = b["y"] - pointer_w.y; var dd: float = sqrt(ddx * ddx + ddy * ddy) + 1e-4
			if dd < 0.35: b["vx"] += ddx / dd * (0.35 - dd) * dt * 3.0; b["vy"] += ddy / dd * (0.35 - dd) * dt * 3.0
		# A GROUP NEEDS A RESTORING FORCE. With only a random walk and damping, the whole field
		# migrates to the frame edges and the floor within a few seconds, so every spawn shape I
		# designed was gone by the time the frame was judged - which is why four different placements
		# all measured the same. Weak enough that a fish can shove a flower aside, stiff enough that
		# the group returns to where it was placed.
		var ks: float = 0.0 if b["surf"] else 0.9
		b["vx"] += (float(b["cx"]) - b["x"]) * ks * dt; b["vy"] += (float(b["cy"]) - b["y"]) * ks * dt
		b["vx"] *= 1.0 - 1.6 * dt; b["vy"] *= 1.0 - 1.6 * dt
		b["x"] += b["vx"] * dt; b["y"] += b["vy"] * dt; b["rot"] += b["rv"] * dt; b["rv"] *= 1.0 - 0.3 * dt
		# bound the blossom by its own radius rather than a percentage of the half-width: at 1.05 a
		# blossom could hang five per cent past the frame edge, which is the sliver bug again
		# the quad rotates, so bound by its diagonal rather than its radius
		# CROPPING (Dec 12 10:09): the reference lets blossoms run off the frame edge, which is what
		# makes the field read as continuing past the frame. The old bound held every blossom fully
		# inside; this lets a blossom hang off by most of its own radius.
		var lim: float = maxf(hw * pz - b["r"] * 0.55, 0.0)
		if b["x"] > lim: b["x"] = lim; b["vx"] *= -0.5
		if b["x"] < -lim: b["x"] = -lim; b["vx"] *= -0.5
		# blossoms get their OWN vertical bounds. They were using the fish bound, whose top is the
		# caption clearance at hh*0.30, so the whole field was pinned below a third of the height.
		var yt: float = 0.92 * hh * pz; var yb: float = -0.90 * hh * pz
		if b["y"] > yt: b["y"] = yt; b["vy"] *= -0.3
		if b["y"] < yb: b["y"] = yb; b["vy"] *= -0.3
		# THE OCCLUSION CUE GOES ON THE OVERLAP, not on the depth plane. Softening everything near the
		# lens is a depth-of-field effect and reads as one; the cue that says "this blossom is in front
		# of that fish" is softness exactly where one thing covers another. Tested in screen space
		# against the fish's DRAWN box each frame, because the fish moves and the box is what the eye
		# sees. A blossom behind the fish stays crisp: it is being covered, not covering.
		var want_soft: bool = bool(b["far"])
		if OS.get_environment("FT_NOSOFT") != "": want_soft = bool(b["far"])
		if OS.get_environment("FT_ALLSOFT") != "": want_soft = true
		if not want_soft:
			var vs2: Vector2 = get_viewport().get_visible_rect().size
			var sp: Vector2 = cam.unproject_position(Vector3(float(b["x"]), float(b["y"]), float(b["z"])))
			var wsc: float = 2.0 * hw * pz / maxf(vs2.x, 1.0)
			var rpx: float = float(b["r"]) * 0.85 / maxf(wsc, 1e-5)
			for f: Fish in fishes:
				if not f.on: continue
				if float(b["z"]) <= f.pos.z: continue
				var fb: Rect2 = _fish_body_bbox(f)
				if fb.size.x <= 0.0: continue
				var cpt: Vector2 = Vector2(clampf(sp.x, fb.position.x, fb.end.x), clampf(sp.y, fb.position.y, fb.end.y))
				if sp.distance_to(cpt) < rpx: want_soft = true; break
		if want_soft: _soft_n[0] += 1
		# CARRIER. The blur is a weak carrier: at the forty-odd pixels a blossom draws, the mip chain
		# has already blurred it, so even a 1/6 double blur moves about eighteen pixels per blossom and
		# the overlap-gated set renders indistinguishable from crisp. Alpha and contrast move every
		# pixel of the blossom, which is what a legible cue needs. Selected by env so the two carriers
		# are measured against the same gate and the same frame.
		var carrier_alpha: bool = OS.get_environment("FT_CARRIER") == "alpha"
		if carrier_alpha:
			var gated: bool = want_soft and not bool(b["far"])
			var mt2: StandardMaterial3D = b["mat"]
			var base: Color = b["c0"]
			var strv: String = OS.get_environment("FT_CAR_STR")
			var ca: float = float(strv) if strv != "" else 0.55
			if gated:
				var wat := Color(0.637, 0.675, 0.841)
				mt2.albedo_color = Color(lerpf(base.r, wat.r, 1.0 - ca), lerpf(base.g, wat.g, 1.0 - ca), lerpf(base.b, wat.b, 1.0 - ca), base.a * ca)
			else:
				mt2.albedo_color = base
		elif want_soft != bool(b["soft"]):
			b["soft"] = want_soft
			(b["mat"] as StandardMaterial3D).albedo_texture = b["ts"] if want_soft else b["tc"]
		var n: MeshInstance3D = b["n"]
		# FLOWER_SCALE compensation: the bake draws the flower at 1/1.156 of its frame, so the quad grows by the
		# same factor and the apparent size is exactly what it was before the change.
		(n.mesh as QuadMesh).size = Vector2(b["r"] * 2.0 * FLOWER_SCALE, b["r"] * 2.0 * FLOWER_SCALE)
		n.position = Vector3(b["x"], b["y"], b["z"])
		n.rotation = Vector3(b["t0"] + sin(t * 0.4 + b["ph"]) * 0.20, b["t1"] + sin(t * 0.3 + b["ph"] * 3.0) * 0.20, b["rot"])
		if solo_dbg and not solo_printed:
			solo_printed = true
			var sp: Vector2 = cam.unproject_position(n.global_position)
			var vsp: Vector2 = get_viewport().get_visible_rect().size
			var pxr: float = float(b["r"]) * vsp.y / (2.0 * hh * ((CAMZ - float(b["z"])) / CAMZ))
			print("SOLOEXPECT screen=(", sp.x, ", ", sp.y, ") viewport=", vsp, " radius_px=", pxr)
		# A PETAL SEEN EDGE-ON IS A SCRATCH. The two tilt angles can put the quad within ten degrees
		# of the camera axis, and a pale unshaded texture compressed to a tenth of its width reads as
		# a bright line rather than a petal. Fade by the apparent width itself - |n.z| is the cosine
		# between the quad normal and the view - instead of hoping the resting angles miss.
		if b["petal"]:
			var nz: float = absf((n.basis * Vector3(0.0, 0.0, 1.0)).normalized().z)
			(b["mat"] as StandardMaterial3D).albedo_color.a = float(b["a0"]) * smoothstep(0.32, 0.58, nz)
	if OS.get_environment("FT_GATEDBG") != "" and _frame_n % 60 == 0:
		var vsd: Vector2 = get_viewport().get_visible_rect().size
		var line: String = "GATE f%d " % _frame_n
		for fi2 in fishes.size():
			var f2: Fish = fishes[fi2]
			if not f2.on: line += "f%d off " % fi2; continue
			var fb: Rect2 = _fish_body_bbox(f2)
			var nfront: int = 0; var nbox: int = 0; var best: float = 1e9
			for bb in blossoms:
				var spd: Vector2 = cam.unproject_position(Vector3(float(bb["x"]), float(bb["y"]), float(bb["z"])))
				var wd: float = 2.0 * hw * ((CAMZ - float(bb["z"])) / CAMZ) / maxf(vsd.x, 1.0)
				var rpd: float = float(bb["r"]) / maxf(wd, 1e-5)
				var cpt: Vector2 = Vector2(clampf(spd.x, fb.position.x, fb.end.x), clampf(spd.y, fb.position.y, fb.end.y))
				var dd: float = spd.distance_to(cpt)
				if float(bb["z"]) > f2.pos.z: nfront += 1
				if dd < rpd: nbox += 1
				best = minf(best, dd - rpd)
			line += "f%d z=%.2f box=%s front=%d hits=%d bestgap=%.1f  " % [fi2, f2.pos.z, str(fb), nfront, nbox, best]
		print(line)
	if OS.get_environment("FT_SOFTDBG") != "" and int(t * 60.0) % 30 == 0:
		print("SOFTDBG t=", snappedf(t, 0.1), " soft=", _soft_n[0], " total=", blossoms.size())

func _update_balls(dt: float):
	var m: Dictionary = MODES[mode]; var bowl: bool = m.get("bowl", false)
	var g := 1.0 if bowl else 0.35
	for b in balls:
		b["vx"] += (tilt.x * 0.45 * UU * g + sin(t * 0.3 + b["r"] * 40.0) * 0.02 * UU) * dt
		b["vy"] += (tilt.y * 0.45 * UU * g + cos(t * 0.27 + b["r"] * 31.0) * 0.02 * UU + 0.012 * UU) * dt
		for f: Fish in fishes:
			if not f.on: continue
			for off in [0.55, -0.35]:
				var o: Vector3 = f.pos + f.dir * off * f.sc * 2.0
				var dx: float = b["x"] - o.x; var dy: float = b["y"] - o.y; var dz: float = b["z"] - o.z
				var R: float = b["r"] + f.sc * 1.0
				if absf(dz) < R * 0.9:
					var d := sqrt(dx * dx + dy * dy) + 1e-4
					if d < R:
						var k := (R - d) * 14.0
						b["vx"] += dx / d * k * dt * 6.0 + f.dir.x * f.speed * dt * 1.5; b["vy"] += dy / d * k * dt * 6.0 + f.dir.y * f.speed * dt * 1.5
		for o2 in balls:
			if o2 == b: continue
			var dx2: float = b["x"] - o2["x"]; var dy2: float = b["y"] - o2["y"]; var R2: float = b["r"] + o2["r"]; var d22 := dx2 * dx2 + dy2 * dy2
			if d22 < R2 * R2 and absf(b["z"] - o2["z"]) < R2 * 0.6:
				var d2s := sqrt(d22) + 1e-4; var k2 := (R2 - d2s) * 8.0
				b["vx"] += dx2 / d2s * k2 * dt; b["vy"] += dy2 / d2s * k2 * dt
		if down:
			var px: float = b["x"] - pointer_w.x; var py: float = b["y"] - pointer_w.y; var pd := sqrt(px * px + py * py) + 1e-4
			if pd < b["r"] + 0.12:
				var k3: float = (b["r"] + 0.12 - pd) * 10.0; b["vx"] += px / pd * k3 * dt * 5.0; b["vy"] += py / pd * k3 * dt * 5.0
		var bfl := _flow_at(Vector3(b["x"], b["y"], b["z"])); b["vx"] += bfl.x * 1.6 * dt; b["vy"] += bfl.y * 1.6 * dt
		var brp := _ripple_push(Vector3(b["x"], b["y"], b["z"]))
		b["vx"] += brp.x * 0.25 * minf(dt, 0.05) * UU; b["vy"] += brp.y * 0.25 * minf(dt, 0.05) * UU
		var drag := 1.0 - 0.9 * dt; b["vx"] *= drag; b["vy"] *= drag
		b["x"] += b["vx"] * dt; b["y"] += b["vy"] * dt
		if bowl:
			var R3: float = bowl_r * 0.92 - b["r"]; var d3 := sqrt(b["x"] * b["x"] + b["y"] * b["y"])
			if d3 > R3:
				var nx: float = b["x"] / d3; var ny: float = b["y"] / d3; b["x"] = nx * R3; b["y"] = ny * R3
				var vn: float = b["vx"] * nx + b["vy"] * ny
				if vn > 0.0: b["vx"] -= 1.7 * vn * nx; b["vy"] -= 1.7 * vn * ny
		else:
			var pz: float = (CAMZ - b["z"]) / CAMZ
			var lx: float = hw * 0.97 * pz - b["r"] * 0.2; var yt: float = hh * pz - b["r"] * 0.9; var yb: float = -hh * pz + b["r"] * 0.9
			if b["x"] > lx: b["x"] = lx; b["vx"] *= -0.6
			if b["x"] < -lx: b["x"] = -lx; b["vx"] *= -0.6
			if b["y"] > yt: b["y"] = yt; b["vy"] *= -0.6
			if b["y"] < yb: b["y"] = yb; b["vy"] *= -0.6
		b["n"].position = Vector3(b["x"], b["y"], b["z"])

func _update_pellets(dt0: float):
	var dt := minf(dt0, 0.04)
	for p in pellets.duplicate():
		p["age"] += dt
		var n: MeshInstance3D = p["n"]; var b := _bounds(n.position.z)
		var v: Vector3 = p["v"]
		var floor_y: float = b.y + 0.03
		var on_floor: bool = n.position.y <= floor_y + 0.005
		if not on_floor:
			# slow sink toward terminal velocity, with quadratic-ish drag and lazy current drift
			v.y += (-0.30 - v.y) * 1.6 * dt
			v.x += sin(t * 0.9 + p["s"] + n.position.y * 3.0) * 0.05 * dt
			v.z += cos(t * 0.7 + p["s"] * 1.7) * 0.02 * dt
			v.x *= 1.0 - 1.2 * dt; v.z *= 1.0 - 1.5 * dt
		else:
			v.y = 0.0; v.x *= 1.0 - 3.0 * dt; v.z *= 1.0 - 3.0 * dt
			p["floor"] += dt
		# fish wake and suction
		for f: Fish in fishes:
			if not f.on: continue
			var rel: Vector3 = n.position - f.pos
			var dist := rel.length()
			var reach: float = f.sc * 2.6
			if dist < reach:
				var fall := 1.0 - dist / reach
				var rad := rel / (dist + 1e-4)
				v += (rad * 0.9 + f.dir * f.speed * 1.2) * fall * dt * 3.0
				p["w"] += Vector3(rad.y, -rad.x, rad.z) * fall * dt * 12.0
			var mouth := f.pos + f.dir * f.sc * f.mouth_off
			var md := n.position.distance_to(mouth)
			if md < 0.22 and f.dir.dot((n.position - f.pos).normalized()) > 0.3:
				v += (mouth - n.position).normalized() * (0.22 - md) * 4.0 * dt
		var fl := _flow_at(n.position); v.x += fl.x * 2.2 * dt; v.y += fl.y * 2.2 * dt
		# ripple ring push
		var rp := _ripple_push(n.position)
		v.x += rp.x * 0.9 * dt; v.y += rp.y * 0.9 * dt
		# pellet-pellet separation
		for q in pellets:
			if q == p: continue
			var dd: Vector3 = n.position - q["n"].position; var ds := dd.length(); var rr: float = p["r"] + q["r"]
			if ds < rr * 1.6 and ds > 1e-5: v += dd / ds * (rr * 1.6 - ds) * 6.0 * dt
		if v.length() > 0.5: v = v.normalized() * 0.5
		p["v"] = v
		n.position += v * dt
		if n.position.y < floor_y: n.position.y = floor_y
		var wv: Vector3 = p["w"]
		n.rotation += wv * dt * (0.15 if on_floor else 0.6)
		p["w"] = wv * (1.0 - 1.5 * dt)
		# dissolve
		var life: float = maxf(p["floor"] / 9.0, (p["age"] - 22.0) / 8.0)
		if life > 0.0: n.scale = p["base"] * clampf(1.0 - life, 0.0, 1.0)
		if life >= 1.0: n.queue_free(); pellets.erase(p)

func _eat(f: Fish, p: Dictionary):
	p["n"].queue_free(); pellets.erase(p); f.pulse = 1.0; fed += 1
	_spawn_ripple(f.pos + f.dir * f.sc * f.mouth_off, 0.55)
	say("Nom. Fed " + str(fed), 1.2)

func _mi_aabb_x(n: Node, x0: Array, x1: Array) -> void:
	if n is MeshInstance3D:
		var mi: MeshInstance3D = n
		var a: AABB = mi.get_aabb()
		for i in 8:
			var sp: Vector2 = cam.unproject_position(mi.global_transform * a.get_endpoint(i))
			x0[0] = minf(x0[0], sp.x); x1[0] = maxf(x1[0], sp.x)
	for c in n.get_children():
		_mi_aabb_x(c, x0, x1)

func _mi_aabb_xy(n: Node, x0: Array, x1: Array, y0: Array, y1: Array) -> void:
	if n is MeshInstance3D:
		var mi: MeshInstance3D = n
		var a: AABB = mi.get_aabb()
		for i in 8:
			var sp: Vector2 = cam.unproject_position(mi.global_transform * a.get_endpoint(i))
			x0[0] = minf(x0[0], sp.x); x1[0] = maxf(x1[0], sp.x)
			y0[0] = minf(y0[0], sp.y); y1[0] = maxf(y1[0], sp.y)
	for c in n.get_children():
		_mi_aabb_xy(c, x0, x1, y0, y1)

func _fish_body_bbox(f: Fish) -> Rect2:
	# THE CUE ANCHORS TO THE BODY, NOT THE FISH. The whole-fish box is mostly tail fan, which is the
	# largest thing on screen and the least important to see through, so fading against it softened
	# blossoms that cover nothing but water. The body mesh is the shape a viewer reads as the animal.
	var x0: Array = [1e9]; var x1: Array = [-1e9]; var y0: Array = [1e9]; var y1: Array = [-1e9]
	_mi_aabb_xy(f.body, x0, x1, y0, y1)
	if x1[0] < x0[0]: return Rect2()
	return Rect2(x0[0], y0[0], x1[0] - x0[0], y1[0] - y0[0])

func _fish_screen_bbox(f: Fish) -> Rect2:
	var x0: Array = [1e9]; var x1: Array = [-1e9]; var y0: Array = [1e9]; var y1: Array = [-1e9]
	_mi_aabb_xy(f.node, x0, x1, y0, y1)
	if x1[0] < x0[0]: return Rect2()
	return Rect2(x0[0], y0[0], x1[0] - x0[0], y1[0] - y0[0])

func _fish_ext(f: Fish) -> Vector2:
	# The drawn extent of the fish THIS frame, in world units, measured from the real mesh
	# geometry: the rest AABB corners of every mesh instance, each also tested displaced along the
	# mesh's own z by the current spine chain, which is the axis the fin shader bends. A synthetic
	# sample of the fan underestimated it by about 40 px at a turn and the fan clipped the edge.
	var vs: Vector2 = get_viewport().get_visible_rect().size
	var cx: float = cam.unproject_position(f.pos).x
	_ext_walk_lo[0] = 1e9; _ext_walk_hi[0] = -1e9
	var mc := 0.0
	for i in f.chain.size(): mc = maxf(mc, absf(f.chain[i]))
	_ext_walk(f.node, mc)
	var lo: float = _ext_walk_lo[0]; var hi: float = _ext_walk_hi[0]
	if lo > hi: return Vector2(0.0, 0.0)
	# world units, the same units _fish_half_w returns: pixels times the world width of one
	# pixel at this depth. Mixing frame fractions with world units here made the split constraint
	# about ten times too tight, which let the pair overlap again.
	var wscale: float = (2.0 * hw * (CAMZ - f.pos.z) / CAMZ) / maxf(vs.x, 1.0)
	return Vector2((cx - lo) * wscale, (hi - cx) * wscale)

var _ext_walk_lo := [1e9]
var _ext_walk_hi := [-1e9]

func _ext_walk(n: Node, mc: float) -> void:
	if n is MeshInstance3D:
		var mi: MeshInstance3D = n
		var a: AABB = mi.get_aabb()
		for i in 8:
			for dz in [-mc, 0.0, mc]:
				var sp: Vector2 = cam.unproject_position(mi.global_transform * (a.get_endpoint(i) + Vector3(0.0, 0.0, dz)))
				_ext_walk_lo[0] = minf(_ext_walk_lo[0], sp.x); _ext_walk_hi[0] = maxf(_ext_walk_hi[0], sp.x)
	for c in n.get_children():
		_ext_walk(c, mc)

func _fish_half_w(f: Fish) -> float:
	var x0: Array = [1e9]; var x1: Array = [-1e9]
	_mi_aabb_x(f.node, x0, x1)
	if x1[0] < x0[0]: return 0.0
	var vs: Vector2 = get_viewport().get_visible_rect().size
	var pzc: float = (CAMZ - f.pos.z) / CAMZ
	return (x1[0] - x0[0]) * 0.5 * (2.0 * hw * pzc) / maxf(vs.x, 1.0)

# THE TWO HOLDS, EACH IN ONE PLACE (Dec 14 04:1x). The region and the axis were applied at points in the step that later stages
# could move - the flow term re-normalises the direction after the clamps and the integration moves the position after them -
# which is this lane's most repeated defect. They are functions now and they are called last.
func _hold_pos(f: Fish) -> void:
	if f.region.z > 0.0:
		f.pos.x = clampf(f.pos.x, f.region.x - f.region.z, f.region.x + f.region.z)
		f.pos.y = clampf(f.pos.y, f.region.y - f.region.w, f.region.y + f.region.w)
	if f.zhold != 0.0:
		f.pos.z = clampf(f.pos.z, f.zhold - f.zslack, f.zhold + f.zslack)

func _hold_axis(f: Fish) -> void:
	# SIDE-ON IN THE CAMERA PLANE, FACING RIGHT (Dec 14 04:1x). Main looked at the reference and corrected his own instruction:
	# both fish face right there and the composition works from pose and size, not from opposed directions. The axis is held in
	# the camera plane AND to a facing, which costs the ability to turn around - stated, because it is a real cost.
	if f.region.z <= 0.0: return
	for i in 2:
		f.dir.x = maxf(f.dir.x, 0.25)
		f.dir.y = clampf(f.dir.y, -f.tilt, f.tilt)
		f.dir.z = clampf(f.dir.z, -f.ztilt, f.ztilt)
		f.dir = f.dir.normalized()

func _step(f: Fish, dt: float):
	if dbg:
		var ix := fishes.find(f)
		if ix == 0: f.pos = Vector3(0.0, 0.42, 0.0); f.dir = Vector3(-1, 0, 0.0)
		elif ix == 1: f.pos = Vector3(0.0, -0.38, 0.0); f.dir = Vector3(1, 0, 0.0)
		else: f.pos = Vector3(9, 9, 0)
		f.startle = 0.0; f.speed = maxf(f.speed, 0.35); f.quat = _basis_for(f.dir).get_rotation_quaternion()
	# PER-FISH REGION (Dec 14 02:2x). The station was an INITIAL position and _step overwrote it, which a single frame
	# certified and a time check killed. The region is applied EVERY FRAME, after the path has had its say, so there is no
	# frame at which the fish is outside it - the acceptance test is "never leaves its region", not "is at its centre".
	# THE REGION IS APPLIED AT THE END OF THE STEP (Dec 14 04:1x). It used to run before the integration, so every frame ended
	# with the fish 0.004 to 0.005 world units outside its own boundary on all three axes - a constant overshoot that made the
	# read-back sit outside the region and cost the body point seven pixels of the upper third. _hold_pos is called after the
	# position is integrated, so the last thing that touches the position is the boundary itself.

	var prev_pos: Vector3 = f.pos
	if _pert > 0.0 and not _pert_done and t >= _pert_t:
		_pert_done = true
		_pert_apply()
	var desired := Vector3.ZERO
	var want := 0.2
	var m: Dictionary = MODES[mode]; var bowl: bool = m.get("bowl", false)
	f.tt -= dt
	f.pulse = maxf(0.0, f.pulse - dt * 2.5)
	f.wake_t -= dt
	if f.wake_t <= 0.0 and f.speed > 0.42 and not dbg:
		f.wake_t = 0.7; _spawn_ripple(f.pos - f.dir * f.sc * 0.8, 0.32)
	if f.pending > 0.0:
		f.pending -= dt
		if f.pending <= 0.0 and f.startle <= 0.0:
			f.startle = 0.7; f.flee = (f.pos - f.pend_from); f.flee.z = rng.randf_range(-0.2, 0.2)
			if f.flee.length() < 0.01: f.flee = Vector3(1, 0.2, 0)
			f.flee = f.flee.normalized(); f.pulse = 0.5
	var mouth := f.pos + f.dir * f.sc * f.mouth_off
	var pel = null; var pd := 1e9
	for p in pellets:
		var d: float = p["n"].position.distance_to(f.pos)
		if d < pd: pd = d; pel = p
	var bb := _bounds(f.pos.z)
	var pzs: float = (CAMZ - f.pos.z) / CAMZ
	# THE FISH'S SWIM BOUND MUST NOT BE DERIVED FROM ITS OWN FIN (Dec 13 10:4x). _fish_ext measures the DRAWN extent
	# from the live mesh every frame, and bb.x below subtracts it, so the caudal's geometry sets how far the fish may
	# travel: measured half_w 0.559..0.818 over fourteen sampled frames, a 46 per cent swing from the fan's pose and
	# animation alone, which moves bb.x between 0.44 and 1.19. Changing the fan therefore moves the whole animal, which
	# is what made the body-only silhouette differ between builds (2340 px at bbox 159x74 against 2986 at 124x66 with the
	# camera proven fixed). FT_EXTFIX replaces it with a constant envelope scaled to the fish, so the fin no longer feeds
	# back into the path. Unset, the code is the shipped behaviour to the digit.
	var ext: Vector2 = _fish_ext(f)
	var hw_est: float = maxf(ext.x, ext.y)
	if OS.get_environment("FT_EXTFIX") != "":
		hw_est = f.sc * EXT_K
	bb.x = maxf(hw * pzs - hw_est, 0.0)
	if OS.get_environment("FT_DBG") != "" and int(t * 60.0) % 120 == 0:
		print("DBG half_w=", hw_est, " hw*pz=", hw * pzs, " bb.x=", bb.x, " pos.x=", f.pos.x, " sc=", f.sc)
	if not bool(MODES[mode].get("bowl", false)): bb.y = maxf(bb.y, -hh * 0.52 * (CAMZ - f.pos.z) / CAMZ)
	if f.startle > 0.0:
		f.startle -= dt; desired = f.flee; want = 0.25 + 0.9 * (f.startle / 1.2)
	elif pel != null and pd < 2.2:
		desired = pel["n"].position - f.pos; want = 0.45 if pd > 0.4 else 0.3
		if mouth.distance_to(pel["n"].position) < 0.12: _eat(f, pel)
	elif down and f == lead:
		desired = pointer_w - f.pos; var dd := desired.length(); want = clampf(dd * 0.9, 0.05, 0.55)
	else:
		f.act_t -= dt
		if f.act_t <= 0.0:
			var r := rng.randf()
			f.coast = false
			if r < 0.22: f.act = 1; f.act_t = rng.randf_range(0.4, 0.8)   # burst
			elif r < 0.42: f.act = 2; f.act_t = rng.randf_range(1.5, 3.5)  # glide
			elif r < 0.55: f.act = 5; f.act_t = rng.randf_range(1.0, 2.2); f.coast = true  # coast, no tail beat
			elif r < 0.70: f.act = 3; f.act_t = rng.randf_range(1.2, 3.0)  # hover, fins fan
			elif r < 0.82: f.act = 4; f.act_t = rng.randf_range(0.6, 1.0); f.target = f.pos + (Basis(Vector3.UP, rng.randf_range(1.8, 2.6) * (1 if rng.randf() < 0.5 else -1)) * f.dir) * 0.7  # pivot
			else: f.act = 0; f.act_t = rng.randf_range(2.0, 4.0)
			f.follow = null
			if rng.randf() < 0.3:
				var o: Fish = fishes[rng.randi() % fishes.size()]
				if o != f and o.on: f.follow = o
		if (f.tt <= 0.0 or f.pos.distance_to(f.target) < 0.15) and not (_pert_done and _pert_hold):
			var rx: float = bowl_r * 0.6 if bowl else bb.x
			f.target = Vector3(rng.randf_range(-rx, rx), rng.randf_range(bb.y if not bowl else -bowl_r * 0.6, bb.z if not bowl else bowl_r * 0.6), rng.randf_range(-0.4, 0.4)); f.tt = rng.randf_range(3.0, 7.0)
			# THE INTENTION IS BAND-LIMITED (Dec 18). A dead zone is only a comfort band if the fish's own path target
			# is inside it: with the target drawn across the whole tank the fish would live outside the band being
			# pulled back, which is the pinning again with extra steps. The draw is unchanged; the point is clamped
			# into the band around the station.
			if f.region.z > 0.0 and f.band > 0.0 and not bowl:
				var to_t := Vector2(f.target.x - f.station.x, f.target.y - f.station.y)
				if to_t.length() > f.band: to_t = to_t.normalized() * f.band
				f.target = Vector3(f.station.x + to_t.x, f.station.y + to_t.y, f.target.z)
		desired = f.target - f.pos
		if f.follow != null and f.follow.on:
			desired = f.follow.pos - f.pos; want = 0.28
			if desired.length() < 0.45: desired = f.follow.dir; want = 0.2
		elif balls.size() > 0:
			for b in balls:
				var bp: Vector3 = b["n"].position
				if bp.distance_to(f.pos) < 0.9 and f.act != 1:
					desired = bp - f.pos; want = 0.12; f.curious = 1.0; break
		if f.act == 1: want = 0.75 * f.pers
		elif f.act == 2: want = 0.14 * f.pers
		elif f.act == 3: want = 0.015
		elif f.act == 4: desired = f.target - f.pos; want = 0.06
		elif f.act == 5: want = 0.1 * f.pers
		else: want *= f.pers
		# weighted flocking intentions: cohesion and alignment, softly
		var cs := Vector3.ZERO; var al := Vector3.ZERO; var cn := 0
		for o: Fish in fishes:
			if o != f and o.on and o.pos.distance_to(f.pos) < 1.8: cs += o.pos; al += o.dir; cn += 1
		if cn > 0 and f.act != 4:
			var cdir: Vector3 = cs / cn - f.pos
			desired = desired.normalized() + (cdir.normalized() * 0.2 if cdir.length() > 1.1 else Vector3.ZERO) + (al / cn).normalized() * 0.12
		for o: Fish in fishes:
			if o == f or not o.on: continue
			var d: float = o.pos.distance_to(f.pos)
			if d < 1.0: desired = desired.normalized() + (f.pos - o.pos).normalized() * (1.0 - d) * 2.2
	if bowl:
		var R := bowl_r * 0.78; var l := Vector2(f.pos.x, f.pos.y).length()
		if l > R * 0.7: desired += Vector3(-f.pos.x, -f.pos.y, 0).normalized() * (l / R - 0.6) * 3.0
	else:
		if f.pos.x > bb.x: desired.x -= 1.5
		if f.pos.x < -bb.x: desired.x += 1.5
		if f.pos.y > bb.z: desired.y -= 1.5
		if f.pos.y < bb.y: desired.y += 1.5
	# one dominant near fish and a second, smaller, distant presence
	var ix2: int = fishes.find(f)
	# the depth station is where the size ratio comes from, and the split owns the lateral axis.
	# the bowl is its own scene with its own depth range, so it keeps the stations it had.
	var zt2: float = NEAR_Z if not bowl else BACK_Z + 1.0
	# ix2 != 0, not ix2 == 1: the dark mode runs a THIRD fish (index 2) on the far station, and narrowing this to
	# index 1 left that fish steering at BACK_Z+1 instead of its own -1.05. Caught before landing.
	if ix2 != 0: zt2 = FAR_Z if not bowl else -1.05
	# THE STATION SPRING (Dec 18). Two measured defects, one replacement:
	#  (1) THE PULL AND THE CLAMP DESCRIBED DIFFERENT PLACES. The pull was computed from bb/hh -
	#      (bb.x*0.75, -0.02*hh) for the moor and (-bb.x*0.75, -0.35*hh) for the pale - while the clamp that
	#      actually holds the fish came from the region. The moor's target (+0.45, -0.03) is outside its own
	#      region (x -1.00..-0.10, y -1.77..-0.93); the pale's target (-0.45, -0.41) is outside its region
	#      (x 0.05..0.35, y 0.94..1.30) and on the opposite side in x. So each fish was driven at full strength
	#      toward a point its own clamp forbids, arrived at the boundary and stayed there. Measured on the 17 Dec
	#      tip over 60 s at the 390x844 frame: the moor's x was -0.100, its region's right edge, on 117 of 117
	#      samples, and the pale stood at (0.350, 0.940), one corner of its region, on 117 of 117 - a fixed pose,
	#      which also means the old acceptance test passed on a fish that was not swimming.
	#  (2) THE MAGNITUDE WAS THROWN AWAY. hz.normalized() discarded the only quantity that scaled with the error,
	#      so a fish a millimetre from its station and a fish two world units away produced identical steering.
	# The station now comes FROM the region, so the two mechanisms cannot disagree again. The pull is a spring with
	# a dead zone: nothing inside the band, a command that grows with the overshoot outside it, damped against the
	# fish's own closing speed so the approach cannot overshoot into the far side. The region clamp is untouched and
	# still runs last - it is now what its comment always claimed, the catch for a startle burst.
	# the bowl keeps its own depth stations: its fish inherit the tank's region from the one build block, so keying this
	# on region.z alone moved them from -1.05 to the tank's -7.8. Caught by comparing the bowl against the base.
	var zst: float = f.station.z if (f.region.z > 0.0 and not bowl) else zt2
	# the bowl and unregioned fish keep the legacy pull; a region fish in the tank has the spring instead
	if f.region.z <= 0.0 or bowl:
		if ix2 == 0:
			desired.x += (bb.x * 0.75 - f.pos.x) * 0.5
			desired.y += (-0.02 * hh - f.pos.y) * 0.5
		else:
			desired.x += (-bb.x * 0.75 - f.pos.x) * 0.5
			desired.y += (-0.35 * hh - f.pos.y) * 0.5
	# separate normalisation: a horizontal unit intention and a depth unit intention, each
	# weighted, so the depth term cannot be annihilated by the size of the lateral one
	var hz := Vector3(desired.x, desired.y, 0.0)
	if hz.length() < 1e-5: hz = Vector3(1.0, 0.0, 0.0)
	hz = hz.normalized()
	var ze: float = zst - f.pos.z
	var zu: float = clampf(ze * STEER_Z_GAIN, -1.0, 1.0)
	desired = Vector3(hz.x * STEER_H, hz.y * STEER_H, zu * STEER_Z)
	if absf(ze) > STEER_Z_SETTLE: want = maxf(want, 0.42)
	desired = desired.normalized(); desired.y = clampf(desired.y, -0.7, 0.7); desired = desired.normalized()
	var old := f.dir
	var turn_rate := 2.2 if f.startle <= 0.0 else 6.0
	if f.act == 4 and f.startle <= 0.0: turn_rate = 4.5
	f.dir = f.dir.lerp(desired, clampf(dt * turn_rate, 0.0, 1.0)).normalized()
	# SIDE-ON ATTITUDE (Dec 14 02:4x). Both fish presented as VERTICAL objects because the path's desired direction can
	# carry a large y component, and no amount of placement makes a vertical object read as the reference. The body axis is
	# held near horizontal with a slight tilt, which is how the reference reads: a fish seen from the side, fan trailing behind.
	# SIDE-ON IN THE CAMERA PLANE (Dec 14 04:0x). Two clamps, applied to the NORMALISED axis so neither survives only until the
	# next renormalise, and the x component carries whatever the other two leave.
	f.dir.y = clampf(f.dir.y, -f.tilt, f.tilt)
	f.dir.z = clampf(f.dir.z, -f.ztilt, f.ztilt)
	f.dir = f.dir.normalized()
	f.dir.y = clampf(f.dir.y, -f.tilt, f.tilt)
	f.dir.z = clampf(f.dir.z, -f.ztilt, f.ztilt)
	f.dir = f.dir.normalized()
	var turn := old.cross(f.dir).y / maxf(dt, 0.001)
	f.bend = lerpf(f.bend, clampf(turn * 0.12, -0.35, 0.35), clampf(dt * 4.0, 0.0, 1.0))
	f.speed = lerpf(f.speed, want, clampf(dt * 2.0, 0.0, 1.0))
	var flow := _flow_at(f.pos) + _ripple_push(f.pos) * 0.5
	f.pos += f.dir * f.speed * dt + Vector3(flow.x, flow.y, 0.0) * 0.55 * dt
	if flow.length() > 0.05:
		f.dir = (f.dir + Vector3(flow.x, flow.y, 0.0) * 1.6 * dt).normalized()
	# THE STATION SPRING, IN POSITION SPACE, AND WHY IT CANNOT BE A STEERING DIRECTION (Dec 18). _hold_axis forces
	# f.dir.x >= 0.25 on every frame, so a region fish can only ever swim RIGHT: any x region is a one-way door to its
	# right boundary, and that is where both fish were measured sitting (the moor at x -0.100, its region's right edge,
	# on 117 of 117 samples over 60 s). A spring expressed as a direction is powerless against that: it asks the fish
	# to face left and the facing clamp refuses, which is why the first version of this fix still measured x pinned at
	# -0.100 with the spring commanding 0.99. So the spring acts on the position it is meant to hold, as a damped
	# second-order response: acceleration toward the station proportional to the overshoot beyond the band, minus a
	# term proportional to the fish's OWN velocity, which is what stops the return overshooting into the far side.
	# The pose is untouched - the fish keeps facing right while it slides back, which is what a hovering fish does.
	# _hold_pos still runs last, as the catch for a startle burst, exactly as the file's own comment at 2355 asks.
	# NOT THE BOWL: the bowl is its own scene with its own depth range and its fish inherit the tank's region from the
	# one build block, so a spring keyed on region.z would drag them to the tank's stations. The bowl keeps the old
	# steering path and the region clamp it already had.
	if f.region.z > 0.0 and not bowl and not ft_nospr:
		var ex: float = f.station.x - f.pos.x
		var ey: float = f.station.y - f.pos.y
		var ed: float = sqrt(ex * ex + ey * ey)
		if ed > f.band:
			var over: float = ed - f.band
			var ux: float = ex / maxf(ed, 1e-6)
			var uy: float = ey / maxf(ed, 1e-6)
			f.sprv += Vector2(ux * ST_ACC * over, uy * ST_ACC * over) * dt
			f.sprv -= Vector2(f.vel.x, f.vel.y) * (ST_DAMP * dt)
			f.sprv = f.sprv.limit_length(ST_VMAX)
			f.pos.x += f.sprv.x * dt
			f.pos.y += f.sprv.y * dt
		else:
			f.sprv = f.sprv.lerp(Vector2.ZERO, clampf(dt * 6.0, 0.0, 1.0))
		f.spr = clampf(f.sprv.length() / ST_VMAX, 0.0, 1.0)
	_hold_pos(f)
	_hold_axis(f)
	# THE FISH'S OWN VELOCITY, from the position the last step left, smoothed because one step's difference is noisy
	# at a turn. The spring's damping term is a function of this and nothing else.
	f.vel = f.vel.lerp((f.pos - prev_pos) / maxf(dt, 1e-4), clampf(dt * 8.0, 0.0, 1.0))
	f.phase += dt * (1.6 + f.speed * 8.0) * (0.15 if f.coast else 1.0)
	f.idle = lerpf(f.idle, 1.0 if f.speed < 0.12 else 0.0, clampf(dt * 2.0, 0.0, 1.0))
	f.curious = maxf(0.0, f.curious - dt * 0.5)
	f.amp = lerpf(f.amp, (0.01 if f.coast else 0.03) + 0.17 * clampf(f.speed / 0.6, 0.0, 1.0), clampf(dt * 3.0, 0.0, 1.0))
	var target_q := _basis_for(f.dir).get_rotation_quaternion()
	f.quat = f.quat.slerp(target_q, clampf(dt * 5.0, 0.0, 1.0))
	var tgt := Vector3.ZERO; var has := false
	if down and f != lead: tgt = pointer_w; has = true
	elif pel != null and pd < 2.2: tgt = pel["n"].position; has = true
	elif f.follow != null: tgt = f.follow.pos; has = true
	else:
		var bd := 1.2
		for b in balls:
			var bp: Vector3 = b["n"].position; var dd2 := bp.distance_to(f.pos)
			if dd2 < bd: bd = dd2; tgt = bp; has = true
		if not has:
			for o: Fish in fishes:
				if o != f and o.on and o.pos.distance_to(f.pos) < 1.4: tgt = o.pos; has = true; break
	if has:
		var ll: Vector3 = f.node.global_transform.affine_inverse() * tgt
		var want_look := Vector3(-ll.x, ll.y, -ll.z).normalized()
		f.look = f.look.lerp(want_look, clampf(dt * 6.0, 0.0, 1.0)).normalized()
	else:
		f.look = f.look.lerp(Vector3(0.0, 0.0, 1.0), clampf(dt * 2.0, 0.0, 1.0)).normalized()
	for em in f.eyes:
		var sdz: float = em.get_shader_parameter("uOut").z
		em.set_shader_parameter("uLook", Vector3(f.look.x, f.look.y, f.look.z * sdz if false else f.look.z))
	f.roll = lerpf(f.roll, clampf(-f.bend * 1.6, -0.5, 0.5) + sin(f.phase * 0.5 + f.seed) * 0.07 * (0.4 + f.idle), clampf(dt * 5.0, 0.0, 1.0))
	var pitch := sin(t * 0.7 + f.seed) * 0.06 + (0.12 if f.curious > 0.0 else 0.0)
	var bz := Basis(f.quat) * Basis(Vector3(1, 0, 0), f.roll) * Basis(Vector3(0, 0, 1), pitch)
	f.node.global_transform = Transform3D(bz.scaled(Vector3.ONE * f.sc), f.pos + Vector3(0, sin(t * 1.1 + f.seed) * 0.01 * f.idle, 0))
	# 14-point chain spine: each point follows the one ahead, the tail more loosely
	for i in 14:
		var u := float(i) / 13.0
		var wave := sin(f.phase - u * 5.5) * f.amp * 1.25 * (0.10 + 0.90 * u * u)
		var bd := f.bend * 2.0 * (0.2 * u + 0.8 * u * u)
		var tg := wave + bd
		if i > 0: tg = lerpf(tg, f.chain[i - 1] * (1.0 + 0.5 * u), 0.25)
		f.chain[i] = lerpf(f.chain[i], tg, clampf(dt * (30.0 - 18.0 * u), 0.0, 1.0))
	for mt in f.mats:
		mt.set_shader_parameter("uChain", f.chain)
		mt.set_shader_parameter("uT", t); mt.set_shader_parameter("uPhase", f.phase); mt.set_shader_parameter("uAmp", f.amp)
		mt.set_shader_parameter("uBend", f.bend); mt.set_shader_parameter("uLimp", f.idle); mt.set_shader_parameter("uShim", f.seed + t)
	if f.body_mat: f.body_mat.set_shader_parameter("uPulse", f.pulse)
	# hard clamp: the steering box is a target, not a limit, and a burst or a startle can carry the
	# fish past it. Bound the CENTRE so the whole animal, fins included, stays inside the frame.
	# measured AFTER the pose is set, so the extent is the one the renderer will draw: measuring
	# it before the pose update left a one-frame lag, and the fan can open 50 px in a frame
	# A REGION IS AUTHORITATIVE (Dec 14 04:0x). This guard runs after the region and pinned both axes - x collapsed to a single
	# point once the envelope exceeded the frame half-width, and y capped at hh*0.20*pzc which forbids the upper third at every
	# depth - so every region this lane set was decoration. A fish with a hand-set region keeps it; the guard is for the rest.
	if not dbg and not bowl and f.region.z <= 0.0:
		var pzc: float = (CAMZ - f.pos.z) / CAMZ
		var ext2: Vector2 = _fish_ext(f)
		# SECOND COUPLING SITE (Dec 13 10:5x). The hard clamp below moves f.pos.x using the DRAWN extent, so the fan
		# sets where the fish is allowed to be - the same defect as bb.x, at the other end of the step. Under FT_EXTFIX
		# the clamp uses the same constant envelope, symmetrically, so no part of the fin geometry can move the animal.
		if OS.get_environment("FT_EXTFIX") != "":
			var ce: float = f.sc * EXT_K
			ext2 = Vector2(ce, ce)
		var xl: float = maxf(hw * pzc - maxf(ext2.x, ext2.y), 0.0)
		# hard lateral split: the near fish owns the left of the tank, the far fish the right, so
		# their paths can never cross even when the steering pulls them together
		# the split constrains the SILHOUETTE's inner edge, not the body origin: a fish that turns
		# side-on swings its fan up to 150 px past its own centre, which is what let the pair cross
		var fw: float = maxf(ext2.x, ext2.y)
		var vsp: Vector2 = get_viewport().get_visible_rect().size
		# open water, stated in PIXELS and converted at each fish's own depth: 28 px between the
		# outer silhouette and the frame edge, and 28 px between the two silhouettes (14 px each
		# side). The old inner gap was 0.015 of the tank half-width, about 3 px, which is why the
		# pair could touch even with a correct bound on each fish.
		var gap: float = 14.0 * (2.0 * hw * pzc) / maxf(vsp.x, 1.0)
		var xm2: float = 28.0 * (2.0 * hw * pzc) / maxf(vsp.x, 1.0)
		xl = maxf(xl - xm2, 0.0)   # guard = touch minus 28 px of open water
		if fishes.find(f) == 1:
			# the pearl owns the left, so its RIGHT edge is what has to stay left of the gap
			var hi1: float = -gap - ext2.y
			f.pos.x = clampf(f.pos.x, -xl, maxf(hi1, -xl))
		else:
			# the moor owns the right, so its LEFT edge is what has to stay right of the gap
			var lo1: float = gap + ext2.x
			f.pos.x = clampf(f.pos.x, minf(lo1, xl), xl)
		f.pos.y = clampf(f.pos.y, -hh * 0.60 * pzc, hh * 0.20 * pzc)
		f.node.global_transform.origin.x = f.pos.x



func _ft_sep():
	var a: Array = []
	for f: Fish in fishes:
		if f.on: a.append(f)
	if a.size() < 2: return
	for i in a.size():
		for j in range(i + 1, a.size()):
			var p: Fish = a[i]
			var q: Fish = a[j]
			if absf(q.pos.z - p.pos.z) > 0.6: continue
			var dx: float = q.pos.x - p.pos.x
			var dy: float = q.pos.y - p.pos.y
			if absf(dy) > ft_sep * 0.9: continue
			var adx: float = absf(dx)
			if adx >= ft_sep: continue
			var need: float = (ft_sep - adx) * 0.5
			var sgn: float = 1.0 if dx >= 0.0 else -1.0
			var bb: Vector3 = _bounds(0.0)
			if absf(p.pos.x - sgn * need) < bb.x: p.pos.x -= sgn * need
			if absf(q.pos.x + sgn * need) < bb.x: q.pos.x += sgn * need

var _dumped := false

var _bdumped := false
# DEPTH CUE INSTRUMENT (Dec 12 14:14): dumps every blossom's depth, its screen centre and its screen
# radius, so the near and far thirds of the field can be measured on the real depth coordinate rather
# than on a size proxy, which would move with the viewport.
func _bdump() -> void:
	if OS.get_environment("FT_BDUMP") == "": return
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	for b in blossoms:
		var nd: MeshInstance3D = b["n"]
		if nd == null or not nd.visible: continue
		var p0: Vector3 = nd.global_position
		var p1: Vector3 = p0 + cam.global_transform.basis.x * float(b["r"])
		var s0 := cam.unproject_position(p0)
		var s1 := cam.unproject_position(p1)
		print("BD %.4f %.1f %.1f %.1f %.3f" % [float(b["z"]), s0.x, s0.y, s0.distance_to(s1), float(b["mat"].albedo_color.a)])

func _dump_tree(n: Node, depth: int) -> void:
	var pad := "  ".repeat(depth)
	if n is MeshInstance3D:
		var mi: MeshInstance3D = n
		var sc: int = mi.mesh.get_surface_count() if mi.mesh else 0
		var mo: String = "none"
		if mi.material_override:
			mo = mi.material_override.get_class()
			if mi.material_override is ShaderMaterial:
				var sh: Shader = (mi.material_override as ShaderMaterial).shader
				mo += " shader=" + (sh.resource_path if sh else "null")
		print("DUMP %s%s surfaces=%d override=%s" % [pad, mi.name, sc, mo])
		for i in sc:
			var m: Material = mi.mesh.surface_get_material(i) if mi.mesh else null
			var d: String = "null"
			if m:
				d = m.get_class()
				if m is ShaderMaterial:
					var sh2: Shader = (m as ShaderMaterial).shader
					d += " shader=" + (sh2.resource_path if sh2 else "null")
			print("DUMP %s    surface[%d] = %s" % [pad, i, d])
	else:
		if depth <= 2:
			print("DUMP %s%s (%s)" % [pad, n.name, n.get_class()])
	for c in n.get_children():
		_dump_tree(c, depth + 1)

func _ft_row():
	for fi in fishes.size():
		var f = fishes[fi]
		if not f.on: continue
		var X: Transform3D = f.body.global_transform if f.body != null else f.node.global_transform
		var x0: float = 1e9; var y0: float = 1e9; var x1: float = -1e9; var y1: float = -1e9
		for k in 11:
			var si: float = 0.02 + 0.096 * float(k)
			var idx: int = mini(int(round(si * 13.0)), 12)
			var fan: float = clampf((si - 0.58) / 0.40, 0.0, 1.0)
			var zr: float = 0.10 + 0.34 * fan
			for zi in [-1.0, 0.0, 1.0]:
				var pt: Vector3 = X * Vector3(-0.48 + 0.96 * si, 0.0, f.chain[idx] + zr * float(zi))
				var sp: Vector2 = cam.unproject_position(pt)
				x0 = minf(x0, sp.x); x1 = maxf(x1, sp.x); y0 = minf(y0, sp.y); y1 = maxf(y1, sp.y)
		var c: Vector2 = cam.unproject_position(f.pos)
		ft_lf.store_string(("%.4f,%d,%s,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.4f" + String.chr(10)) % [t, fi, f.kind, x0, y0, x1, y1, c.x, c.y, f.sc])
