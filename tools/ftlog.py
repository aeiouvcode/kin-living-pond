import sys, os, shutil
d = os.path.expanduser(sys.argv[1])
if os.path.exists(d): shutil.rmtree(d)
shutil.copytree(os.path.expanduser('~/godot/fishp'), d)
p = os.path.join(d, 'main.gd'); s = open(p).read()
s = s.replace("\trng.randomize()", "\trng.randomize()\n\tif OS.get_environment(\"FT_SEED\") != \"\": rng.seed = int(OS.get_environment(\"FT_SEED\"))", 1)
s = s.replace("var hh := 1.1647", "var ft_lf: FileAccess = null\nvar ft_warp: int = 0\nvar hh := 1.1647", 1)
s = s.replace("\t_set_mode(0)\n", "\t_set_mode(0)\n\tif OS.get_environment(\"FT_MODE\") != \"\": _set_mode(int(OS.get_environment(\"FT_MODE\")))\n\tft_warp = int(OS.get_environment(\"FT_WARP\"))\n\tvar lg := OS.get_environment(\"FT_LOG\")\n\tif lg != \"\": ft_lf = FileAccess.open(lg, FileAccess.WRITE)\n", 1)
old = "func _process(dt: float):\n\tt += dt"
new = '''func _process(dt: float):
	if ft_warp > 0:
		var wn: int = ft_warp
		ft_warp = 0
		for i in range(wn):
			t += 1.0 / 60.0
			for f: Fish in fishes:
				if f.on: _step(f, 1.0 / 60.0)
			_update_pellets(1.0 / 60.0); _update_blossoms(1.0 / 60.0); _update_balls(1.0 / 60.0)
			if ft_lf != null: _ft_row()
		if ft_lf != null: ft_lf.close()
		get_tree().quit()
	t += dt'''
assert old in s
s = s.replace(old, new, 1)
s += '''

func _ft_row():
	for fi in fishes.size():
		var f = fishes[fi]
		if not f.on: continue
		var X: Transform3D = f.node.global_transform
		var ph: Vector3 = X * Vector3(-0.48, 0.0, f.chain[0])
		var pt: Vector3 = X * Vector3(0.48, 0.0, f.chain[13])
		var a: Vector2 = cam.unproject_position(ph)
		var b: Vector2 = cam.unproject_position(pt)
		ft_lf.store_string(("%.4f,%d,%d,%.4f,%.4f,%.4f,%.4f,%.2f,%.4f" + String.chr(10)) % [t, fi, f.kind, f.pos.x, f.pos.y, f.pos.z, f.sc, a.distance_to(b), cam.position.z])
'''
open(p, 'w').write(s)
print('log build', d)
