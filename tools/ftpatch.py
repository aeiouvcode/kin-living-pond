import sys, os, shutil
d=sys.argv[1]; canary=('canary' in sys.argv)
if os.path.exists(d): shutil.rmtree(d)
shutil.copytree(os.path.expanduser('~/godot/fishp'), d)
p=os.path.join(d,'main.gd'); s=open(p).read()
s=s.replace("\trng.randomize()","\trng.randomize()\n\tif OS.get_environment(\"FT_SEED\") != \"\": rng.seed = int(OS.get_environment(\"FT_SEED\"))",1)
s=s.replace("\t_set_mode(0)\n","\t_set_mode(0)\n\tif OS.get_environment(\"FT_MODE\") != \"\": _set_mode(int(OS.get_environment(\"FT_MODE\")))\n\tif OS.get_environment(\"FT_DELAY\") != \"\": ft_delay = float(OS.get_environment(\"FT_DELAY\"))\n\tif OS.get_environment(\"FT_GAIN\") != \"\": ft_gain = float(OS.get_environment(\"FT_GAIN\"))\n\tvar ftp := OS.get_environment(\"FT_LOG\")\n\tif ftp != \"\": ft_f = FileAccess.open(ftp, FileAccess.WRITE)\n",1)
s=s.replace("var hh := 1.1647","var ft_f: FileAccess = null\nvar ft_delay := 0.26\nvar ft_gain := 2.5\nvar hh := 1.1647",1)
s=s.replace("\tvar coast := false\n","\tvar coast := false\n\tvar qh: Array = []\n",1)
if canary:
    old='''	# 14-point chain spine: each point follows the one ahead, the tail more loosely
	for i in 14:
		var u := float(i) / 13.0
		var wave := sin(f.phase - u * 5.5) * f.amp * 1.25 * (0.10 + 0.90 * u * u)
		var bd := f.bend * 2.0 * (0.2 * u + 0.8 * u * u)
		var tg := wave + bd
		if i > 0: tg = lerpf(tg, f.chain[i - 1] * (1.0 + 0.5 * u), 0.25)
		f.chain[i] = lerpf(f.chain[i], tg, clampf(dt * (30.0 - 18.0 * u), 0.0, 1.0))'''
    new='''	# 14-point chain spine: the body lies along the heading the fish had u*delay ago
	var qnow: float = atan2(Basis(f.quat).x.y, Basis(f.quat).x.x)
	f.qh.append(Vector2(t, qnow))
	while f.qh.size() > 60: f.qh.pop_front()
	var acc := 0.0
	var dsd := 0.96 / 13.0
	for i in 14:
		var u := float(i) / 13.0
		var wave := sin(f.phase - u * 5.5) * f.amp * 1.25 * (0.10 + 0.90 * u * u)
		var lt: float = t - u * ft_delay
		var qpast: float = qnow
		for k in range(f.qh.size() - 1, -1, -1):
			if f.qh[k].x <= lt: qpast = f.qh[k].y; break
		acc = clampf(acc + wrapf(qpast - qnow, -PI, PI) * dsd * ft_gain, -0.55, 0.55)
		var tg := wave + acc
		if i > 0: tg = lerpf(tg, f.chain[i - 1] * (1.0 + 0.5 * u), 0.25)
		f.chain[i] = lerpf(f.chain[i], tg, clampf(dt * (30.0 - 18.0 * u), 0.0, 1.0))'''
    assert old in s; s=s.replace(old,new,1)
old2="\tif f.body_mat: f.body_mat.set_shader_parameter(\"uPulse\", f.pulse)"
new2=old2+"\n\t_ft_log()"
assert old2 in s; s=s.replace(old2,new2,1)
s+='''

func _ft_zo(f, tv: float) -> float:
	var x: float = float(tv) * 13.0
	var ix: int = mini(int(floor(x)), 12)
	var fr: float = x - float(ix)
	return lerpf(f.chain[ix], f.chain[ix + 1], fr)

func _ft_pt(X: Transform3D, f, tv: float) -> Vector3:
	var sx: float = -0.48 + 0.96 * float(tv)
	return X * Vector3(sx, 0.0, _ft_zo(f, tv))

func _ft_ang(X: Transform3D, f, tv: float) -> float:
	var p0: Vector3 = _ft_pt(X, f, tv)
	var p1: Vector3 = _ft_pt(X, f, tv + 0.05)
	var dd: Vector3 = p1 - p0
	return atan2(dd.y, dd.x)

func _ft_log():
	if ft_f == null: return
	for fi in fishes.size():
		var f = fishes[fi]
		if not f.on: continue
		var X: Transform3D = f.node.global_transform
		var bq: Basis = Basis(f.quat)
		var qy: float = atan2(bq.x.y, bq.x.x)
		var ry: float = atan2(f.dir.y, f.dir.x)
		var a0: float = _ft_ang(X, f, 0.05)
		var a1: float = _ft_ang(X, f, 0.35)
		var a2: float = _ft_ang(X, f, 0.65)
		var a3: float = _ft_ang(X, f, 0.95)
		var pn: Vector3 = _ft_pt(X, f, 0.02)
		var pt: Vector3 = _ft_pt(X, f, 0.98)
		var ch: float = atan2(pt.y - pn.y, pt.x - pn.x)
		var cl: float = Vector2(pt.x - pn.x, pt.y - pn.y).length()
		ft_f.store_string("%.4f,%d,%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%d\\n" % [t, fi, f.kind, f.pos.x, f.pos.y, f.pos.z, f.dir.x*f.speed, f.dir.y*f.speed, f.speed, ry, qy, a0, a1, a2, a3, f.bend, f.chain[13], ch, cl, f.act])
'''
open(p,'w').write(s)
print('patched',d,'canary' if canary else 'baseline')
