import numpy as np
HEAD_A, HEAD_W, MOUTH, SNOUT, BLEND_W = 0.40, 0.45, 0.8, 0.14, 0.12
HEAD_K, HEAD_BUMP_C, HEAD_BUMP_W, DEPTH0 = 0.0, 0.20, 0.12, 1.18
def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)
def rprof(u, DEPTH=DEPTH0):
    u = np.asarray(u, dtype=float)
    taper = np.power(np.clip(u / HEAD_A, 0.0, 1.0), HEAD_W)
    base = np.where(u < HEAD_A + BLEND_W,
                    taper + (1.0 - taper) * smoothstep(HEAD_A - BLEND_W, HEAD_A + BLEND_W, u),
                    1.0)
    dm = (u - 0.055) / 0.045
    base = base * (1.0 - MOUTH * 0.55 * np.exp(-dm * dm))
    t2 = smoothstep(0.46, 1.0, u)
    return base * (1.0 - 0.80 * np.power(t2, 1.1))
def hh(u, DEPTH=DEPTH0):
    return 0.19 * rprof(u, DEPTH) * DEPTH
def body_x(u):
    return -0.48 + 0.64 * u - SNOUT * (1.0 - smoothstep(0.0, 0.30, u))
us = np.linspace(0.0, 1.0, 2001)
L = body_x(1.0) - body_x(0.0)
drawn = hh(us) * (0.97 + 1.08)
D = drawn.max(); i = int(np.argmax(drawn))
print("MODEL, exact, no camera:")
print("  body length snout to peduncle  %.4f world units" % L)
print("  max drawn depth top to bottom  %.4f" % D)
print("  DEPTH-TO-LENGTH                %.3f" % (D / L))
print("  length-to-depth                %.3f" % (L / D))
print("  station of max depth           u = %.3f  (%.0f per cent along)" % (us[i], 100 * us[i]))
print("  reference hand-traced body     0.325 depth-to-length, peak at 40 per cent")
print("  ratio of the two               %.2fx" % ((D / L) / 0.325))
Dn = 0.325 * L / (0.19 * rprof(us[i]) * (0.97 + 1.08))
print("  DEPTH matching the trace       %.3f  (shipped 1.18, a %.0f per cent reduction)" % (Dn, 100 * (1 - Dn / 1.18)))
