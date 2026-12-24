"""Prueft, ob alles laeuft, und misst grob die Geschwindigkeit."""
import os, subprocess, sys, tempfile, time
import numpy as np
def main():
    ok = True
    def step(name, fn):
        nonlocal ok
        t = time.time()
        try: print(f'  ok      {name}: {fn()}  ({time.time() - t:.1f}s)')
        except Exception as e: ok = False; print(f'  FEHLER  {name}: {type(e).__name__}: {e}')
    from . import core, gl, kernels as K
    print(f'Python {sys.version.split()[0]}, {os.cpu_count()} Kerne, {core.cores()} Render-Prozesse')
    def c():
        a = np.full((8, 8, 4), 7, np.uint8); s = np.zeros((8, 8, 4), np.uint16); K.acc_add(a, s); K.acc_add(a, s); b = np.zeros_like(a); K.acc_div(s, b, 2); assert (b == 7).all(); return 'Rechenkern geladen'
    step('C-Kernel', c)
    def s():
        import skia
        from .draw import font
        return f'Skia {skia.__version__}, Schrift {font("Anton-Regular", 20).getTypeface().getFamilyName()}'
    step('Zeichnen', s)
    def f():
        with tempfile.TemporaryDirectory() as d:
            o = os.path.join(d, 't.mp4'); subprocess.run([core.ffmpeg(), '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'color=red:s=64x64:d=0.2', '-c:v', 'libx264', o], check=True); assert os.path.getsize(o) > 500
        return core.ffmpeg()
    step('ffmpeg', f)
    def g():
        if not gl.ctx() and sys.platform == 'darwin': return 'macOS hat kein OpenGL 4.3. 2D laeuft normal, 3D-Bloecke rechnen langsamer auf der CPU, Shader-Szenen gehen nicht'
        if not gl.ctx(): raise RuntimeError('kein OpenGL 4.3. 3D-Bloecke laufen dann langsam auf der CPU, Shader-Szenen gar nicht. Grafiktreiber aktualisieren.')
        x = gl.Shader('vec3 image(vec2 p,float b,vec2 s){return vec3(p.y*.5+.5,.25,1.);}')
        class S: w, h, final = 64, 64, False; shutter = staticmethod(lambda f: f)
        im = x.render(S, 4); assert im[0, 0, 0] > 240 and im[-1, 0, 0] < 15 and abs(im[5, 5, 1] - 63.75) < 1, 'Bild falsch'
        return gl.renderer() + ('' if gl.hardware() else '  (nur Software: 3D laeuft auf der CPU)')
    step('Grafikkarte', g)
    print('Alles bereit.' if ok else 'Bitte die Fehler oben beheben.'); return 0 if ok else sys.exit(1)
