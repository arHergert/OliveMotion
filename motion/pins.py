"""3D-Baukasten: Feld aus 96x96 Bloecken plus Kugel, pfadverfolgt mit weichen Schatten, Farbabstrahlung und Spiegelung.
Laeuft auf der Grafikkarte; ohne Grafikkarte automatisch identisch auf der CPU (nur langsamer)."""
import os, math, ctypes
import numpy as np
from . import gl, kernels as K
from .draw import lin, srgb
N = 96
gx, gz = np.meshgrid(np.arange(N) - N / 2 + .5, np.arange(N) - N / 2 + .5)   # Blockmitten in Weltmassen
_g = {}
def orbit(target, yaw, pitch, dist):
    """Kamera um target (Winkel in Bogenmass) -> (pos, rechts, oben, vorn)"""
    off = np.array([-math.sin(yaw) * math.cos(pitch), math.sin(pitch), -math.cos(yaw) * math.cos(pitch)]) * dist
    f = -off / dist; r = np.cross([0, 1, 0], f); r /= np.linalg.norm(r); return np.asarray(target, float) + off, r, np.cross(f, r), f
def project(p, cam, foc, W, H):
    """Weltpunkt -> Bildschirm (x, y, Tiefe)"""
    q = np.asarray(p) - cam[0]; z = q @ cam[3]; return W / 2 + foc * (q @ cam[1]) / z, H / 2 - foc * (q @ cam[2]) / z, z
def render(S, camera, ball, field, foc=1500., sky='yellow', ball_color='tomato', spp=None, fog=(26., 44.)):
    """camera(b)->orbit(), ball(b)->(Mitte xyz, Radien xyz), field(b)->(Hoehen 96x96, Farben linear 96x96x3). Liefert Bild 0..255."""
    use = gl.hardware() or os.environ.get('MOTION_GL') == 'force'
    n = spp or ((64 if use else 32) if S.final else 6); foc = foc * S.px; w, h = S.w, S.h; sk, bc = lin(sky), lin(ball_color)
    cams = np.zeros((n, 12), np.float32); bl = np.zeros((n, 6), np.float32); hs = np.zeros((n, N, N), np.float32); cs = np.zeros((n, N, N, 3), np.float32)
    for k in range(n):
        b = S.shutter((k * .618034 + .5) % 1); cams[k] = np.concatenate(camera(b)); p, r = ball(b); bl[k, :3] = p; bl[k, 3:] = r; hs[k], cs[k] = field(b)
    hm = hs.reshape(n, -1).max(1) + .01
    if use:
        import moderngl
        c = gl.ctx()
        if 'p' not in _g:
            _g['p'] = c.program(vertex_shader=gl.VERT, fragment_shader=open(os.path.join(os.path.dirname(__file__), 'pins.glsl')).read()); _g['v'] = gl.quad(_g['p']); _g['t'] = gl.targets(w, h, 3)
        if _g.get('n') != n: _g['a'] = c.texture_array((N, N, n), 4, dtype='f4'); _g['a'].filter = (moderngl.NEAREST,) * 2; _g['n'] = n
        _g['a'].write(np.concatenate([cs, hs[..., None]], 3).astype('f4').tobytes()); _g['a'].use(0); fb, tx = _g['t']; fb.use(); c.clear(); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE
        gl.setu(_g['p'], res=(w, h), f=foc, bcol=bc, SKY=sk, frame=S.frame, fld=0, FOG=fog)
        for k in range(n):
            q = cams[k]; gl.setu(_g['p'], cp=q[:3], cr=q[3:6], cu=q[6:9], cf=q[9:], bc=bl[k, :3], bs=bl[k, 3:], hmax=float(hm[k]), k=k); _g['v'].render()
            if k % 8 == 7: c.finish()
        a, g1, g2 = [gl.read(t, w, h) / n for t in tx]; out = np.ascontiguousarray(a[:, :, :3]); gd = np.concatenate([g1[:, :, :3], g2[:, :, :3], g1[:, :, 3:]], 2)
    else:
        out = np.zeros((h, w, 3), np.float32); gd = np.zeros((h, w, 7), np.float32); fp, I, F = K.fp, K.I, K.F
        K.rows(lambda a, z: K.lib().render3d(I(w), I(h), I(a), I(z), I(n), fp(cams), F(foc), fp(bl), fp(hs), fp(cs), fp(hm), fp(sk), fp(bc), I(S.frame), fp(out), fp(gd)), h)
    return srgb(K.denoise(out.astype(np.float32, copy=True), gd.astype(np.float32)))
