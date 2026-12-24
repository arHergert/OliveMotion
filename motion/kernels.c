#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API
#endif
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}V;
static inline V v(float a,float b,float c){V r={a,b,c};return r;}
static inline V ad(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline V sb(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V ml(V a,float s){return v(a.x*s,a.y*s,a.z*s);}
static inline V mv(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dt(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V nm(V a){return ml(a,1.f/sqrtf(dt(a,a)));}
static inline V cr(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
#define N 96
#define HW .47f
typedef struct{const float*h;const float*col;float hmax;V bc,bs;V ballcol;}S;
typedef struct{float t;V n;V p;V col;int kind;}Hit; /*0 sky 1 pin 2 ball*/
static int ballhit(const S*s,V o,V d,float*t,V*n){ /* ellipsoid */
  V oc=sb(o,s->bc);V O=v(oc.x/s->bs.x,oc.y/s->bs.y,oc.z/s->bs.z),D=v(d.x/s->bs.x,d.y/s->bs.y,d.z/s->bs.z);
  float a=dt(D,D),b=dt(O,D),c=dt(O,O)-1,q=b*b-a*c;if(q<0)return 0;float r=(-b-sqrtf(q))/a;if(r<1e-3f)return 0;
  *t=r;V P=ad(O,ml(D,r));*n=nm(v(P.x/s->bs.x,P.y/s->bs.y,P.z/s->bs.z));return 1;}
static int trace(const S*s,V o,V d,float tmax,Hit*H,int any,int noball){
  float best=tmax;int k=0;V n;float t;
  if(!noball&&ballhit(s,o,d,&t,&n)&&t<best){best=t;k=2;if(any)return 1;H->n=n;H->col=s->ballcol;}
  float t0=1e-3f;
  if(o.y>s->hmax){if(d.y>=0)goto end;t0=(s->hmax-o.y)/d.y;}
  if(t0<best){
    V p=ad(o,ml(d,t0));
    int cx=(int)floorf(p.x),cz=(int)floorf(p.z);
    int sx=d.x>0?1:-1,sz=d.z>0?1:-1;
    float ix=fabsf(d.x)<1e-8f?1e8f:1.f/d.x,iz=fabsf(d.z)<1e-8f?1e8f:1.f/d.z,iy=fabsf(d.y)<1e-8f?1e8f:1.f/d.y;
    float tx=t0+((cx+(sx>0))-p.x)*ix,tz=t0+((cz+(sz>0))-p.z)*iz;
    float dx=fabsf(ix),dz=fabsf(iz);float tc=t0;
    for(int it=0;it<160;it++){
      int gx=cx+N/2,gz=cz+N/2;
      if(tc>best)break;
      if(gx<0||gz<0||gx>=N||gz>=N){ if(it>0)break; else break;}
      float h=s->h[gz*N+gx];
      float x0=cx+.5f-HW,x1=cx+.5f+HW,z0=cz+.5f-HW,z1=cz+.5f+HW;
      float a=(x0-o.x)*ix,b=(x1-o.x)*ix;float ax=fminf(a,b),bx=fmaxf(a,b);
      a=(z0-o.z)*iz;b=(z1-o.z)*iz;float az=fminf(a,b),bz=fmaxf(a,b);
      a=(-9.f-o.y)*iy;b=(h-o.y)*iy;float ay=fminf(a,b),by=fmaxf(a,b);
      float tn=fmaxf(ax,fmaxf(ay,az)),tf=fminf(bx,fminf(by,bz));
      if(tn<tf&&tn>1e-3f&&tn<best){
        if(any)return 1;
        best=tn;k=1;V P=ad(o,ml(d,tn));V nn=tn==ax?v(-sx,0,0):tn==az?v(0,0,-sz):v(0,1,0);
        /* bevel */
        float B=.09f;float ex=fabsf(P.x-(cx+.5f))-(HW-B),ez=fabsf(P.z-(cz+.5f))-(HW-B),ey=P.y-(h-B);
        V q=v(ex>0?ex/B*(P.x>cx+.5f?1:-1):0,ey>0?ey/B:0,ez>0?ez/B*(P.z>cz+.5f?1:-1):0);
        if(dt(q,q)>1e-4f){nn=nm(ad(ml(nn,.25f),q));}
        H->n=nn;const float*c=s->col+3*(gz*N+gx);H->col=v(c[0],c[1],c[2]);break;}
      if(d.y>=0&&o.y+d.y*tc>s->hmax)break;
      if(tx<tz){tc=tx;tx+=dx;cx+=sx;}else{tc=tz;tz+=dz;cz+=sz;}
    }
  }
end:
  if(!any&&k==0&&d.y<0){float t2=(-3.f-o.y)/d.y;V P=ad(o,ml(d,t2));int gx=(int)floorf(P.x)+N/2,gz=(int)floorf(P.z)+N/2;if(gx>=0&&gz>=0&&gx<N&&gz<N&&t2>1e-3f&&t2<best){best=t2;k=1;H->n=v(0,1,0);const float*c=s->col+3*(gz*N+gx);H->col=v(c[0]*.25f,c[1]*.25f,c[2]*.25f);}}
  H->kind=k;H->t=best;return k;
}
static inline uint32_t hsh(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
static inline float fr(float x){return x-floorf(x);}
static V SKY,SUN;static float FOG0=26,FOG1=44;
static V direct(const S*s,V p,V n,float r1,float r2){
  V L=nm(ad(SUN,v((r1-.5f)*.34f,(r2-.5f)*.2f,(r2-.5f)*-.34f)));float c=dt(n,L);if(c<=0)return v(0,0,0);
  Hit h;if(trace(s,ad(p,ml(n,.004f)),L,60,&h,1,0))return v(0,0,0);
  return ml(v(1.0f,.97f,.92f),c*.78f);}
static V hemi(V n,float a,float b){float ph=6.2831853f*a,r=sqrtf(b);V t=nm(fabsf(n.y)<.9f?cr(n,v(0,1,0)):cr(n,v(1,0,0))),bt=cr(n,t);
  return ad(ad(ml(t,cosf(ph)*r),ml(bt,sinf(ph)*r)),ml(n,sqrtf(1-b)));}
static V amb(V d){float k=.5f+.5f*d.y;return v(.50f+.16f*k,.48f+.18f*k,.52f+.22f*k);}
/* per-sample: cam 12 floats (pos,right,up,fwd), f ; ball 6 */
API void render3d(int W,int H,int Y0,int Y1,int ns,const float*cam,float f,const float*ball,const float*hs,const float*cols,const float*hm,const float*sky,const float*bcol,int frame,float*out,float*guide){
  SKY=v(sky[0],sky[1],sky[2]);SUN=nm(v(-.55f,1.f,-.35f));
  for(int y=Y0;y<Y1;y++)for(int x=0;x<W;x++){
    uint32_t h0=hsh(x*1973u+y*9277u+frame*26699u);float o1=(h0&0xffff)/65536.f,o2=(h0>>16)/65536.f;uint32_t h1=hsh(h0+77);float o3=(h1&0xffff)/65536.f,o4=(h1>>16)/65536.f;
    V acc=v(0,0,0);V gn=v(0,0,0);V ga=v(0,0,0);float gd=0;
    for(int k=0;k<ns;k++){
      const float*c=cam+12*k,*b=ball+6*k;
      S s={hs+k*N*N,cols+k*N*N*3,hm[k],v(b[0],b[1],b[2]),v(b[3],b[4],b[5]),v(bcol[0],bcol[1],bcol[2])};
      float jx=fr(o1+k*.7548777f),jy=fr(o2+k*.5698403f);
      float px=(x+jx-W*.5f)/f,py=-(y+jy-H*.5f)/f;
      V o=v(c[0],c[1],c[2]);V d=nm(ad(ad(ml(v(c[3],c[4],c[5]),px),ml(v(c[6],c[7],c[8]),py)),v(c[9],c[10],c[11])));
      Hit h;V L;
      if(!trace(&s,o,d,200,&h,0,0)){L=SKY;ga=ad(ga,v(1,1,1));acc=ad(acc,L);gd+=60;continue;}
      V p=ad(o,ml(d,h.t));V n=h.n;if(dt(n,d)>0)n=nm(sb(n,ml(d,1.01f*dt(n,d))));
      float a1=fr(o3+k*.8191725f),a2=fr(o4+k*.6710436f),a3=fr(o1+.31f+k*.5497004f),a4=fr(o2+.17f+k*.6180340f);
      V E=direct(&s,p,n,a1,a2);
      V w=hemi(n,a3,a4);Hit g;V P=ad(p,ml(n,.004f));
      if(!trace(&s,P,w,40,&g,0,0))E=ad(E,ml(amb(w),.62f));
      else{V gp=ad(P,ml(w,g.t));V e=direct(&s,gp,g.n,a2,a1);e=ad(e,v(.17f,.16f,.18f));E=ad(E,mv(ml(g.col,.9f),e));}
      L=mv(h.col,E);
      if(h.kind==2){V r=sb(d,ml(n,2*dt(d,n)));float fc=.04f+.96f*powf(1-fmaxf(0,-dt(d,n)),5);fc*=.8f;V R;Hit q;
        if(!trace(&s,P,r,60,&q,0,1)){R=v(1,1,1);float sp=dt(r,SUN);R=ml(amb(r),1.1f);if(sp>.965f)R=ad(R,v(9,9,8.5f));}
        else R=mv(q.col,v(.6f,.6f,.6f));
        L=ad(ml(L,1-fc),ml(R,fc));}
      float ft=h.t;if(d.y<-1e-3f){float ts=-o.y/d.y;if(ts<ft)ft=ts;}float fg=(ft-FOG0)/(FOG1-FOG0);fg=fg<0?0:fg>1?1:fg;fg=fg*fg*(3-2*fg);
      if(h.kind==1){L=ad(ml(L,1-fg),ml(SKY,fg));}
      acc=ad(acc,L);gn=ad(gn,n);ga=ad(ga,h.col);gd+=h.t;}
    float i=1.f/ns;float*q=out+3*(y*W+x);q[0]=acc.x*i;q[1]=acc.y*i;q[2]=acc.z*i;
    float*g=guide+7*(y*W+x);g[0]=gn.x*i;g[1]=gn.y*i;g[2]=gn.z*i;g[3]=ga.x*i;g[4]=ga.y*i;g[5]=ga.z*i;g[6]=gd*i;
  }}
API void denoise(int W,int H,int Y0,int Y1,const float*in,const float*g,float*out,int step,float sc){
  for(int y=Y0;y<Y1;y++)for(int x=0;x<W;x++){int i=y*W+x;const float*G=g+7*i,*C=in+3*i;float s0=0,s1=0,s2=0,sw=0;
    for(int j=-2;j<=2;j++)for(int k=-2;k<=2;k++){int X=x+k*step,Y=y+j*step;if(X<0||Y<0||X>=W||Y>=H)continue;int q=Y*W+X;const float*Q=g+7*q,*D=in+3*q;
      float dn=0;for(int m=0;m<6;m++){float e=G[m]-Q[m];dn+=e*e;}float dz=(G[6]-Q[6])/(G[6]*.03f+.05f);
      float dc=0;for(int m=0;m<3;m++){float e=C[m]-D[m];dc+=e*e;}
      float w=1.f/(1+dn*180)/(1+dz*dz)*expf(-dc*sc)*(3-abs(j))*(3-abs(k));w*=w>0;
      s0+=w*D[0];s1+=w*D[1];s2+=w*D[2];sw+=w;}
    out[3*i]=s0/sw;out[3*i+1]=s1/sw;out[3*i+2]=s2/sw;}}


/* ---------- Motion Blur: RGBA8 aufsummieren und mitteln ---------- */
API void acc_add(const uint8_t*restrict s,uint16_t*restrict d,long n){for(long i=0;i<n;i++)d[i]+=s[i];}
API void acc_div(const uint16_t*restrict s,uint8_t*restrict d,long n,int k){float q=1.f/k;for(long i=0;i<n;i++)d[i]=(uint8_t)(s[i]*q+.5f);}
/* ---------- Partikel: Position am Anfang und Ende des Shutters -> weiche Lichtspur ----------
   a,b: n*3 (x,y in Ausgabepixeln, z = Unschaerferadius), col: n*3 linear, out: H*W*3 additiv */
API void splat(int W,int H,int n,int sub,const float*a,const float*b,const float*col,float*out){
  for(int i=0;i<n;i++){const float*A=a+3*i,*B=b+3*i,*c=col+3*i;float is=1.f/sub;uint32_t s=(uint32_t)i*2654435761u;s^=s>>15;float j=(s&0xffff)/65536.f;
    for(int k=0;k<sub;k++){float u=(k+j)*is,X=A[0]+(B[0]-A[0])*u,Y=A[1]+(B[1]-A[1])*u,z=A[2]+(B[2]-A[2])*u;int r=(int)z;if(r<0)r=0;if(r>12)r=12;
      if(!(X>r+1&&Y>r+1&&X<W-r-2&&Y<H-r-2))continue;int ix=(int)X,iy=(int)Y;
      if(r<1){float fx=X-ix,fy=Y-iy,w[4]={(1-fx)*(1-fy),fx*(1-fy),(1-fx)*fy,fx*fy};float*o=out+3*(iy*W+ix),*p=o+3*W;
        for(int m=0;m<3;m++){float q=c[m]*is;o[m]+=q*w[0];o[m+3]+=q*w[1];p[m]+=q*w[2];p[m+3]+=q*w[3];}}
      else{int cnt=0;for(int y=-r;y<=r;y++)for(int x=-r;x<=r;x++)cnt+=(x*x+y*y<=r*r+1);float q=is/cnt;
        for(int y=-r;y<=r;y++)for(int x=-r;x<=r;x++)if(x*x+y*y<=r*r+1){float*o=out+3*((iy+y)*W+ix+x);o[0]+=c[0]*q;o[1]+=c[1]*q;o[2]+=c[2]*q;}}
    }}}
