#version 430
uniform vec2 res; uniform float f; uniform vec3 cp,cr,cu,cf,bc,bs,bcol,SKY; uniform float hmax; uniform int k; uniform uint frame; uniform vec2 FOG;
uniform sampler2DArray fld;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2;
const int N=96; const float HW=.47;
struct Hit{float t;vec3 n;vec3 col;int kind;};
vec4 cell(int x,int z){return texelFetch(fld,ivec3(x,z,k),0);}
bool ballhit(vec3 o,vec3 d,out float t,out vec3 n){vec3 O=(o-bc)/bs,D=d/bs;float a=dot(D,D),b=dot(O,D),c=dot(O,O)-1.,q=b*b-a*c;t=0.;n=vec3(0);if(q<0.)return false;float r=(-b-sqrt(q))/a;if(r<1e-3)return false;t=r;n=normalize((O+D*r)/bs);return true;}
int trace(vec3 o,vec3 d,float tmax,out Hit H,bool any_,bool noball){
  float best=tmax;int kd=0;vec3 n;float t;H.n=vec3(0,1,0);H.col=vec3(0);H.t=tmax;H.kind=0;
  if(!noball&&ballhit(o,d,t,n)&&t<best){best=t;kd=2;if(any_)return 1;H.n=n;H.col=bcol;}
  float t0=1e-3;bool go=true;
  if(o.y>hmax){if(d.y>=0.)go=false;else t0=(hmax-o.y)/d.y;}
  if(go&&t0<best){
    vec3 p=o+d*t0;int cx=int(floor(p.x)),cz=int(floor(p.z));int sx=d.x>0.?1:-1,sz=d.z>0.?1:-1;
    float ix=abs(d.x)<1e-8?1e8:1./d.x,iz=abs(d.z)<1e-8?1e8:1./d.z,iy=abs(d.y)<1e-8?1e8:1./d.y;
    float tx=t0+(float(cx+(sx>0?1:0))-p.x)*ix,tz=t0+(float(cz+(sz>0?1:0))-p.z)*iz,dx=abs(ix),dz=abs(iz),tc=t0;
    for(int it=0;it<160;it++){
      int gx=cx+N/2,gz=cz+N/2;if(tc>best||gx<0||gz<0||gx>=N||gz>=N)break;
      vec4 c=cell(gx,gz);float h=c.a;vec2 m=vec2(cx,cz)+.5;
      float a=(m.x-HW-o.x)*ix,b=(m.x+HW-o.x)*ix,ax=min(a,b),bx=max(a,b);a=(m.y-HW-o.z)*iz;b=(m.y+HW-o.z)*iz;float az=min(a,b),bz=max(a,b);
      a=(-9.-o.y)*iy;b=(h-o.y)*iy;float ay=min(a,b),by=max(a,b),tn=max(ax,max(ay,az)),tf=min(bx,min(by,bz));
      if(tn<tf&&tn>1e-3&&tn<best){if(any_)return 1;best=tn;kd=1;vec3 P=o+d*tn,nn=tn==ax?vec3(-sx,0,0):tn==az?vec3(0,0,-sz):vec3(0,1,0);
        const float B=.09;float ex=abs(P.x-m.x)-(HW-B),ez=abs(P.z-m.y)-(HW-B),ey=P.y-(h-B);
        vec3 q=vec3(ex>0.?ex/B*(P.x>m.x?1.:-1.):0.,ey>0.?ey/B:0.,ez>0.?ez/B*(P.z>m.y?1.:-1.):0.);if(dot(q,q)>1e-4)nn=normalize(nn*.25+q);
        H.n=nn;H.col=c.rgb;break;}
      if(d.y>=0.&&o.y+d.y*tc>hmax)break;
      if(tx<tz){tc=tx;tx+=dx;cx+=sx;}else{tc=tz;tz+=dz;cz+=sz;}
    }}
  if(!any_&&kd==0&&d.y<0.){float t2=(-3.-o.y)/d.y;vec3 P=o+d*t2;int gx=int(floor(P.x))+N/2,gz=int(floor(P.z))+N/2;
    if(gx>=0&&gz>=0&&gx<N&&gz<N&&t2>1e-3&&t2<best){best=t2;kd=1;H.n=vec3(0,1,0);H.col=cell(gx,gz).rgb*.25;}}
  H.kind=kd;H.t=best;return any_?0:kd;}
uint hsh(uint x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;}
const vec3 SUN=normalize(vec3(-.55,1.,-.35));
vec3 direct(vec3 p,vec3 n,float r1,float r2){vec3 L=normalize(SUN+vec3((r1-.5)*.34,(r2-.5)*.2,(r2-.5)*-.34));float c=dot(n,L);if(c<=0.)return vec3(0);Hit h;if(trace(p+n*.004,L,60.,h,true,false)!=0)return vec3(0);return vec3(1.,.97,.92)*c*.78;}
vec3 hemi(vec3 n,float a,float b){float ph=6.2831853*a,r=sqrt(b);vec3 t=normalize(abs(n.y)<.9?cross(n,vec3(0,1,0)):cross(n,vec3(1,0,0))),bt=cross(n,t);return t*cos(ph)*r+bt*sin(ph)*r+n*sqrt(1.-b);}
vec3 amb(vec3 d){float q=.5+.5*d.y;return vec3(.50+.16*q,.48+.18*q,.52+.22*q);}
void main(){
  uint x=uint(gl_FragCoord.x),y=uint(gl_FragCoord.y);uint h0=hsh(x*1973u+y*9277u+frame*26699u),h1=hsh(h0+77u);
  float r1=float(h0&0xffffu)/65536.,r2=float(h0>>16)/65536.,r3=float(h1&0xffffu)/65536.,r4=float(h1>>16)/65536.,K=float(k);
  float jx=fract(r1+K*.7548777),jy=fract(r2+K*.5698403);
  float px=(float(x)+jx-res.x*.5)/f,py=-(float(y)+jy-res.y*.5)/f;vec3 o=cp,d=normalize(cr*px+cu*py+cf);
  Hit h;if(trace(o,d,200.,h,false,false)==0){o0=vec4(SKY,1);o1=vec4(0,0,0,60);o2=vec4(1);return;}
  vec3 p=o+d*h.t,n=h.n;if(dot(n,d)>0.)n=normalize(n-d*1.01*dot(n,d));
  float a1=fract(r3+K*.8191725),a2=fract(r4+K*.6710436),a3=fract(r1+.31+K*.5497004),a4=fract(r2+.17+K*.6180340);
  vec3 E=direct(p,n,a1,a2),w=hemi(n,a3,a4),P=p+n*.004;Hit g;
  if(trace(P,w,40.,g,false,false)==0)E+=amb(w)*.62;else{vec3 e=direct(P+w*g.t,g.n,a2,a1)+vec3(.17,.16,.18);E+=g.col*.9*e;}
  vec3 L=h.col*E;
  if(h.kind==2){vec3 r=d-n*2.*dot(d,n);float fc=(.04+.96*pow(1.-max(0.,-dot(d,n)),5.))*.8;vec3 R;Hit q;if(trace(P,r,60.,q,false,true)==0){R=amb(r)*1.1;if(dot(r,SUN)>.965)R+=vec3(9,9,8.5);}else R=q.col*.6;L=mix(L,R,fc);}
  float ft=h.t;if(d.y<-1e-3){float ts=-o.y/d.y;if(ts<ft)ft=ts;}float fg=smoothstep(FOG.x,FOG.y,ft);if(h.kind==1)L=mix(L,SKY,fg);
  o0=vec4(L,1);o1=vec4(n,h.t);o2=vec4(h.col,1);}
