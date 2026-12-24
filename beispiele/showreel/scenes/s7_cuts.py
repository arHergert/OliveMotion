"""25-28: Sieben Match Cuts, der Punkt bleibt exakt in der Mitte (r=150)."""
from motion import *
from common import *
CUTS=[25,25.5,26,26.5,27,27.35,27.7,28.0]
def s7(cv,b,idx):
    b0=CUTS[idx]; t=(b-b0)*SPB; u=seg(b,b0,CUTS[idx+1]); cx,cy,R=960,540,150
    pop=1+.16*math.exp(-t*16)*math.cos(t*30); D_=lambda: ball(cv,cx,cy,R*pop); e=eo5(t/.2)
    bg=lambda n: cv.clear(skia.Color(*rgb(n)))
    if idx==0:
        bg('blue'); op=290*spring(t,22,14); 
        for k in range(9):
            a=math.pi*(1.14+.72*k/8); r0=600; L=110*e; x=cx+math.cos(a)*r0; y=cy+60+math.sin(a)*r0*.78
            cv.drawLine(x,y,x+math.cos(a)*L,y+math.sin(a)*L,P('white',1,26))
        p=skia.Path(); p.moveTo(cx-560,cy); p.quadTo(cx,cy-op*2,cx+560,cy); p.quadTo(cx,cy+op*2,cx-560,cy); p.close()
        cv.save(); cv.clipPath(p,skia.ClipOp.kIntersect,True); cv.drawPaint(P('white')); D_(); cv.drawCircle(cx,cy,mix(95,62,e),P('ink')); cv.drawCircle(cx+48,cy-48,26,P('white')); cv.restore()
    elif idx==1:
        bg('yellow'); r=mix(170,440,e); cv.drawCircle(cx,cy,r,P('ink'))
        cv.save(); cv.translate(cx,cy); cv.rotate(t*300)
        for k in range(2):
            p=skia.Path(); p.moveTo(0,0); p.arcTo(skia.Rect.MakeLTRB(-r,-r,r,r),180*k,26,False); p.close(); cv.drawPath(p,P((66,58,104)))
        for q in(210,260,310,360,405):
            if q<r: cv.drawCircle(0,0,q,P((78,70,112),1,3))
        cv.drawCircle(0,0,R*pop,P('tomato')); cv.drawArc(skia.Rect.MakeLTRB(-104,-104,104,104),20,110,False,P('yellow',1,14)); cv.drawArc(skia.Rect.MakeLTRB(-104,-104,104,104),200,60,False,P('yellow',1,14)); cv.drawCircle(0,0,18,P('yellow')); cv.restore()
        cv.save(); cv.translate(1560,190); cv.rotate(mix(-28,0,e)); cv.drawLine(0,0,-40,430,P('white',1,26)); cv.drawLine(-40,430,-250,560,P('white',1,26)); cv.drawLine(-225,545,-290,585,P('tomato',1,54,False)); cv.drawCircle(0,0,62,P('white')); cv.drawCircle(0,0,26,P('ink')); cv.restore()
    elif idx==2:
        bg('green'); cv.save(); cv.translate(cx,cy); cv.rotate(mix(-70,0,e)+t*40)
        for k in range(14):
            s=spring(t-.004*k,20,11); cv.save(); cv.rotate(k*360/14); cv.drawOval(skia.Rect.MakeLTRB(-58,-(120+320*s),58,-90),P('white' if k%2 else 'pink')); cv.restore()
        cv.restore(); D_()
        for k in range(12):
            a=k*2.4; r=60+24*(k%3); cv.drawCircle(cx+r*math.cos(a),cy+r*math.sin(a),9,P('yellow'))
    elif idx==3:
        bg('pink')
        for k,q in enumerate((520,400,280)):
            cv.drawCircle(cx,cy,q*spring(t-.02*k,18,10)+.1,P([(255,156,170),(255,132,140),(255,106,104)][k]))
        D_(); cv.drawRect(skia.Rect.MakeLTRB(0,600,W,H),P('blue'))
        for k in range(8):
            y=632+k*46+10*k; w=(330-26*k+40*math.sin(b*9+k*1.9))*e; cv.drawLine(cx-w/2+22*math.sin(b*7+k*2),y,cx+w/2+22*math.sin(b*7+k*2),y,P('tomato',1,20))
        for k in range(12):
            x=(k*397+t*90)%W; y=650+(k*131)%380
            if abs(x-cx)>290: cv.drawLine(x,y,x+110,y,P('sky',1,10))
    elif idx==4:
        k=eio(seg(t,.03,.15)); c=cmix('white','mint',k); cv.clear(skia.Color(*[int(v) for v in cmix('sky','pink',k)])); tx=mix(cx+240,cx-240,k)
        cv.drawRoundRect(skia.Rect.MakeLTRB(tx-440,cy-200,tx+440,cy+200),200,200,P(c)); st=1+.25*math.sin(math.pi*k); ball(cv,cx,cy,R*pop,st,1/st)
    elif idx==5:
        bg('ink')
        for k in range(60): cv.drawCircle((k*733)%W,(k*419)%H,2+(k%4)*1.4,P('white',.5+.5*math.sin(k+t*20)))
        def ring(front):
            cv.save(); cv.translate(cx,cy); cv.rotate(-18+8*u); s=spring(t,20,11); 
            cv.clipRect(skia.Rect.MakeLTRB(-900,0,900,600) if front else skia.Rect.MakeLTRB(-900,-600,900,0))
            for r,c,w in((330,'yellow',34),(400,'pink',22),(455,'sky',10)): cv.drawOval(skia.Rect.MakeLTRB(-r*s,-r*.27*s,r*s,r*.27*s),P(c,1,w))
            cv.restore()
        ring(False); D_(); ring(True)
        a=t*9+2.2; cv.drawCircle(cx+640*math.cos(a),cy-60+250*math.sin(a),38,P('white'))
    elif idx==6:
        bg('sky'); hit=.075; sh=(18*wob(t-hit,60,14) if t>hit else 0)
        cv.translate(sh,0)
        for r,c in((450,'tomato'),(350,'white'),(250,'blue')) : cv.drawCircle(cx,cy,r*spring(t+.02,24,13),P(c))
        cv.drawCircle(cx,cy,185,P('white')); D_(); k=ei(seg(t,0,hit)); x,y=mix(cx+900,cx+20,k),mix(cy-620,cy-14,k); dx,dy=880/1076,-606/1076
        cv.drawLine(x,y,x+dx*420,y+dy*420,P('ink',1,18))
        for s in range(3):
            q=300+s*46; bx,by=x+dx*q,y+dy*q; cv.drawLine(bx,by,bx+dx*56-dy*46,by+dy*56+dx*46,P('green',1,16)); cv.drawLine(bx,by,bx+dx*56+dy*46,by+dy*56-dx*46,P('green',1,16))


def draw(c, b, S):
    i = max(k for k in range(7) if CUTS[k] <= S.b + 25 + 1e-9)   # Schnitt gilt fuer das ganze Bild, auch im Shutter
    s7(c, min(b + 25, CUTS[i + 1] - 1e-4), i)
