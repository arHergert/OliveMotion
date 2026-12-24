"""17-21: Laufzyklus (Standbein per IK, Schwungbein per Spline), Schal mit Nachlauf, Sprung, Iris auf den Kopf."""
from motion import *
from common import *
from scipy.interpolate import CubicSpline
TH,SH,TO=138,136,176; GY=880; SPD=358
_hip=CubicSpline([0,.12,.3,.4,.5],[236,220,246,262,236],bc_type='periodic')
def stance(p):
    u=p/.3; lift=48*ei((u-.35)/.65); return 92-217*u,_hip(p)-lift,lift
_t0,_k0=ik(*stance(0)[:2],TH,SH); _t1,_k1=ik(*stance(.3)[:2],TH,SH)
_pt=[.3,.42,.56,.72,.87,1.0]
_th=CubicSpline(_pt,[_t1,D(-24),D(6),D(50),D(62),_t0]); _kn=CubicSpline(_pt,[_k1,D(62),D(118),D(104),D(56),_k0])
_ft=CubicSpline([0,.08,.18,.3,.45,.7,.9,1.0],[D(16),0,0,D(-48),D(-70),D(-35),D(8),D(16)],bc_type='periodic')
def leg(p):
    p%=1
    if p<.3: a,k=ik(*stance(p)[:2],TH,SH)
    else: a,k=float(_th(p)),float(_kn(p))
    return a,k,float(_ft(p))
def phase(b):
    if b<20: return (b-17)/2+.3
    u=b-20; return 1.8+.16*(1-math.exp(-u*2.6))
def runner(b):
    ph=phase(b); hh_=float(_hip((ph%.5))) 
    if b>20: u=b-20; hh_=246+290*(u-.42*u*u) 
    x=930+18*math.sin((b-17)*1.1); hy=GY-22-hh_
    lean=D(13)+D(3)*math.sin(ph*4*math.pi)
    sh=(x+TO*math.sin(lean),hy-TO*math.cos(lean)); hd=(sh[0]+34,sh[1]-104)
    return ph,(x,hy),sh,hd,lean
def shoe(cv,x,y,a,near):
    cv.save(); cv.translate(x,y); cv.rotate(-math.degrees(a)); p=skia.Path(); p.moveTo(-26,-24); p.lineTo(20,-24); p.quadTo(34,-4,66,0); p.quadTo(84,6,80,22); p.lineTo(-30,22); p.quadTo(-42,0,-26,-24); p.close()
    cv.drawPath(p,P('white' if near else (205,210,235))); cv.drawRoundRect(skia.Rect.MakeLTRB(-34,14,82,26),6,6,P('tomato' if near else 'dtom')); cv.restore()
def s5(cv,b,headless=False):
    cv.clear(skia.Color(*rgb('sky'))); sc=(b-17)*SPD
    slow=0
    for i in range(7):
        x=(i*430-sc*.08)%3000-400; y=150+90*((i*37)%4); w=190+60*(i%3)
        cv.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,54),27,27,P('white')); cv.drawRoundRect(skia.Rect.MakeXYWH(x+44,y-38,w*.5,70),35,35,P('white'))
    for i in range(8):
        x=(i*520-sc*.2)%4160-600; r=330+70*((i*5)%3); cv.drawCircle(x,GY+60,r,P('pink'))
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,0,W,GY)); cv.drawCircle(x,GY+60,r*.72,P('dpink')); cv.drawCircle(x,GY+60,r*.42,P('pink')); cv.restore()
    for i in range(9):
        x=(i*470-sc*.45)%4230-400; r=190+60*((i*7)%3); cv.drawOval(skia.Rect.MakeLTRB(x-r*1.7,GY-r*.8,x+r*1.7,GY+r),P((126,210,166)))
    for i in range(10):
        x=(i*390+90*(i%2)-sc*.72)%3900-300; h=230+90*((i*3)%4); sway=5*math.sin(b*math.pi+i)
        cv.drawLine(x,GY,x+sway*2,GY-h,P((30,112,86),1,13)); 
        if i%2: cv.drawCircle(x+sway*3,GY-h,84,P((44,158,118)))
        else:
            for k in range(3):
                p=skia.Path(); yy=GY-h+70-62*k; ww=100-20*k; xx=x+sway*(1+k*.6); p.addPoly([skia.Point(xx-ww,yy),skia.Point(xx+ww,yy),skia.Point(xx,yy-110)],True); cv.drawPath(p,P((44,158,118)))
    cv.drawRect(skia.Rect.MakeLTRB(0,GY,W,H),P('yellow'))
    for i in range(9): 
        x=(i*290-sc)%2610-250; cv.drawRoundRect(skia.Rect.MakeXYWH(x,GY+44,150,14),7,7,P('white'))
    ph,(hx,hy),sh,hd,lean=runner(b)
    alt=max(0,GY-22-hy-240); cv.drawOval(skia.Rect.MakeLTRB(hx-120+alt*.1,GY+8,hx+150-alt*.1,GY+30),P((205,150,20)))
    # dust
    for n in range(-1,7):
        b0=17+(n*.5-.3)*2+1e-9
        t=(b-b0)/.6
        if 0<t<1 and b0<20:
            for k in range(4): cv.drawCircle(hx+60-(b-b0)*SPD-k*26*t-10,GY+4-(18+k*13)*eo(t)*1.0,(20-4*k)*(1-t)+.1,P('white'))
    def limb(p,near):
        a,k,f=leg(p); kx,ky=hx+TH*math.sin(a),hy+TH*math.cos(a); s=a-k; ax,ay=kx+SH*math.sin(s),ky+SH*math.cos(s)
        bend(cv,[(hx,hy),(kx,ky),(ax,ay)],P('ink' if near else (52,46,86),1,50)); shoe(cv,ax,ay,f if (p%1)<.3 or b<20 else f, near)
    def arm(p,near):
        a=D(8)+D(58)*math.sin(2*math.pi*(p+.02))*-1; e=D(82)+D(22)*math.sin(2*math.pi*p)
        if b>20: k=eo(seg(b,20,20.5)); a=mix(a,D(150) if near else D(-120),k); e=mix(e,D(20),k)
        ex,ey=sh[0]-4+98*math.sin(a),sh[1]+20+98*math.cos(a); wx,wy=ex+92*math.sin(a+e),ey+92*math.cos(a+e)
        bend(cv,[(sh[0]-4,sh[1]+20),(ex,ey),(wx,wy)],P('tomato' if near else 'dtom',1,36)); cv.drawLine(sh[0]-4,sh[1]+20,mix(sh[0]-4,ex,.55),mix(sh[1]+20,ey,.55),P('blue' if near else 'dblue',1,50)); cv.drawCircle(wx,wy,25,P('tomato' if near else 'dtom'))
    arm(ph+.5,False); limb(ph+.5,False)
    # scarf
    up,lo=[],[]
    nx,ny=sh[0]+6,sh[1]-18
    for i in range(15):
        bb=b-i*.045; _,_,s2_,_,_=runner(max(17.0,bb)) if bb<=20.98 else runner(bb)
        yy=s2_[1]-18+i*2.2+ (i*2.3)*math.sin(b*2*math.pi-i*.62); up.append((nx-i*21,yy-19+i*.25)); lo.append((nx-i*21,yy+19-i*.1))
    p=skia.Path(); p.addPoly([skia.Point(*q) for q in up+lo[::-1]],True); cv.drawPath(p,P('white'))
    cv.drawLine(hx,hy-8,sh[0],sh[1]+22,P('blue',1,104)); cv.drawLine(sh[0]-22,sh[1]-20,sh[0]+34,sh[1]-26,P('white',1,40))
    limb(ph,True); ball(cv,hd[0],hd[1],HR); arm(ph,True)
    if b>20.3:
        k=eio(seg(b,20.3,20.95)); r=mix(1250,HR,k); p=skia.Path(); p.addRect(skia.Rect.MakeWH(W,H)); p.addCircle(hd[0],hd[1],r); p.setFillType(skia.PathFillType.kEvenOdd); cv.drawPath(p,P('ink')); ball(cv,hd[0],hd[1],HR)
def headpos(b): return runner(b)[3]

def draw(c, b, S): s5(c, b + 17)
