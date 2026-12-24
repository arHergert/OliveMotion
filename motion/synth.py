"""Klangerzeugung und Mix, komplett synthetisch. audio.py im Projekt definiert build(M)."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; rng = np.random.default_rng(1)
def seed(n=1): rng.bit_generator.state = np.random.default_rng(n).bit_generator.state
tt=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
def filt(x,f,t='low',o=2): return sosfilt(butter(o,np.clip(np.array(f)/(SR/2),1e-4,.99),t,output='sos'),x,axis=0)
def kick(): t=tt(.32); return np.tanh(1.8*np.sin(2*np.pi*(48*t+ (130/28)*(1-np.exp(-28*t))))*np.exp(-9*t))+ .25*filt(rng.normal(size=len(t)),3000,'high')*np.exp(-400*t)
def clap(): t=tt(.28); n=filt(rng.normal(size=len(t)),[900,5200],'band'); e=np.exp(-18*t)+sum(np.exp(-((t-d)/.003)**2) for d in(.0,.011,.022)); return n*e*.8
def hat(d=.05): t=tt(d*4); return filt(rng.normal(size=len(t)),8200,'high',4)*np.exp(-t/d)*.6
def marimba(m,d=.7): t=tt(d); f=hz(m); return (np.sin(2*np.pi*f*t)*np.exp(-6*t)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-22*t)+.12*np.sin(2*np.pi*f*9.2*t)*np.exp(-50*t))*np.minimum(1,t/.001)
def saw(f,t): return sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,max(2,min(24,int(9000/f)))))
def stab(ms,d=.4,cut=2600):
    t=tt(d); o=np.zeros((len(t),2))
    for m in ms:
        for dt,p in((-.07,-.7),(.07,.7),(0,0)): s=saw(hz(m+dt),t+rng.random()*.01); o[:,0]+=s*(1-p)/2; o[:,1]+=s*(1+p)/2
    return filt(o,cut)*(np.exp(-t/(d*.4))*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.02))[:,None]/len(ms)*.7
def bass(m,d=.2): t=tt(d); f=hz(m); return np.tanh(1.5*(np.sin(2*np.pi*f*t)+.4*filt(saw(f,t),700)))*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.03)*np.exp(-t*2.5)
def whoosh(d,peak=.8,lo=400,hi=6000):
    t=tt(d); u=t/d; n=rng.normal(size=(len(t),2)); a=filt(n,[lo,lo*4],'band',1); b=filt(n,[hi/3,hi],'band',1); e=np.where(u<peak,(u/peak)**2.5,np.exp(-(u-peak)/(1-peak)*4)); return (a*(1-u)[:,None]+b*u[:,None])*e[:,None]*.7
def boing(m,d=.35,up=7): t=tt(d); return np.sin(2*np.pi*np.cumsum(hz(m)*2**(up/12*(1-np.exp(-t*14))+.35*np.sin(2*np.pi*13*t)*np.exp(-t*7)/12*4))/SR)*np.exp(-8*t)
def boom(d=1.2): t=tt(d); return np.tanh(2*np.sin(2*np.pi*(36*t+(90/9)*(1-np.exp(-9*t))))*np.exp(-3*t))+.3*filt(rng.normal(size=len(t)),1200)*np.exp(-7*t)
def pop(m=84): t=tt(.09); return np.sin(2*np.pi*(hz(m)*t+ 900*t*t*4))*np.exp(-45*t)
def pad(ms,d,cut=1500):
    t=tt(d); o=stab(ms,d,cut)*0; o=np.zeros((len(t),2))
    for m in ms:
        for dt,p in((-.09,0),(.08,1),(.0,.5)): s=saw(hz(m+dt),t+rng.random()); o[:,0]+=s*(1-p); o[:,1]+=s*p
    return filt(o,cut)*(np.minimum(1,t/.12)*np.minimum(1,(d-t)/.25))[:,None]/len(ms)*.45
def load(name):
    """Musik, Sprecher oder Effekt aus assets/ laden (wav, mp3, m4a ...) -> Stereo-Array"""
    from .draw import find
    from .core import ffmpeg
    p = find(name)
    if not p: raise FileNotFoundError(f'Audio-Asset "{name}" fehlt')
    r = subprocess.run([ffmpeg(), '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)
class Mix:
    """M.put(bus, beat, klang, lautstaerke, pan). Busse: drum, bass, mus, fx, voice.
    M.kick(beat) duckt Bass und Musik (Sidechain). M.start['szene'] ist der Startbeat einer Szene."""
    def __init__(s, sec, bpm, start):
        seed(1); s.spb = 60 / bpm; s.n = int(sec * SR); s.L = s.n + SR * 3; s.bus = {k: np.zeros((s.L, 2)) for k in ('drum', 'mus', 'fx', 'bass', 'voice')}; s.kicks = set(); s.start = start; s.fade = .35
    def put(s, k, b, x, g=1, pan=0):
        i = int(b * s.spb * SR); x = np.asarray(x)
        if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
        n = min(len(x), s.L - i)
        if n > 0: s.bus[k][i:i + n] += x[:n] * g
    def kick(s, b): s.kicks.add(float(b))
    def master(s, path):
        B, L_ = s.bus, s.L; dk = np.ones(L_)
        for b in s.kicks: i = int(b * s.spb * SR); n = min(int(.26 * SR), L_ - i); dk[i:i + n] = np.minimum(dk[i:i + n], .35 + .65 * (np.arange(int(.26 * SR)) / int(.26 * SR))[:n] ** .8)
        L = int(1.6 * SR); ir = filt(rng.normal(size=(L, 2)), [250, 7000], 'band', 1) * np.exp(-np.arange(L) / SR * 4.2)[:, None]; ir /= np.sqrt((ir ** 2).sum(0))
        mus = B['mus'] * dk[:, None]; fx = B['fx']; wet = np.stack([fftconvolve(mus[:, c] * .9 + fx[:, c] * .6 + B['drum'][:, c] * .06, ir[:, c])[:L_] for c in (0, 1)], 1)
        v = B['voice']
        if v.any():                                          # Sprache drueckt die Musik weg
            e = np.minimum(1, fftconvolve(np.abs(v).max(1), np.ones(9600) / 9600, 'same') * 12); mus = mus * (1 - .6 * e)[:, None]; wet = wet * (1 - .6 * e)[:, None]
        x = B['drum'] * .8 + B['bass'] * dk[:, None] * .85 + mus + fx + .26 * wet
        x = filt(x, 28, 'high')[:s.n]; x = np.tanh(x / max(1e-6, np.percentile(abs(x), 99.7)) * .95) * .86
        if v.any(): x = np.clip(x * .8 + v[:s.n], -.98, .98)
        f = min(s.n, int(s.fade * SR))
        if f: x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.3
        x[:96] *= np.linspace(0, 1, 96)[:, None]; wavfile.write(path, SR, (x * 32767).astype(np.int16))
