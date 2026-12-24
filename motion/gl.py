"""Grafikkarte: Kontext und frei schreibbare Shader-Szenen (echtes 3D per Raymarching, Flaechen, Verlaeufe)."""
import numpy as np
_ctx = [None, False]
def ctx():
    if not _ctx[1]:
        _ctx[1] = True
        try:
            import moderngl, sys
            for kw in ([{}] if sys.platform == 'win32' else [{'backend': 'egl'}, {}]):
                try: _ctx[0] = moderngl.create_context(standalone=True, require=430, **kw); break
                except Exception: pass
        except ImportError: pass
    return _ctx[0]
def renderer(): return ctx().info['GL_RENDERER'] if ctx() else None
def hardware():
    r = (renderer() or 'llvmpipe').lower(); return not any(s in r for s in ('llvmpipe', 'softpipe', 'gdi generic', 'basic render'))
VERT = '#version 430\nin vec2 p;void main(){gl_Position=vec4(p,0,1);}'
def quad(prog):
    c = ctx(); return c.simple_vertex_array(prog, c.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes()), 'p')
def setu(prog, **kw):
    for k, v in kw.items():
        if k in prog:
            v = v.tolist() if isinstance(v, np.ndarray) else v; prog[k].value = tuple(v) if isinstance(v, list) else v
def targets(w, h, n):
    c = ctx(); tx = [c.texture((w, h), 4, dtype='f4') for _ in range(n)]; return c.framebuffer(tx), tx
def read(tex, w, h): return np.frombuffer(tex.read(), np.float32).reshape(h, w, 4)
LIB = '''
#define PI 3.14159265
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float hash(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float noise(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*noise(p);p=p*2.02+3.1;a*=.5;}return s;}
float sdSphere(vec3 p,float r){return length(p)-r;}
float sdBox(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
float sdTorus(vec3 p,vec2 t){return length(vec2(length(p.xz)-t.x,p.y))-t.y;}
float sdCapsule(vec3 p,vec3 a,vec3 b,float r){vec3 q=p-a,e=b-a;return length(q-e*clamp(dot(q,e)/dot(e,e),0.,1.))-r;}
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
vec3 lin(vec3 c){return pow(c,vec3(2.2));}
vec3 srgb(vec3 c){return pow(clamp(c,0.,1.),vec3(1./2.2));}
'''
class Shader:
    """body definiert:  vec3 image(vec2 p, float b, vec2 seed)
    p: -aspect..aspect, -1..1, y nach oben | b: Beat | seed: Zufall je Sample | Rueckgabe sRGB 0..1
    Uniforms im body selbst deklarieren und bei render() uebergeben (Wert oder Funktion von b)."""
    def __init__(self, body):
        if ctx() is None: raise RuntimeError('Shader-Szenen brauchen OpenGL 4.3 (Grafiktreiber pruefen)')
        self.p = ctx().program(vertex_shader=VERT, fragment_shader='#version 430\nuniform vec2 _res,_jit;uniform float _b,_k;out vec4 o;\n' + LIB + body +
            '\nvoid main(){vec2 f=gl_FragCoord.xy-.5+_jit;vec2 q=(2.*f-_res)/_res.y;q.y=-q.y;o=vec4(image(q,_b,fract(sin(vec2(dot(gl_FragCoord.xy,vec2(12.9898,78.233)),dot(gl_FragCoord.xy,vec2(39.346,11.135))))*43758.5453+_k*vec2(.7548777,.5698403))),1);}')
        self.v = quad(self.p); self.t = None
    def render(self, S, samples=None, **uni):
        import moderngl
        n = samples or (32 if S.final else 6); c = ctx()
        if self.t is None: self.t = targets(S.w, S.h, 1)
        fb, tx = self.t; fb.use(); c.clear(); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE
        for k in range(n):
            b = S.shutter((k + .5) / n)
            setu(self.p, _res=(S.w, S.h), _jit=((.5 + k * .7548777) % 1, (.5 + k * .5698403) % 1), _b=b, _k=float(k), **{a: v(b) if callable(v) else v for a, v in uni.items()})
            self.v.render(); c.flush() if hasattr(c, 'flush') else None
        return np.clip(read(tx[0], S.w, S.h)[:, :, :3] / n, 0, 1) * 255
