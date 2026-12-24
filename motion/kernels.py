"""C-Kernels laden. Uebersetzt bei Bedarf mit dem Zig-Compiler aus pip (kein Visual Studio noetig)."""
import ctypes, hashlib, os, subprocess, sys, platform
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BUILD = os.path.join(os.path.dirname(HERE), '.build')
_libs = {}
F, I = ctypes.c_float, ctypes.c_int
def fp(a): return a.ctypes.data_as(ctypes.POINTER(F))
def target():
    if sys.platform == 'win32': return 'x86_64-windows-gnu', '.dll'
    return None, '.dylib' if sys.platform == 'darwin' else '.so'
def lib_path(src, ext):
    h = hashlib.sha1(open(src, 'rb').read().replace(b'\r\n', b'\n')).hexdigest()[:10]
    return os.path.join(BUILD, f'{os.path.splitext(os.path.basename(src))[0]}-{h}-{platform.machine().lower()}{ext}')
def compile_c(src, out, tgt=None):
    os.makedirs(BUILD, exist_ok=True); tmp = f'{out}.{os.getpid()}.tmp'
    x86 = platform.machine().lower() in ('amd64', 'x86_64')
    cmd = [sys.executable, '-m', 'ziglang', 'cc', '-O3', '-ffast-math', '-fno-sanitize=all', '-shared', '-s', *(['-march=x86_64_v3'] if x86 else []), *(['-target', tgt] if tgt else ['-fPIC']), src, '-o', tmp, *([] if tgt else ['-lm'])]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError('C-Kernel liess sich nicht uebersetzen:\n' + r.stderr[-3000:])
    try: os.replace(tmp, out)
    except OSError:                                          # anderer Prozess war schneller
        if not os.path.exists(out): raise
def load_c(src):
    """load_c('burst.c') aus dem Projekt oder voller Pfad -> ctypes-Bibliothek"""
    if not os.path.isabs(src):
        from .draw import find; src = find(src) or src
    if src not in _libs:
        tgt, ext = target(); p = lib_path(src, ext)
        if not os.path.exists(p): compile_c(src, p, tgt)
        _libs[src] = ctypes.CDLL(p)
    return _libs[src]
def lib(): return load_c(os.path.join(HERE, 'kernels.c'))
def acc_add(buf, acc): lib().acc_add(buf.ctypes.data_as(ctypes.c_void_p), acc.ctypes.data_as(ctypes.c_void_p), ctypes.c_long(buf.size))
def acc_div(acc, buf, k): lib().acc_div(acc.ctypes.data_as(ctypes.c_void_p), buf.ctypes.data_as(ctypes.c_void_p), ctypes.c_long(buf.size), I(k))
THREADS = [1]
def rows(fn, h):
    """fn(y0, y1) in Zeilenbaendern; ctypes gibt den GIL frei, also echte Threads"""
    n = THREADS[0]
    if n < 2: return fn(0, h)
    e = [round(h * i / (n * 2)) for i in range(n * 2 + 1)]
    with ThreadPoolExecutor(n) as ex: list(ex.map(lambda i: fn(e[i], e[i + 1]), range(n * 2)))
def denoise(img, guide):
    """Entrauscht 3D-Bilder entlang von Normale, Farbe und Tiefe; Kanten bleiben scharf"""
    h, w = img.shape[:2]; tmp = np.empty_like(img); L = lib()
    rows(lambda a, z: L.denoise(I(w), I(h), I(a), I(z), fp(img), fp(guide), fp(tmp), I(1), F(14.)), h)
    rows(lambda a, z: L.denoise(I(w), I(h), I(a), I(z), fp(tmp), fp(guide), fp(img), I(2), F(40.)), h)
    return img
