import sys, os, shutil
d=sys.argv[1]; pin=('pin' in sys.argv)
if os.path.exists(d): shutil.rmtree(d)
shutil.copytree(os.path.expanduser('~/godot/fishp'), d)
p=os.path.join(d,'main.gd'); s=open(p).read()
s=s.replace("\trng.randomize()","\trng.randomize()\n\tif OS.get_environment(\"FT_SEED\") != \"\": rng.seed = int(OS.get_environment(\"FT_SEED\"))",1)
s=s.replace("\t_set_mode(0)\n","\t_set_mode(0)\n\tif OS.get_environment(\"FT_MODE\") != \"\": _set_mode(int(OS.get_environment(\"FT_MODE\")))\n\tvar ftp := OS.get_environment(\"FT_LOG\")\n\tif ftp != \"\": ft_f = FileAccess.open(ftp, FileAccess.WRITE)\n",1)
s=s.replace("var hh := 1.1647","var ft_f: FileAccess = null\nvar hh := 1.1647",1)
s=s.replace("\tvar coast := false\n","\tvar coast := false\n\tvar pin_t := 0.0\n",1)
if pin:
    old='''	desired = desired.normalized(); desired.y = clampf(desired.y, -0.7, 0.7); desired = desired.normalized()'''
    new='''	# pinned against the glass: turn while moving off the wall instead of pirouetting
	var pinned := f.pos.x > bb.x * 0.97 or f.pos.x < -bb.x * 0.97 or f.pos.y > bb.z * 0.97 or f.pos.y < bb.y * 0.97
	if pinned: f.pin_t += dt
	else: f.pin_t = 0.0
	if f.pin_t > 0.30:
		var esc := Vector3.ZERO
		if f.pos.x > bb.x * 0.97: esc.x = -1.0
		elif f.pos.x < -bb.x * 0.97: esc.x = 1.0
		if f.pos.y > bb.z * 0.97: esc.y = -1.0
		elif f.pos.y < bb.y * 0.97: esc.y = 1.0
		var side := 1.0 if sin(f.seed) > 0.0 else -1.0
		var tan := Vector3(-esc.y, esc.x, 0.0) * side
		desired = (esc + tan * 0.6).normalized()
		want = maxf(want, 0.30)
	desired = desired.normalized(); desired.y = clampf(desired.y, -0.7, 0.7); desired = desired.normalized()'''
    assert old in s; s=s.replace(old,new,1)
    old2='''	if f.act == 4 and f.startle <= 0.0: turn_rate = 4.5'''
    new2='''	if f.act == 4 and f.startle <= 0.0: turn_rate = 4.5
	if f.pin_t > 0.30: turn_rate = minf(turn_rate, 1.6)'''
    assert old2 in s; s=s.replace(old2,new2,1)
old3="\tif f.body_mat: f.body_mat.set_shader_parameter(\"uPulse\", f.pulse)"
assert old3 in s; s=s.replace(old3,old3+"\n\t_ft_log()",1)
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
		var pn: Vector3 = _ft_pt(X, f, 0.02)
		var pt: Vector3 = _ft_pt(X, f, 0.98)
		var ch: float = atan2(pt.y - pn.y, pt.x - pn.x)
		var cl: float = Vector2(pt.x - pn.x, pt.y - pn.y).length()
		var bb: Vector3 = _bounds(f.pos.z)
		ft_f.store_string("%.4f,%d,%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%d\n" % [t, fi, f.kind, f.pos.x, f.pos.y, f.pos.z, f.dir.x, f.dir.y, f.dir.z, f.speed, ry, qy, a0, ch, cl, bb.x, bb.y, bb.z, f.bend, f.pin_t, f.chain[13], f.act])
'''
open(p,'w').write(s)
print('patched',d,'pin' if pin else 'baseline')
