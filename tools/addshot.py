import sys, os
d = os.path.expanduser(sys.argv[1])
p = os.path.join(d, 'main.gd'); s = open(p).read()
if 'ft_shots' in s: print('already'); sys.exit()
s = s.replace("var ft_sep: float = 0.0", "var ft_sep: float = 0.0\nvar ft_dir: String = \"\"\nvar ft_shots: Array = []\nvar ft_fr: int = 0", 1)
s = s.replace("\tft_fs = float(OS.get_environment(\"FT_FS\"))", "\tft_fs = float(OS.get_environment(\"FT_FS\"))\n\tft_dir = OS.get_environment(\"FT_SHOT\")\n\tfor q in OS.get_environment(\"FT_SHOTS\").split(\",\"):\n\t\tif q != \"\": ft_shots.append(float(q))", 1)
s = s.replace("\t\t\tif ft_lf != null: _ft_row()", "\t\t\tif ft_lf != null: _ft_row()\n\t\t\tft_fr += 1\n\t\t\tif ft_shots.size() > 0 and ft_fr >= int(ft_shots[0]):\n\t\t\t\tft_shots.pop_front()\n\t\t\t\tif ft_dir != \"\":\n\t\t\t\t\tvar im: Image = get_viewport().get_texture().get_image()\n\t\t\t\t\tim.save_png(\"%s/f_%05.2f.png\" % [ft_dir, t])\n\t\t\t\tif ft_shots.size() == 0: break", 1)
open(p, 'w').write(s); print('shot ok', d)
