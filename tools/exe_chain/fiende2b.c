/* Fiendeskip for TW2: seiler (jage / sirkle / flykte / patrulje etter RCs oppførsler), skyter, tar skade, synker.
   Bygges av make_fiende2.py (gcc -m32, fast adresse). Alle adresser kommer fra fiende_adr.h. */
#include "fiende_adr.h"
typedef unsigned int u32;
#define I(p,o) (*(int*)((char*)(p)+(o)))
#define P(p,o) (*(char**)((char*)(p)+(o)))
#define F(p,o) (*(float*)((char*)(p)+(o)))
#define G(a) (*(int*)(a))
#define GF(a) (*(float*)(a))
#define TC __attribute__((thiscall))
#define SC __attribute__((stdcall))
#define PI 3.14159265f
#define NE 4
#define NO 4
#define NSL 8

typedef struct { char *boat; float hp; int dead; u32 tdead; float z0; int rem, side; u32 t0, tlast; float spd, yr; int circ, state;
                 u32 tst; float sx, sy; char *ssec; u32 trev, tfx, tlog; float want; u32 tturn; } En;
typedef struct { char *sek; int init; u32 tprev; u32 seed; char *own[NO]; int nown; char *sown[NSL];
                 int c_hp, c_dmg, c_avst, c_oml, c_arc, c_akt, c_fart, c_skade, c_v, c_g; int idbrann;
                 float mat[16]; float m2[16]; float pp[12], ep[12], hp_[12]; En e[NE]; float zref; int zinit; } Data;
#define D ((Data*)DATA)

static inline float fsq(float x){ __asm__("sqrtss %0,%0":"+x"(x)); return x; }
static float fatan2(float y,float x){ float r; __asm__("fpatan":"=t"(r):"0"(x),"u"(y):"st(1)"); return r; }
static float fsin_(float a){ float r; __asm__("fsin":"=t"(r):"0"(a)); return r; }
static float fcos_(float a){ float r; __asm__("fcos":"=t"(r):"0"(a)); return r; }
static float fabs_(float a){ return a<0?-a:a; }
static float clamp(float x,float a,float b){ return x<a?a:x>b?b:x; }
static float wrap(float a){ while(a>PI)a-=2*PI; while(a<-PI)a+=2*PI; return a; }
static float rnd(void){ D->seed=D->seed*1103515245u+12345u; return ((D->seed>>16)&0x7fff)/16384.0f-1.0f; }
static u32 now(void){ return ((u32(SC*)(void))G(GTC))(); }

/* aktør (samme kjede som spillets 0x7ad549-0x7ad5a4) */
static char *actor(char *b){
    char *ph=P(b,0x9c); int *beg,*end; char *w;
    if(!ph) return 0;
    beg=*(int**)(ph+0x4c); end=*(int**)(ph+0x50);
    if(!beg||end<=beg) return 0;
    w=(char*)beg[0]; if(!w) return 0;
    return P(w,0);
}
static void getpose(char *a,float *m){ ((void*(TC*)(char*,float*))I(P(a,0),0x24))(a,m); }
static float *getv(char *a,int vt,float *o){ return ((float*(TC*)(char*,float*))I(P(a,0),vt))(a,o); }
static void setv(char *a,int vt,float x,float y,float z){ float v[4]; v[0]=x;v[1]=y;v[2]=z;v[3]=0; ((void(TC*)(char*,float*))I(P(a,0),vt))(a,v); }
static int kinem(char *a){ return ((int(TC*)(char*,int))I(P(a,0),0x16c))(a,0x80)&0xff; }
static int shapes(char *a){ return ((int(TC*)(char*))I(P(a,0),0x4c))(a); }

/* posisjon fra sektor a til (nabo)sektor b: spillets 0x56e400. 0 = ikke naboer */
static int conv(char *a,char *b,const float *p,float *o){
    float t[4],r[4]; int ok;
    if(a==b||!a||!b){ o[0]=p[0];o[1]=p[1];o[2]=p[2]; return a==b; }
    t[0]=p[0];t[1]=p[1];t[2]=p[2];t[3]=1;
    ok=((int(TC*)(char*,float*,char*,float*,int))SEKKONV)(a,t,b,r,0);
    o[0]=r[0];o[1]=r[1];o[2]=r[2]; return ok;
}
/* flytt et punkt til den sektoren det faktisk ligger i; 0 hvis det ikke finnes noen sektor der */
static char *norm(char *s,float *x,float *y,int *full){
    char *n; int w,i; *full=1;
    for(i=0;i<2;i++){
        w=I(s,0x254); if(w<=0) return s;
        if(*x<0){ n=P(s,0x290); if(!n){*full=0;return s;} *x+=I(n,0x254); s=n; }
        else if(*x>=w){ n=P(s,0x294); if(!n){*full=0;return s;} *x-=w; s=n; }
        w=I(s,0x258);
        if(*y<0){ n=P(s,0x298); if(!n){*full=0;return s;} *y+=I(n,0x258); s=n; }
        else if(*y>=w){ n=P(s,0x29c); if(!n){*full=0;return s;} *y-=w; s=n; }
    }
    return s;
}
static void post(int tag,void *obj,int slot){
    int a_=tag,c_=VCODE,d_=0;
    __asm__ volatile("pushl %%ebp\n pushl %%ebx\n pushl %%esi\n movl %3,%%ebx\n call *%%ecx\n popl %%esi\n popl %%ebx\n popl %%ebp"
        :"+a"(a_),"+c"(c_),"+d"(d_):"S"(obj),"D"(slot):"memory","cc","xmm0","xmm1","xmm2","xmm3","xmm4","xmm5","xmm6","xmm7");
}
static void fx(int id,char *sek,float x,float y,float z){
    float *m=D->m2; int i,full; char *s;
    if(id<=0||!sek) return;
    for(i=0;i<16;i++) m[i]=(i%5==0)?1.0f:0.0f;
    s=norm(sek,&x,&y,&full);
    m[12]=x;m[13]=y;m[14]=z;
    ((void(TC*)(char*,int,float*,int,int,int,int,int,int,int))EFFECT)(s,id,m,0,0,0,0,0,-1,0);
}
static void rel(char *o){ if(--I(o,4)==0) ((void(TC*)(char*,int))I(P(o,0),8))(o,1); }
static float fwdx(float*m){return m[1];} static float fwdy(float*m){return m[4];}
static void lok(float *m,float x,float y,float z,float *o){
    o[0]=m[0]*x+m[1]*y+m[2]*z+m[9]; o[1]=m[3]*x+m[4]*y+m[5]*z+m[10]; o[2]=m[6]*x+m[7]*y+m[8]*z+m[11]; }

static int ini(int k,const char*sec,const char*key,int def){ return k?((int(SC*)(const char*,const char*,int,const char*))k)(sec,key,def,(const char*)S_INI):def; }
static void start(void){
    int k=0,h; if(D->init) return; D->init=1; D->seed=now()|1;
    h=((int(SC*)(const char*))G(GMH))((const char*)S_K32);
    if(h) k=((int(SC*)(int,const char*))G(GPA))(h,(const char*)S_GPPI);
    D->c_hp=ini(k,"fiende","hp",100); D->c_dmg=ini(k,"fiende","dmg",10); D->c_avst=ini(k,"fiende","avstand",2500);
    D->c_oml=ini(k,"fiende","omlading_ms",9000); D->c_arc=ini(k,"fiende","bredside",45); D->c_akt=ini(k,"fiende","aktiv_radius",2400);
    D->c_fart=ini(k,"fiende","fart",120); D->c_skade=ini(k,"fiende","skade",4);
    D->c_v=ini(k,"kanon","kulefart",900); D->c_g=ini(k,"kanon","tyngde",98);
    if(D->c_hp<1) D->c_hp=1; if(D->c_v<1) D->c_v=900;
}
static void aktiv(void){ if(D->c_akt>0&&G(AKTR)<D->c_akt) ((void(*)(int))AKTSET)(D->c_akt); }
static char *hero(void){ return *(char**)HERO_PTR; }

/* hver båts tick */
void c_tick(char *b){
    char *h=hero(),*a; int i,f; En *e;
    start(); if(!h) return; aktiv();
    if(P(h,0x140)==b){
        for(i=0;i<NO;i++) if(D->own[i]==b) goto eget;
        i=D->nown++&(NO-1); if(D->own[i]) rel(D->own[i]); D->own[i]=b; I(b,4)++;
      eget:
        for(i=0;i<NE;i++) if(D->e[i].boat==b){ D->e[i].boat=0; rel(b); }
        return;
    }
    for(i=0;i<NO;i++) if(D->own[i]==b) return;          /* skip helten har styrt er aldri fiende */
    for(i=0;i<NE;i++) if(D->e[i].boat==b) return;
    a=P(b,0x178); if(!a||shapes(a)<100) return;
    f=-1;
    for(i=0;i<NE;i++) if(D->e[i].boat&&!(I(D->e[i].boat,8)&1)){ rel(D->e[i].boat); D->e[i].boat=0; }
    for(i=0;i<NE;i++) if(!D->e[i].boat){ f=i; break; }
    if(f<0) return;
    e=&D->e[f]; for(i=0;i<(int)(sizeof(En)/4);i++) ((int*)e)[i]=0;
    e->boat=b; I(b,4)++; e->hp=D->c_hp; e->circ=(f&1)?1:-1;
    e->tlast=now()-D->c_oml+4000;
    if(!D->idbrann) D->idbrann=((int(*)(const char*))LOOKUP)("HIT_FIRE");
    GF(G_TZ)=G(AKTR); post(0x47455246,b,0);           /* FREG: aktivt område ved registrering */
}

/* fri lengde i sjøen i retning a (0..900) */
static float fri(char *s,float x,float y,float zmin,float a){
    float c=fcos_(a),n=fsin_(a),d; int k;
    for(d=180;d<=900;d+=(d<500?80:130)) for(k=-1;k<=1;k++){
        float px=x+c*d-n*k*75,py=y+n*d+c*k*75,z; int full; char *t=norm(s,&px,&py,&full);
        if(!full) return d-80;
        if(!P(t,0x90)) continue;                         /* høydekart ikke lastet: ukjent, regnes som sjø */
        z=(float)((long double(TC*)(char*,int,int))TERRH)(t,(int)px,(int)py);
        if(z>zmin) return d-80;
    }
    return 900;
}
static float asin_(float x){ return fatan2(x,fsq(1-x*x)); }

static void skyt(En *e,char *s,float *tgt,float *pv){
    float *tab=(float*)TAB,m[3],*M=D->mat,d,dx,dy,t,el,yaw,ce,v=D->c_v,g=D->c_g,x,y,l,nrm,off; int gun=3-e->rem,full,i,old; char *o,*sek;
    tab+=gun*3+(e->side>0?9:0);
    lok(D->ep,tab[0],tab[1],tab[2],m);
    dx=tgt[0]-m[0]; dy=tgt[1]-m[1]; d=fsq(dx*dx+dy*dy);
    t=d/v; dx+=pv[0]*t; dy+=pv[1]*t; d=fsq(dx*dx+dy*dy); if(d<1) return;
    yaw=fatan2(dy,dx);
    nrm=fatan2(D->ep[3]*e->side,D->ep[0]*e->side);       /* tverrskips ut på denne siden */
    off=wrap(yaw-nrm); if(fabs_(off)>(D->c_arc+12)*PI/180) return;
    yaw+=rnd()*0.19f;                                   /* spredning: noen kuler skal bomme */
    x=clamp(g*d/(v*v),0,0.64f); el=0.5f*asin_(x)+fatan2(tgt[2]-m[2],d)+rnd()*0.055f;
    ce=fcos_(el);
    M[4]=ce*fcos_(yaw); M[5]=ce*fsin_(yaw); M[6]=fsin_(el); M[7]=0;
    l=fsq(M[4]*M[4]+M[5]*M[5]); M[0]=M[5]/l; M[1]=-M[4]/l; M[2]=0; M[3]=0;
    M[8]=M[1]*M[6]; M[9]=-M[0]*M[6]; M[10]=M[0]*M[5]-M[1]*M[4]; M[11]=0;
    x=m[0];y=m[1]; sek=norm(s,&x,&y,&full); if(!full) return;
    M[12]=x;M[13]=y;M[14]=m[2];M[15]=1;
    if(G(G_ID)<=0) return;
    o=((char*(*)(int,int,int))ALLOC)(0x240,0x264,0xc7e7b0); if(!o) return;
    o=((char*(TC*)(char*))CTOR)(o); if(!o) return;
    old=G(OVRCELL); G(OVRCELL)=G(G_OVR);
    ((void(TC*)(char*,int,char*,char*,float*,int))LAUNCH)(o,G(G_ID),0,sek,M,0);
    G(OVRCELL)=old;
    I(o,0x1d4)=G(G_RNG); if(P(o,0xa0)) I(P(o,0xa0),0x88)=G(G_GST);
    for(i=0;i<NSL;i++) if(!G(SL_M+4*i)){ G(SL_M+4*i)=(int)o; I(o,4)++; GF(SL_WZ+4*i)=D->ep[11]-D->ep[8]*28.5f; G(SL_AGE+4*i)=0; D->sown[i]=o; break; }
    rel(o);
    if(G(G_FX)>0) ((void(TC*)(char*,int,float*,int,int,int,int,int,int,int))EFFECT)(sek,G(G_FX),M,0,0,0,0,0,-1,0);
}

/* fra spillerskipets tick, én gang per frame */
void c_ai(char *pb){
    u32 T=now(); float dt=(T-D->tprev)*0.001f; int i; char *pa,*ps; float pv_[4],*pv;
    static const float cand[13]={0,20,-20,40,-40,60,-60,85,-85,115,-115,150,180};
    D->tprev=T; if(dt>0.1f) dt=0.1f; if(dt<0) dt=0;
    G(G_EIER)=(int)hero();
    for(i=0;i<NE;i++) if(D->e[i].boat) break;
    if(i==NE) return;
    pa=P(pb,0x178); ps=P(pb,0x24); if(!pa||!ps) return;
    getpose(pa,D->pp);
    /* flytehøyden: glidende snitt av spillerskipets egen høyde (spillet løfter bare skip nær helten) */
    if(!D->zinit||fabs_(D->pp[11]-D->zref)>60){ D->zinit=1; D->zref=D->pp[11]; }
    D->zref+=(D->pp[11]-D->zref)*clamp(dt*0.4f,0,1);
    pv=getv(pa,0xe8,pv_); pv_[0]=pv[0]; pv_[1]=pv[1];
    for(i=0;i<NE;i++){
        En *e=&D->e[i]; char *b=e->boat,*a,*s; float *E=D->ep,c[3],pw[3],pc[3],dx,dy,d=99999,brg=0,h,fl,cx,cy,vmax,want,spd,tur,er,arc,off,lx,ly,zmin; int have,j,kin,full;
        if(!b) continue;
        if(!(I(b,8)&1)){ e->boat=0; rel(b); continue; }
        a=actor(b); s=P(b,0x24); if(!a||!s) continue;
        getpose(a,E); kin=kinem(a);
        
        cx=fwdx(E); cy=fwdy(E); fl=fsq(cx*cx+cy*cy); if(fl<0.05f) continue; cx/=fl; cy/=fl;
        if(e->dead){                                    /* synker: ned 330 enheter mens det krenger */
            if(T-e->tdead<6000&&T-e->tfx>700){ e->tfx=T; lok(E,rnd()*35,125+rnd()*140,10,c); fx(G(G_FX3),s,c[0],c[1],c[2]); }
            if(!kin){
                int ned=E[11]>e->z0-330; float kr=T-e->tdead<9000?0.07f:0;
                setv(a,0xe0,0,0,ned?-(4+clamp((T-e->tdead)*0.003f,0,24)):0);
                setv(a,0xe4,cx*kr,cy*kr,0);
            }
            continue;
        }
        h=fatan2(cy,cx); lok(E,0,125,0,c);
        lok(D->pp,0,125,-15,pw); have=conv(ps,s,pw,pc);
        if(have){ dx=pc[0]-c[0]; dy=pc[1]-c[1]; d=fsq(dx*dx+dy*dy); brg=fatan2(dy,dx); if(d>3000) have=0; }
        /* --- valg av oppførsel, RCs rekkefølge: flykte, jage, sirkle; ellers patrulje --- */
        vmax=D->c_fart;
        if(!have){ e->state=0; want=h; spd=vmax*0.4f; }
        else if(e->hp<=D->c_hp*0.3f){ e->state=3; want=brg+PI; spd=vmax*0.75f; }
        else if(d>(e->state==2?1700.0f:1300.0f)||(e->state==4&&d>900)){
            /* jage; er kanonene ladd (eller snart ladd) innen 2000, sving bredsiden til og fyr (RCs Aim) */
            if(d<2000&&(e->rem||T-e->tlast+2500>=(u32)D->c_oml)){
                if(e->state!=4) e->circ=wrap(h-brg)>0?1:-1;
                e->state=4; want=brg+e->circ*(PI/2-0.45f); spd=vmax*0.8f; }
            else { e->state=1; want=brg; spd=vmax; } }
        else {
            if(e->state!=2) e->circ=wrap(h-brg)>0?1:-1;
            e->state=2; want=brg+e->circ*(PI/2+clamp((750-d)/500,-1,1)*1.0f); spd=vmax*0.65f;
        }
        /* --- hold unna land --- */
        zmin=E[11]-85; { float best=-1,bw=want,f0,f; 
            for(j=0;j<13;j++){ f=fri(s,c[0],c[1],zmin,want+cand[j]*PI/180); if(f>best+1){ best=f; bw=want+cand[j]*PI/180; } if(f>=900) break; }
            f0=fri(s,c[0],c[1],zmin,h);
            if(j>=6&&j<13&&(e->state==2||e->state==4)&&T-e->tturn>8000){ e->circ=-e->circ; e->tturn=T; }
            want=bw; if(f0<600) spd=clamp(spd,0,18+f0*0.09f);
            if(f0<130&&fabs_(wrap(want-h))>0.5f) spd=-14;
        }
        /* --- står fast: rygg ut --- */
        if(T-e->tst>4000){ float o[3],p0[3]; p0[0]=e->sx;p0[1]=e->sy;p0[2]=0;
            if(e->ssec&&conv(e->ssec,s,p0,o)){ float mx=c[0]-o[0],my=c[1]-o[1]; if(mx*mx+my*my<40*40&&fabs_(e->yr)<0.05f&&T>=e->trev) e->trev=T+5000; }
            e->tst=T; e->sx=c[0]; e->sy=c[1]; e->ssec=s; }
        if((int)(e->trev-T)>0) spd=-30;
        /* --- fart og sving --- */
        e->spd+=clamp(spd-e->spd,-22*dt,13*dt);
        er=wrap(want-h); tur=clamp(er*0.8f,-0.28f,0.28f)*(0.45f+0.55f*clamp(fabs_(e->spd)/60,0,1));
        e->yr+=clamp(tur-e->yr,-0.16f*dt,0.16f*dt);
        if(!kin){ /* høyde, rett kjøl og rolig gynging styres her, uten spillets flytefysikk */
            float s_=T*0.001f+i*2.1f,ro=0.035f*fsin_(s_*0.9f)+e->yr*0.12f,st=0.012f*fsin_(s_*0.63f),ux,uy,vz;
            ux=cy*ro-cx*st; uy=-cx*ro-cy*st;             /* ønsket opp-retning */
            ux=E[2]-ux; uy=E[5]-uy;
            vz=clamp((D->zref+1.5f*fsin_(s_*0.8f)-E[11])*2.0f,-30,30);
            setv(a,0xe0,cx*e->spd,cy*e->spd,vz); setv(a,0xe4,clamp(uy*1.6f,-0.5f,0.5f),clamp(-ux*1.6f,-0.5f,0.5f),e->yr); }
        if(e->hp<=D->c_hp*0.5f&&T-e->tfx>900){ e->tfx=T; lok(E,rnd()*30,125+rnd()*120,8,pw); fx(D->idbrann,s,pw[0],pw[1],pw[2]); }
        if(T-e->tlog>2000){ e->tlog=T; GF(G_TZ)=(have?d:9999)+10000*e->state; post(0x56414e46,b,0); }
        /* --- skyting: egen oppførsel ved siden av styringen --- */
        if(!have) { e->rem=0; continue; }
        lx=E[0]*dx+E[3]*dy; ly=cx*dx+cy*dy; off=fatan2(ly,fabs_(lx)); arc=D->c_arc*PI/180;
        if(!e->rem&&d>120&&d<=D->c_avst&&fabs_(off)<=arc&&T-e->tlast>=(u32)D->c_oml){
            e->rem=3; e->side=lx>=0?1:-1; e->t0=T; e->tlast=T; GF(G_TZ)=d; post(0x594b5346,b,0); }
        while(e->rem&&T-e->t0>=(u32)((3-e->rem)*G(G_SALVEMS))){ skyt(e,s,pc,pv_); e->rem--; }
    }
}

static int iboks(char *a,char *bs,char *ms,char *m){
    float p[3],x,y,z,*H=D->hp_,l[3]; const float *k=(const float*)F_BOX; int i;
    if(!conv(ms?ms:bs,bs?bs:ms,&F(m,0x58),p)&&ms&&bs) return 0;
    getpose(a,H); x=p[0]-H[9]; y=p[1]-H[10]; z=p[2]-H[11];
    l[0]=H[0]*x+H[3]*y+H[6]*z; l[1]=H[1]*x+H[4]*y+H[7]*z; l[2]=H[2]*x+H[5]*y+H[8]*z;
    for(i=0;i<3;i++,k+=6) if(l[0]>=k[0]&&l[0]<=k[1]&&l[1]>=k[2]&&l[1]<=k[3]&&l[2]>=k[4]&&l[2]<=k[5]) return 1;
    return 0;
}
static void slutt(char *m){ char *s=P(m,0x24); fx(G(G_FX3),s,F(m,0x58),F(m,0x5c),F(m,0x60)); I(m,0x1d0)=I(m,0x1d4)+1; }

/* vakta spør for hver kule hver frame: 1 = truffet et skip */
int c_hit(char *m,int slot){
    char *h=hero(),*b,*a; int i;
    if(D->sown[slot]==m){                               /* fiendens kule mot heltens skip */
        if(!h||!(b=P(h,0x140))||!(a=P(b,0x178))||!iboks(a,P(b,0x24),P(m,0x24),m)) return 0;
        i=I(h,0x1c4)-(I(h,0x1c8)*D->c_skade+99)/100; if(i<1) i=1;
        if(I(h,0x1c4)>0) ((void(TC*)(char*,int))SETHP)(h,i);
        GF(G_TZ)=i; post(0x52545046,m,slot); slutt(m); D->sown[slot]=0; return 1;
    }
    for(i=0;i<NE;i++){ En *e=&D->e[i];
        if(!e->boat||e->dead||!(I(e->boat,8)&1)||!(a=actor(e->boat))) continue;
        if(!iboks(a,P(e->boat,0x24),P(m,0x24),m)) continue;
        e->hp-=D->c_dmg; GF(G_TZ)=e->hp; post(0x46525446,m,slot); slutt(m);
        if(e->hp<=0){ e->dead=1; e->rem=0; e->tdead=now(); e->z0=D->hp_[11]; post(0x4b4e4553,m,slot); }
        return 1;
    }
    return 0;
}
/* spillerens skudd: MAT-posisjonen (i båtens sektor) flyttes til riktig sektor; returnerer sektoren */
char *c_norm(char *b){
    float *M=(float*)MAT; int full; char *h=hero(),*s=P(b,0x24); if(!s&&h) s=P(h,0x24); if(!s) return 0;
    return D->sek=norm(s,&M[12],&M[13],&full);
}
