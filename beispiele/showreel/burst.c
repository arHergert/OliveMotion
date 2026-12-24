#include <math.h>
#include <stdint.h>
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API
#endif
typedef struct{float x,y,z;}V;
static inline V v(float a,float b,float c){V r={a,b,c};return r;}
static inline V ad(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline V sb(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V ml(V a,float s){return v(a.x*s,a.y*s,a.z*s);}
static inline V mv(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dt(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V nm(V a){return ml(a,1.f/sqrtf(dt(a,a)));}
static inline V cr(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline uint32_t hsh(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
static inline float fr(float x){return x-floorf(x);}
/* ---------- particles ---------- */
static float rnd(uint32_t*s){*s=hsh(*s+0x9e3779b9u);return (*s>>8)/16777216.f;}
static float eio(float x){x=x<0?0:x>1?1:x;return x<.5f?4*x*x*x:1-powf(-2*x+2,3)/2;}
static V knot(float th){float r=2+cosf(3*th);return v(r*cosf(2*th),r*sinf(2*th),-1.5f*sinf(3*th));}
API void particles(int W,int H,int n,int seed,float s0,float s1,int sub,float hx,float hy,float px,const float*pal,float*out){
  for(int i=0;i<n;i++){uint32_t sd=hsh(i*7919u+seed);float u=rnd(&sd),a=rnd(&sd)*6.2831853f,q=rnd(&sd),e=rnd(&sd),z=rnd(&sd)*2-1,ph=rnd(&sd)*6.2831853f,g=rnd(&sd);
    float cr_=sqrtf(1-z*z);V dir=v(cr_*cosf(ph),z,cr_*sinf(ph));
    int strand=(int)(a/6.2831853f*7);
    float aa=(strand+.5f*powf(q,2))*6.2831853f/7;float tr=(g<.75f?1.f:sqrtf(g*2.f*e+.2f))*.42f;
    float cu=fr(u*2+strand/7.f);int c0=((int)(strand))%5;const float*P=pal+3*c0;const float*P2=pal+3*((c0+1)%5);
    float m=.5f+.5f*sinf(cu*6.2831853f);
    for(int k=0;k<sub;k++){float s=s0+(s1-s0)*(k+.5f*e+.25f)/sub;
      float R=1050*(.12f+.88f*powf(e,.7f))*(1-expf(-2.6f*s));
      float w1=eio((s-.30f-.35f*u)/.75f),w2=eio((s-1.75f-.45f*q)/.65f);
      V b=v(0,0,0),K=v(0,0,0),Q=v(0,0,0);float ca,sa;
      if(w1<1&&w2<1){b=ml(dir,R);
      float sw=1.4f*(1-expf(-s*1.5f));float cs=cosf(sw),sn=sinf(sw);b=v(b.x*cs-b.y*sn+hx,b.x*sn+b.y*cs+hy,b.z);}
      if(w1>0&&w2<1){float th=6.2831853f*(u+.05f*s);K=knot(th);V K1=knot(th+.01f);V T=nm(sb(K1,K));V nn=nm(cr(T,v(0,.1f,1))),bb=cr(T,nn);
      float tw=aa+th*4+s*1.6f;K=ad(K,ad(ml(nn,tr*cosf(tw)),ml(bb,tr*sinf(tw))));K=ml(K,128);
      float ya=s*.85f-1.2f;ca=cosf(ya);sa=sinf(ya);K=v(K.x*ca+K.z*sa,K.y,-K.x*sa+K.z*ca);
      float xa=.35f+.2f*sinf(s);ca=cosf(xa);sa=sinf(xa);K=v(K.x,K.y*ca-K.z*sa,K.y*sa+K.z*ca);}
      /* sphere of latitude ribbons */
      float la=asinf(z);float band=floorf((la/3.14159f+.5f)*22)/22*3.14159f-1.5707f+.07f;float lo=ph+s*(1.1f+.8f*cosf(band*4))+band*2;
      if(w2>0){float Rr=350*(1+.10f*sinf(lo*5+band*6+s*5));Q=ml(v(cosf(band)*cosf(lo),sinf(band),cosf(band)*sinf(lo)),Rr);
      float tl=.4f;ca=cosf(tl);sa=sinf(tl);Q=v(Q.x*ca-Q.y*sa,Q.x*sa+Q.y*ca,Q.z);}
      float w3=(s-3.0f-.25f*g)/.68f;w3=w3<0?0:w3>1?1:w3;w3=w3*w3*w3;
      V p=ad(ml(b,1-w1),ml(K,w1));p=ad(ml(p,1-w2),ml(Q,w2));
      float am=170*(4*w1*(1-w1)+4*w2*(1-w2))+60*(1-w1)*(1-expf(-3*s));
      p.x+=am*sinf(p.y*.008f+s*2+p.z*.005f);p.y+=am*sinf(p.z*.009f+s*1.7f+p.x*.006f);p.z+=am*sinf(p.x*.007f+1.3f*s);
      if(w3>0){float sr=w3*2.6f;ca=cosf(sr);sa=sinf(sr);float kf=1-w3*.80f;p=v((p.x*ca-p.y*sa)*kf,(p.x*sa+p.y*ca)*kf,p.z*kf);}
      float pz=1300/(1300+p.z);if(pz<=0||pz>6)continue;float X=W*.5f+p.x*pz*px,Y=H*.5f+p.y*pz*px;
      float I=(.35f+.65f*(1-(p.z+400)/800));I=I<.12f?.12f:I>1.5f?1.5f:I;
      float col[3];int bi=((int)floorf((la/3.14159f+.5f)*22)+4)*3%5;const float*PS=pal+3*bi;float bq=fr(ph/6.2831853f*3+e*.55f)*5;int b1=((int)bq)%5;const float*PB=pal+3*b1;for(int c=0;c<3;c++){float x=P[c]*(1-m)+P2[c]*m;x=PB[c]*(1-w1)+x*w1;x=x*(1-w2)+PS[c]*w2;col[c]=x*I/sub;}
      float coc=fabsf(p.z+60)*.0045f*pz*px;int r=(int)(coc);if(r>4)r=4;
      int ix=(int)floorf(X),iy=(int)floorf(Y);
      if(ix<6||iy<6||ix>=W-7||iy>=H-7)continue;
      if(r<1){float fx=X-ix,fy=Y-iy;float ww[4]={(1-fx)*(1-fy),fx*(1-fy),(1-fx)*fy,fx*fy};
        for(int c=0;c<3;c++){out[3*(iy*W+ix)+c]+=col[c]*ww[0];out[3*(iy*W+ix+1)+c]+=col[c]*ww[1];out[3*((iy+1)*W+ix)+c]+=col[c]*ww[2];out[3*((iy+1)*W+ix+1)+c]+=col[c]*ww[3];}}
      else{int cnt=0;for(int j=-r;j<=r;j++)for(int l=-r;l<=r;l++)cnt+=(j*j+l*l<=r*r+1);float iw=1.f/cnt;
        for(int j=-r;j<=r;j++)for(int l=-r;l<=r;l++)if(j*j+l*l<=r*r+1){float*o=out+3*((iy+j)*W+ix+l);o[0]+=col[0]*iw;o[1]+=col[1]*iw;o[2]+=col[2]*iw;}}
    }}}
