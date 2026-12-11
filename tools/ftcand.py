import sys, os, shutil
d = os.path.expanduser(sys.argv[1]); fsf = sys.argv[2]; sep = sys.argv[3]
if os.path.exists(d): shutil.rmtree(d)
shutil.copytree(os.path.expanduser('~/godot/fishp'), d)
p = os.path.join(d, 'main.gd'); s = open(p).read()
s = s.replace("\trng.randomize()", "\trng.randomize()\n\tif OS.get_environment(\"FT_SEED\") != \"\": rng.seed = int(OS.get_environment(\"FT_SEED\"))", 1)
s = s.replace("var hh := 1.1647", "var ft_lf: FileAccess = null\nvar ft_warp: int = 0\nvar ft_fs: float = 0.0\nvar ft_sep: float = 0.0\nvar hh := 1.1647", 1)
s = s.replace("\t_set_mode(0)\n", "\t_set_mode(0)\n\tif OS.get_environment(\"FT_MODE\") != \"\": _set_mode(int(OS.get_environment(\"FT_MODE\")))\n\tft_warp = int(OS.get_environment(\"FT_WARP\"))\n\tft_fs = float(OS.get_environment(\"FT_FS\"))\n\tft_sep = float(OS.get_environment(\"FT_SEP\"))\n\tif ft_fs > 0.0:\n\t\tfor f: Fish in fishes: f.sc = ft_fs\n\tvar lg := OS.get_environment(\"FT_LOG\")\n\tif lg != \"\": ft_lf = FileAccess.open(lg, FileAccess.WRITE)\n", 1)
old = "func _process(dt: float):\n\tt += dt"
new = '''func _process(dt: float):
	if ft_warp > 0:
		var wn: int = ft_warp
		ft_warp = 0
		for i in range(wn):
			t += 1.0 / 60.0
			for f: Fish in fishes:
				if f.on: _step(f, 1.0 / 60.0)
			if ft_sep > 0.0: _ft_sep()
			_update_pellets(1.0 / 60.0); _update_blossoms(1.0 / 60.0); _update_balls(1.0 / 60.0)
			if ft_lf != null: _ft_row()
		if ft_lf != null: ft_lf.close()
		get_tree().quit()
	t += dt'''
assert old in s
s = s.replace(old, new, 1)
s += '''

func _ft_sep():
	var a: Array = []
	for f: Fish in fishes:
		if f.on: a.append(f)
	if a.size() < 2: return
	for i in a.size():
		for j in range(i + 1, a.size()):
			var p: Fish = a[i]
			var q: Fish = a[j]
			var dx: float = q.pos.x - p.pos.x
			var dy: float = q.pos.y - p.pos.y
			var dz: float = q.pos.z - p.pos.z
			if absf(dz) > 0.6: continue
			var d2: float = dx * dx + dy * dy
			if d2 < ft_sep * ft_sep and d2 > 1e-6:
				var dd: float = sqrt(d2)
				var k: float = (ft_sep - dd) * 0.5
				p.pos.x -= dx / dd * k; p.pos.y -= dy / dd * k
				q.pos.x += dx / dd * k; q.pos.y += dy / dd * k
			var bb: Vector3 = _bounds(0.0)
			p.pos.x = clampf(p.pos.x, -bb.x, bb.x); p.pos.y = clampf(p.pos.y, -bb.y, bb.z)
			q.pos.x = clampf(q.pos.x, -bb.x, bb.x); q.pos.y = clampf(q.pos.y, -bb.y, bb.z)

func _ft_row():
	for fi in fishes.size():
		var f = fishes[fi]
		if not f.on: continue
		var X: Transform3D = f.node.global_transform
		var x0: float = 1e9; var y0: float = 1e9; var x1: float = -1e9; var y1: float = -1e9
		for si in [0.02, 0.35, 0.65, 0.98]:
			for zo in [-0.12, 0.12]:
				var idx: int = mini(int(round(float(si) * 13.0)), 12)
				var pt: Vector3 = X * Vector3(-0.48 + 0.96 * float(si), 0.0, f.chain[idx] + zo)
				var sp: Vector2 = cam.unproject_position(pt)
				x0 = minf(x0, sp.x); x1 = maxf(x1, sp.x); y0 = minf(y0, sp.y); y1 = maxf(y1, sp.y)
		var c: Vector2 = cam.unproject_position(f.pos)
		ft_lf.store_string(("%.4f,%d,%s,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.4f" + String.chr(10)) % [t, fi, f.kind, x0, y0, x1, y1, c.x, c.y, f.sc])
'''
open(p, 'w').write(s)
print('built', d)
