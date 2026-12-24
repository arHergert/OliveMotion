"""128 bpm, Beats zaehlen ab Filmanfang (0..32)."""
import numpy as np
from motion.synth import *
# D major-ish: D  Bm  G  A
CH={0:(62,66,69,73),1:(59,62,66,69),2:(55,62,66,71),3:(57,61,64,69)}; RT={0:38,1:35,2:31,3:33}
def groove(M,a,z,claps=True,k=True,h=True,bs=True):
    for b in np.arange(a,z,.5):
        bar=int((b-5)//4)%4; onb=(b%1==0)
        if onb and k: M.put('drum',b,kick(),.95); M.kick(b)
        if onb and int(b)%2==0 and claps: M.put('drum',b,clap(),.5)
        if h:
            M.put('drum',b+.25,hat(.018),.13,.3); M.put('drum',b+.75-.5,hat(.02),.08,-.4)
            if not onb: M.put('drum',b,hat(.055),.24,-.1)
        if bs:
            r=RT[bar]
            if not onb: M.put('bass',b,bass(r+12,.2),.5)
            else: M.put('bass',b,bass(r,.16),.42)
            if b%2==1.5: M.put('bass',b+.25,bass(r+24,.1),.32)
def build(M):
    # S1: every bounce plays the next note
    M.put('fx',0,whoosh(M.spb*1.0,.95,300,3000),.18)
    for i,(b,m) in enumerate(zip((1,1.75,2.5,3,3.5,4),(62,66,69,73,74,78))):
        p=-.6+.24*i; M.put('mus',b,marimba(m),.62,p); M.put('mus',b,marimba(m+12,.5),.22,p); M.put('fx',b+.03,boing(m-12),.20,p); M.put('drum',b,kick(),.62); M.put('fx',b+.02,pop(),.1,p)
    M.put('fx',4,whoosh(M.spb*1,.93),.5); 
    # grooves
    M.put('drum',5,boom(),.55)
    groove(M,5,9); groove(M,9,11); groove(M,11,12); 
    for b,c in((5,0),(5.75,0),(6.5,0),(7,0),(7.75,0),(8.25,0)): M.put('mus',b,stab(CH[c],.45,3200),.55)
    for k in range(16):
        b=5.25+k*.22; 
        if b<8.9: M.put('mus',b,marimba([74,78,81,85,86,81,78,73][k%8]+12*(k%3==2),.3),.16,np.sin(k))
    M.put('fx',8.1,whoosh(M.spb*.95,.93),.38)
    for b,c,cu in((9,1,2200),(9.75,1,4600),(10.35,1,2200),(10.8,1,4600)): M.put('mus',b,stab(CH[c],.42,cu),.62)
    M.put('fx',9.0,boing(50,.3,-9),.3);M.put('fx',9.75,boing(50,.35,14),.3);M.put('fx',10.35,boing(54,.3,-9),.3)
    for i,b in enumerate((11.08,11.18,11.28)): M.put('mus',b,marimba(66+4*i,.4),.4,-.5+.5*i)
    M.put('drum',11.5,boom(.6),.6); M.put('fx',11.75,whoosh(M.spb*.55,.5,150,900),.35)
    for b,p in((12.29,.2),(12.40,.5)): M.put('drum',b,clap(),.8,p); M.put('mus',b,marimba(50 if p<.4 else 57,.5),.7,p); M.put('drum',b,kick(),.7)
    M.put('fx',12.2,whoosh(M.spb*.9,.9,300,5000),.35)
    # S4 half-time, wide
    M.put('mus',13,pad((55,62,66,69,74),M.spb*4.1,1700),.55)
    for b,r in((14,31),(15,31),(16,33)):
        M.put('drum',b,boom(.9),.75); M.put('bass',b,bass(r+12,.4),.5); M.kick(b)
        seq=[74,78,81,83,86,90,93,98]
        for k in range(16): M.put('mus',b+.05+k*.055,marimba(seq[k%8]-(12 if k<8 else 0),.35),.17*np.exp(-k*.07),(-1)**k*k/16)
    for b in np.arange(13,17,.5): M.put('drum',b+.25,hat(.018),.12,.4)
    M.put('fx',16,whoosh(M.spb*1,.95),.4)
    # S5
    groove(M,17,20); 
    for b,c in((17,3),(17.75,3),(18.5,3),(19,3),(19.75,3)): M.put('mus',b,stab(CH[3],.4,3600),.5)
    mel=[(17,76),(17.5,73),(17.75,76),(18.25,78),(18.5,81),(19,78),(19.25,76),(19.75,73),(20,81),(20.25,85),(20.5,88)]
    for b,m in mel: M.put('mus',b,marimba(m,.5),.42,.15)
    for b in np.arange(17,20.1,1.0)+.4*0: M.put('fx',b,filt(rng.normal(size=int(.05*SR)),1800)*np.exp(-tt(.05)*70),.45,-.1)
    M.put('drum',20,kick(),.9); M.put('fx',20,whoosh(M.spb*1.0,.97,300,8000),.65); M.put('fx',20,boing(57,.45,19),.22)
    # S6
    M.put('drum',21,boom(1.6),.95)
    M.put('mus',21,pad((50,57,62,66,69,76),M.spb*4.05,2600),.62)
    for k in range(64):
        b=21.1+k*.06; 
        if b<24.8: M.put('mus',b,marimba([86,90,93,97,98,102][int(rng.integers(6))],.3),.085,rng.uniform(-1,1))
    for b in(22,23): M.put('drum',b,kick(),.6)
    t=tt(M.spb*1.9); u=t/t[-1]; M.put('fx',23.1,np.stack([filt(rng.normal(size=len(t)),2500,'high')]*2,1)*(u**3)[:,None],.22)
    t=tt(M.spb*1.9); u=t/t[-1]; M.put('fx',23.1,filt(saw(1,t)*0+np.sin(2*np.pi*np.cumsum(110*2**(u*2.5))/SR),6000)*u**2,.16)
    for k in range(14): b=23.5+1.5*(1-(1-k/14)**1.0); M.put('drum',b,clap(),.08+.022*k)
    # S7
    for i,b in enumerate((25,25.5,26,26.5,27,27.35,27.7)):
        c=[CH[1],CH[1],CH[2],CH[2],CH[3],CH[3],CH[3]][i]; M.put('mus',b,stab(tuple(m+(12 if i>3 else 0) for m in c),.22,5200),.75); M.put('drum',b,kick(),.95); M.put('drum',b,clap(),.45); M.put('mus',b,marimba([78,81,83,86,88,90,93][i],.4),.5,(-1)**i*.4); M.put('bass',b,bass([35,35,31,31,33,33,33][i]+12,.18),.5)
        M.put('drum',b+.25,hat(.03),.2)
    M.put('fx',27.7,filt(rng.normal(size=int(.12*SR)),[500,2500],'band')*np.exp(-tt(.12)*40),.6)
    # S8: same melody returns, dot lands on the last note
    for i,m in enumerate((62,66,69,73,74,78)): M.put('mus',28.05+.09*i,marimba(m,.6),.45,-.6+.24*i)
    M.put('fx',28,whoosh(M.spb*1,.9,300,4000),.22)
    M.put('drum',29,boom(1.3),.9); M.put('mus',29,stab((50,57,62,66,69,74,78),2.2,3400),1.0); M.put('mus',29,marimba(86,1.2),.6); M.put('mus',29,marimba(74,1.2),.5); M.put('bass',29,bass(38,.9),.5)
    for i in range(3): M.put('fx',28.75+.4*i,pop(76+4*i),.16,-.5+.5*i)
    for i in range(7): M.put('mus',30+.1*i,marimba([74,78,81,85,86,90,98][i],.6),.2,-.7+.2*i)
