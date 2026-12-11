import sys, os, shutil
d=os.path.expanduser(sys.argv[1])
if os.path.exists(d): shutil.rmtree(d)
shutil.copytree(os.path.expanduser('~/godot/fishp'), d)
p=os.path.join(d,'main.gd'); s=open(p).read()
s=s.replace("\trng.randomize()","\trng.randomize()\n\tif OS.get_environment(\"FT_SEED\") != \"\": rng.seed = int(OS.get_environment(\"FT_SEED\"))",1)
s=s.replace("\t_set_mode(0)\n","\t_set_mode(0)\n\tif OS.get_environment(\"FT_MODE\") != \"\": _set_mode(int(OS.get_environment(\"FT_MODE\")))\n\tvar fsz := OS.get_environment(\"FT_SIZE\")\n\tif fsz != \"\":\n\t\tvar ab := fsz.split(\"x\")\n\t\tDisplayServer.window_set_size(Vector2i(int(ab[0]), int(ab[1])))\n\tft_warp = int(OS.get_environment(\"FT_WARP\"))\n\tft_dir = OS.get_environment(\"FT_SHOT\")\n\tfor q in OS.get_environment(\"FT_SHOTS\").split(\",\"):\n\t\tif q != \"\": ft_shots.append(float(q))\n",1)
s=s.replace("var hh := 1.1647","var ft_warp: int = 0\nvar ft_dir: String = \"\"\nvar ft_shots: Array = []\nvar ft_fr: int = 0\nvar hh := 1.1647",1)
old="func _process(dt: float):\n\tt += dt"
new='''func _process(dt: float):
	if ft_warp > 0:
		var wn: int = ft_warp
		ft_warp = 0
		for i in range(wn):
			t += 1.0 / 60.0
			for f: Fish in fishes:
				if f.on: _step(f, 1.0 / 60.0)
			_update_pellets(1.0 / 60.0); _update_blossoms(1.0 / 60.0); _update_balls(1.0 / 60.0)
	t += dt'''
assert old in s; s=s.replace(old,new,1)
old2="\twater_mat.set_shader_parameter(\"uTilt\", tilt)\n\nfunc _update_post"
new2='''	water_mat.set_shader_parameter("uTilt", tilt)
	ft_fr += 1
	if ft_shots.size() > 0 and ft_fr >= int(ft_shots[0]):
		var want: float = ft_shots.pop_front()
		if ft_dir != "":
			var img: Image = get_viewport().get_texture().get_image()
			img.save_png("%s/f_%05.2f.png" % [ft_dir, t])
		if ft_shots.size() == 0: get_tree().quit()

func _update_post'''
assert old2 in s; s=s.replace(old2,new2,1)
open(p,'w').write(s)
print('shot-patched', d)
