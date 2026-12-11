import sys, re

for name in sys.argv[1:]:
    p = '/home/sandbox/godot/%s/main.gd' % name
    s = open(p).read()
    s = re.sub(
        r"\n\t\t\tft_fr \+= 1\n\t\t\tif ft_shots\.size\(\) > 0 and ft_fr >= int\(ft_shots\[0\]\):.*?if ft_shots\.size\(\) == 0: break",
        "", s, flags=re.S)
    anchor = '\twater_mat.set_shader_parameter("uTilt", tilt)\n\nfunc _update_post'
    block = (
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
    head = s.split('func _update_post')[0]
    if anchor in s and 'ft_fr += 1' not in head:
        s = s.replace(anchor, block, 1)
        open(p, 'w').write(s)
        print('fixed', name)
    else:
        print('skip', name)
