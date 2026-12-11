import sys, os, shutil

d = os.path.expanduser(sys.argv[1]); fsf = sys.argv[2]; sep = sys.argv[3]
if os.path.exists(d):
    shutil.rmtree(d)
shutil.copytree(os.path.expanduser('~/godot/fishp'), d)
p = os.path.join(d, 'main.gd')
s = open(p).read()

s = s.replace("\trng.randomize()",
              "\trng.randomize()\n\tif OS.get_environment(\"FT_SEED\") != \"\": rng.seed = int(OS.get_environment(\"FT_SEED\"))", 1)
s = s.replace("var hh := 1.1647",
              "var ft_lf: FileAccess = null\nvar ft_warp: int = 0\nvar ft_fs: float = 0.0\nvar ft_sep: float = 0.0\nvar ft_dir: String = \"\"\nvar ft_shots: Array = []\nvar ft_fr: int = 0\nvar hh := 1.1647", 1)
s = s.replace("\t_set_mode(0)\n",
              "\t_set_mode(0)\n"
              "\tif OS.get_environment(\"FT_MODE\") != \"\": _set_mode(int(OS.get_environment(\"FT_MODE\")))\n"
              "\tft_warp = int(OS.get_environment(\"FT_WARP\"))\n"
              "\tft_fs = float(OS.get_environment(\"FT_FS\"))\n"
              "\tft_sep = float(OS.get_environment(\"FT_SEP\"))\n"
              "\tft_dir = OS.get_environment(\"FT_SHOT\")\n"
              "\tfor q in OS.get_environment(\"FT_SHOTS\").split(\",\"):\n"
              "\t\tif q != \"\": ft_shots.append(float(q))\n"
              "\tif ft_fs > 0.0:\n"
              "\t\tfor f: Fish in fishes: f.sc = ft_fs\n"
              "\tvar lg := OS.get_environment(\"FT_LOG\")\n"
              "\tif lg != \"\": ft_lf = FileAccess.open(lg, FileAccess.WRITE)\n", 1)

warp_old = "func _process(dt: float):\n\tt += dt"
warp_new = (
    "func _process(dt: float):\n"
    "\tif ft_warp > 0:\n"
    "\t\tvar wn: int = ft_warp\n"
    "\t\tft_warp = 0\n"
    "\t\tfor i in range(wn):\n"
    "\t\t\tt += 1.0 / 60.0\n"
    "\t\t\tfor f: Fish in fishes:\n"
    "\t\t\t\tif f.on: _step(f, 1.0 / 60.0)\n"
    "\t\t\tif ft_sep > 0.0: _ft_sep()\n"
    "\t\t\t_update_pellets(1.0 / 60.0); _update_blossoms(1.0 / 60.0); _update_balls(1.0 / 60.0)\n"
    "\t\t\tif ft_lf != null: _ft_row()\n"
    "\t\tif ft_lf != null: ft_lf.close()\n"
    "\tt += dt"
)
assert warp_old in s
s = s.replace(warp_old, warp_new, 1)

shot_anchor = '\twater_mat.set_shader_parameter("uTilt", tilt)\n\nfunc _update_post'
shot_block = (
    '\twater_mat.set_shader_parameter("uTilt", tilt)\n'
    '\tft_fr += 1\n'
    '\tif ft_shots.size() > 0 and ft_fr >= int(ft_shots[0]):\n'
    '\t\tft_shots.pop_front()\n'
    '\t\tif ft_dir != "":\n'
    '\t\t\tvar im: Image = get_viewport().get_texture().get_image()\n'
    '\t\t\tim.save_png("%s/f_%05.2f.png" % [ft_dir, t])\n'
    '\t\tget_tree().quit()\n'
    '\nfunc _update_post'
)
assert shot_anchor in s
s = s.replace(shot_anchor, shot_block, 1)

tail = '''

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

func _ft_row():
	for fi in fishes.size():
		var f = fishes[fi]
		if not f.on: continue
		var X: Transform3D = f.node.global_transform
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
'''
open(p, 'w').write(s + tail)
print('built', d)
