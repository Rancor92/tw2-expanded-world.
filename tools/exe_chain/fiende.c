/* Fiendeskip for TW2: seiler (jage / sirkle / flykte / patrulje etter RCs oppførsler), skyter, tar skade, synker.
   Runde 3: skadelag på skroget, brann og røyk festet til skipet, og seilelyder (egen mikser i egen tråd).
   Runde 6: synlig mannskap som lader kanonene; ladetiden følger antallet.
   Runde 4: ditt skip har egen helse, lagret på selve skipet i savegamen; tar skade av land, sammenstøt og treff; ror-tilstand for RC-skip.
   Bygges av make_fiende6.py (gcc -m32, fast adresse). Alle adresser kommer fra fiende_adr.h. */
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

#define NKS 6
typedef struct { char *boat; float hp; int dead; u32 tdead; float z0; int rem, side; u32 t0, tlast; float spd, yr; int circ, state;
                 u32 tst; float sx, sy; char *ssec; u32 trev, tfx, tlog; float want; u32 tturn;
                 int niva[6], satt[6]; char *fxs[6], *fxb[4], *fxr; float bx, by; u32 tved; int fly; } En;
typedef struct Mk Mk;
typedef struct { char *sek; int init; u32 tprev; u32 seed; char *own[NO]; int nown; char *sown[NSL];
                 int c_hp, c_dmg, c_avst, c_oml, c_arc, c_akt, c_fart, c_skade, c_v, c_g; int idbrann;
                 float mat[16]; float m2[16]; float pp[12], ep[12], hp_[12]; En e[NE]; float zref; int zinit;
                 int idtreff, idb1, idb2, idroyk, iddod, idsk[6][3]; float l[3]; Mk *mk; int lydinit, c_lyd, c_vol; float bvol, bpan;
                 En my; float gref, vfor, vmin; u32 tg, tslag, tstoet, tskrap; int c_shp, c_land, c_treff, c_snu, c_mann, nmann; int mid[10]; int trinn; u32 av, tpr; int vn, vok; char *vs[77];
                 struct { char *b; u32 t; int id[6]; int lid[2]; char *lfx[2]; float lx[2][3], lq[2][3], lu[2][3]; u32 lt; int lok; } ks[NKS]; u32 ktp; int idlys;
                 int p_init,p_min,p_max,p_el; struct { u32 m; int n; int r[12][5]; } pl;
                 int f_init,f_sj,f_maks,f_pause,f_fjern,f_avst; char *fsek; u32 ft; char *sp[4]; struct { u32 m; int n; int r[16][6]; } fl;
                 char *sfx[NKS][4]; int idsp[4], spon[NKS]; u32 snext[NKS][4]; int sint, c_senk, c_senkpaa, c_ksperr, c_kro; u32 tkamp; int nsperr, nvend, ntale; struct { int m, laget, butikk, v0, v1, v2, nett, n, ntale, vare; u32 ra, t; int sp; u32 mal, akt, nnei; } vl;
                 float kz,kmax,kmin0,kbmax0; int kin,kopp,kned,kfart,kakt; u32 kt;
                 int hinit,hpaa,hx,hy,hsk; int c_mmaks, c_kontr, nkontr; u32 tkontr; int aflykt, c_fjeget;   /* 29: mannskap – maks, mann per kontrakt, kontrakter brukt; siste forsøk */ int kinit, kpaa, kside, kpakke, kb, kpk, ktom, kskudd, khud, kny; int mkned, nmk; char *plsek; int plinit, plx, ply, plz, plpaa; int pm, pmned, pk, pn, pd, ph, pr, pnob, pnr, pvk, pvh, pvr; u32 prt, pvt; char *pv; float pvx, pvy; char *pob[8]; char *pgrav[8]; int pgi, pc, pnc, pvu; u32 pgt[8]; char *pfsek, *phelt; u32 ptid; } Data;
#define D ((Data*)DATA)
#define KNAER 40.0f   /* 26: nærmeste kameraavstand ved roret */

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
/* ---------------- lyd: egen mikser (22050 Hz stereo, waveOut) i egen tråd. Banken er RCMusket\\skiplyd.bin (make_skiplyd.py) ---------------- */
#define NL 5
#define NV 12
#define NB 6
#define NF 512
typedef struct { u32 g,off,len,rate; } Rec;
typedef struct { volatile float mv,ms,mp; float v,p; u32 pos; float fr; int rec; } Lk;
typedef struct { volatile int on; int rec; u32 pos; float fr,st,vl,vr; } Vx;
typedef struct { char *data; u32 len,rec,user,flags,loops,next,res; } Whdr;
struct Mk { char *bank; volatile int klar; volatile u32 tick; volatile float master; float mg; int n; int g0[16],gn[16],sist[16]; Rec *r;
            Lk l[NL]; Vx x[NV]; Whdr h[NB]; short buf[NB][NF*2]; float acc[NF*2]; int wo; u32 seed;
            int (SC*cf)(const char*,u32,u32,int,u32,u32,int); int (SC*rf)(int,void*,u32,u32*,int); u32 (SC*gs)(int,int); int (SC*ch)(int); void (SC*slp)(u32); void *(SC*va)(int,u32,u32,u32);
            int (SC*wopen)(int*,int,void*,int,int,int); int (SC*wprep)(int,void*,int); int (SC*wwrite)(int,void*,int);
            u32 tlogg,tkn,tkry,tspl,tror,tseil,tflap,tboug; float ror,seil; int seilret; float yr; u32 tprev; float kurs; };
__attribute__((noinline)) static float kne(float x){ float a=fabs_(x); if(a>16000) a=clamp(16000+(a-16000)*0.3f,0,31500); return x<0?-a:a; }   /* myk topp i stedet for klipping */
__attribute__((noinline)) void c_mix(Mk *m,short *ut,int n){
    float ml,mr,*acc=m->acc; int i,k; float mal=(now()-m->tick<350)?m->master:0;
    for(i=0;i<n*2;i++) acc[i]=0;
    for(k=0;k<NL;k++){ Lk *l=&m->l[k]; Rec *r; const short *p; u32 ns; float dv,dp,v=l->v,pa=l->p,st;
        if(l->rec<0) continue;
        if(v<0.0005f&&l->mv<0.0005f){ l->v=0; continue; }
        r=&m->r[l->rec]; p=(const short*)(m->bank+r->off); ns=r->len/2; st=l->ms; dv=clamp((l->mv-v)/n,-0.00007f,0.00007f); dp=(l->mp-pa)/n;
        for(i=0;i<n;i++){ u32 a=l->pos,b=a+1<ns?a+1:0; float x=p[a]+(p[b]-p[a])*l->fr; v+=dv; pa+=dp;
            acc[2*i]+=x*v*(1-pa); acc[2*i+1]+=x*v*(1+pa); l->fr+=st; while(l->fr>=1){ l->fr-=1; if(++l->pos>=ns) l->pos=0; } }
        l->v=v<0?0:v; l->p=pa; }
    for(k=0;k<NV;k++){ Vx *x=&m->x[k]; Rec *r; const short *p; u32 ns;
        if(!x->on) continue;
        r=&m->r[x->rec]; p=(const short*)(m->bank+r->off); ns=r->len/2;
        for(i=0;i<n;i++){ float q; if(x->pos+1>=ns){ x->on=0; break; }
            q=p[x->pos]+(p[x->pos+1]-p[x->pos])*x->fr; acc[2*i]+=q*x->vl; acc[2*i+1]+=q*x->vr; x->fr+=x->st; while(x->fr>=1){ x->fr-=1; x->pos++; } } }
    for(i=0;i<n;i++){ m->mg+=clamp(mal-m->mg,-0.00025f,0.00025f); ml=acc[2*i]*m->mg; mr=acc[2*i+1]*m->mg;
        ut[2*i]=(short)kne(ml); ut[2*i+1]=(short)kne(mr); }
}
__attribute__((noinline)) int c_last(Mk *m){             /* leser banken; 1 = klar */
    int f,i,n; u32 sz,rd=0; Rec *r;
    f=m->cf("RCMusket\\skiplyd.bin",0x80000000u,1,0,3,0x80,0); if(f==-1) return 0;
    sz=m->gs(f,0); if(sz<1000||sz>60000000||!(m->bank=(char*)m->va(0,sz,0x3000,4))){ m->ch(f); return 0; }
    i=m->rf(f,m->bank,sz,&rd,0); m->ch(f); if(!i||rd!=sz||*(u32*)m->bank!=0x594c4b53) return 0;
    n=m->n=I(m->bank,4); m->r=r=(Rec*)(m->bank+8); if(n<1||n>500) return 0;
    for(i=0;i<16;i++){ m->g0[i]=0; m->gn[i]=0; m->sist[i]=-1; }
    for(i=0;i<n;i++){ if(r[i].g>15||r[i].off>sz||r[i].len>sz-r[i].off||r[i].len<8) return 0; if(!m->gn[r[i].g]) m->g0[r[i].g]=i; m->gn[r[i].g]++; }
    for(i=0;i<NL;i++){ m->l[i].rec=m->gn[i]?m->g0[i]:-1; m->l[i].ms=1; }
    return 1;
}
static int SC traad(Mk *m){
    static const unsigned short wf[10]={1,2,22050,0,0x5888,1,4,16,0,0}; int i;
    if(!c_last(m)) return 0;
    if(m->wopen(&m->wo,-1,(void*)wf,0,0,0)) return 0;
    for(i=0;i<NB;i++){ m->h[i].data=(char*)m->buf[i]; m->h[i].len=NF*4; if(m->wprep(m->wo,&m->h[i],32)) return 0; m->h[i].flags|=1; }
    m->klar=1;
    for(;;){ for(i=0;i<NB;i++) if(((volatile Whdr*)&m->h[i])->flags&1){ m->h[i].flags&=~1u; c_mix(m,m->buf[i],NF); m->wwrite(m->wo,&m->h[i],32); } m->slp(5); }
}
/* engangslyd fra gruppe g; pan -1 (babord) .. 1 (styrbord) */
void c_spill(int g,float vol,float pan,float tone){
    Mk *m=D->mk; int i,k; Vx *x; if(!m||!m->klar||!m->gn[g]||vol<0.01f) return;
    for(i=0;i<NV;i++) if(!m->x[i].on) break;
    if(i==NV) return;
    k=(int)((rnd()+1)*0.5f*m->gn[g]); if(k>=m->gn[g]) k=m->gn[g]-1; if(k==m->sist[g]) k=(k+1)%m->gn[g]; m->sist[g]=k;
    x=&m->x[i]; pan=clamp(pan,-0.8f,0.8f); x->rec=m->g0[g]+k; x->pos=0; x->fr=0; x->st=tone*(1+rnd()*0.07f); x->vl=vol*(1-pan); x->vr=vol*(1+pan);
    __asm__ volatile("":::"memory"); x->on=1;
}
static void lydstart(void){
    int k,w; Mk *m; int (SC*gp)(int,const char*)=(int(SC*)(int,const char*))G(GPA); int (SC*gm)(const char*)=(int(SC*)(const char*))G(GMH); void *(SC*va)(int,u32,u32,u32);
    D->lydinit=1; if(!D->c_lyd) return;
    k=gm((const char*)S_K32); w=gm("winmm.dll"); if(!k||!w) return;
    va=(void*(SC*)(int,u32,u32,u32))gp(k,"VirtualAlloc"); if(!va||!(m=(Mk*)va(0,sizeof(Mk),0x3000,4))) return;
    m->va=va; *(int*)&m->cf=gp(k,"CreateFileA"); *(int*)&m->rf=gp(k,"ReadFile"); *(int*)&m->gs=gp(k,"GetFileSize"); *(int*)&m->ch=gp(k,"CloseHandle"); *(int*)&m->slp=gp(k,"Sleep");
    *(int*)&m->wopen=gp(w,"waveOutOpen"); *(int*)&m->wprep=gp(w,"waveOutPrepareHeader"); *(int*)&m->wwrite=gp(w,"waveOutWrite");
    if(!m->cf||!m->rf||!m->gs||!m->ch||!m->slp||!m->wopen||!m->wprep||!m->wwrite) return;
    D->mk=m;
    { int (SC*ct)(int,int,void*,void*,int,int)=(int(SC*)(int,int,void*,void*,int,int))gp(k,"CreateThread"); int (SC*pr)(int,int)=(int(SC*)(int,int))gp(k,"SetThreadPriority"); int t;
      if(!ct||!(t=ct(0,0x10000,(void*)traad,m,0,0))){ D->mk=0; return; } if(pr) pr(t,2); m->ch(t); }
}
/* seilelyder: styrt av fart, svinghastighet, ror og seilføring (RCs CUE_SHIP / CUE_SAIL / CUE_WHEEL / CUE_SHIP_TURN_SPLASH) */
static void lyd(char *b,char *a,u32 T){
    Mk *m=D->mk; float t[4],*q,v,n,sv,e,side,ror,se,mx,dt; 
    if(!D->lydinit){ lydstart(); return; }
    if(!m||!m->klar) return;
    if(!m->tkn){ m->tkn=m->tprev=m->tror=m->tseil=T|1; m->tspl=m->tflap=T+1500; m->tkry=T+2500; m->tboug=T+4000; m->ror=F(b,0x32c); m->seil=-1; m->tlogg=T; }
    dt=(T-m->tprev)*0.001f; m->tprev=T; if(dt>0.25f||dt<=0) dt=0.03f;
    q=getv(a,0xe8,t); v=fsq(q[0]*q[0]+q[1]*q[1]);
    { float k=fatan2(F(b,0x3c),F(b,0x38)),dk=k-m->kurs; m->kurs=k; if(dk>PI) dk-=2*PI; if(dk<-PI) dk+=2*PI; m->yr+=(clamp(dk/dt,-1,1)-m->yr)*clamp(dt*3,0,1); }   /* svinghastighet målt på skipets egen retning */
    n=clamp(v/130,0,1.1f); sv=clamp(fabs_(m->yr)/0.17f,0,1.3f); side=m->yr>0?0.45f:-0.45f; e=sv*(0.35f+0.65f*n)*clamp(n*4,0,1);      /* sving mot babord: vannet presses ut på styrbord side */
    ror=F(b,0x32c); mx=F(b,0x1e0); se=mx>0.01f?1-clamp(F(b,0x1dc)/mx,0,1):0;      /* 0x1dc er hvor mye seilet er tatt INN (logg 26.12: 1 når skipet stopper, 0 i full fart) */
    m->master=D->c_vol*0.01f; m->tick=T;
    if(T-m->tlogg>4000){ m->tlogg=T; GF(G_TZ)=(int)clamp(v,0,999)+1000*(int)(se*10)+100000*(int)(clamp(ror,-0.6f,0.6f)*50+30); post(0x4144594c,b,0); }   /* LYDA: ror, seil, fart */
    m->l[0].mv=0.03f+n*(0.25f+0.62f*n);          m->l[0].ms=0.72f+0.50f*n; m->l[0].mp=side*0.5f*clamp(e,0,1);   /* vannet langs kjølen: svakt og mørkt sakte, sterkt og lyst fort */
    m->l[1].mv=0.03f+0.22f*n*n+1.15f*e;           m->l[1].ms=0.78f+0.22f*n+0.25f*e; m->l[1].mp=side*0.8f*clamp(e,0,1);     /* brus mot skroget: mest i sving */
    m->l[2].mv=se*(0.10f+0.45f*clamp(1-n*1.3f,0,1)+0.55f*clamp(sv,0,1)); m->l[2].ms=1; m->l[2].mp=0;                        /* seilene slår når det er lite fart eller i sving */
    m->l[3].mv=0.10f+0.55f*n;                     m->l[3].ms=0.85f+0.35f*n; m->l[3].mp=0;
    m->l[4].mv=D->bvol; m->l[4].mp=D->bpan; m->l[4].ms=1;
    if((int)(T-m->tkry)>0){ c_spill(5,0.35f+0.65f*clamp(e+n*0.25f,0,1),rnd()*0.5f,1);           /* knirking: oftere og sterkere i sving */
        m->tkry=T+(u32)((9000-6800*clamp(e*1.3f+n*0.2f,0,1))*(1+rnd()*0.3f)); }
    if(e>0.12f&&(int)(T-m->tspl)>0){ int g=e>0.65f?8:e>0.35f?7:6; c_spill(g,0.45f+0.6f*clamp(e,0,1),side,1); m->tspl=T+(u32)((3400-1700*clamp(e,0,1))*(1+rnd()*0.25f)); }
    if(n>0.45f&&(int)(T-m->tboug)>0){ c_spill(n>0.85f?7:6,0.35f+0.35f*n,rnd()*0.4f,1); m->tboug=T+(u32)(6000+rnd()*2200-2000*n); }  /* baugen i sjøen */
    if(fabs_(ror-m->ror)>0.03f){ if((int)(T-m->tror)>0){ c_spill(12,0.8f,0,1); m->tror=T+650; } m->ror=ror; }
    if(m->seil<0) m->seil=se;
    if(fabs_(se-m->seil)>0.02f){ int rt=se>m->seil?1:-1; if(rt!=m->seilret||(int)(T-m->tseil)>0){ c_spill(rt>0?10:11,0.9f,0,1); m->tseil=T+2600; } m->seilret=rt; m->seil=se; m->tkn=T; }
    else if(T-m->tkn>900) m->seilret=0;
    if(se>0.3f&&sv>0.35f&&(int)(T-m->tflap)>0){ c_spill(9,0.5f+0.4f*clamp(sv,0,1),-side,1); m->tflap=T+(u32)(4200+rnd()*1500); }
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
/* effekt som sitter fast på skipet (spillets egen kobling 0x70f910: full matrise relativt til forelderen); p = lokalt punkt på skipet */
static char *fest(int id,char *b,float px,float py,float pz){
    float *m=D->m2; int i; char *s=P(b,0x24),*f; if(id<=0||!s) return 0;
    for(i=0;i<16;i++) m[i]=F(b,0x28+4*i);
    f=((char*(TC*)(char*,int,float*,int,char*,int,int,int,int,int))EFFECT)(s,id,m,0,b,1,0,1,-1,0);
    if(!f) return 0;
    if(P(f,0xd0)==b){ F(f,0xdc+48)=px; F(f,0xdc+52)=py; F(f,0xdc+56)=pz; }
    I(f,4)++; return f;
}
static void los(char **f){ char *o=*f; *f=0; if(!o) return; if(I(o,8)&1) ((void(TC*)(char*,int,int))I(P(o,0),0x90))(o,0,0); rel(o); }
static int lever(char **f){ if(*f&&!(I(*f,8)&1)){ rel(*f); *f=0; } return *f!=0; }
/* det spillet selv gjør med festede effekter (0x7106b0), men rett etter at skipet er flyttet: ellers henger de av og til ett bilde etter og flimrer */
static void folg(char *f,char *b){
    float *W=D->m2,*R,*B; int i,j; char *s; if(!f||!b||(I(f,8)&6)!=6||P(f,0xd0)!=b||!(I(f,0xc8)&1)||I(f,0xc8)&0x80||!(s=P(b,0x24))) return;
    R=&F(f,0xdc); B=&F(b,0x28);
    for(i=0;i<4;i++) for(j=0;j<4;j++) W[4*i+j]=R[4*i]*B[j]+R[4*i+1]*B[4+j]+R[4*i+2]*B[8+j]+R[4*i+3]*B[12+j];
    ((void(TC*)(char*,float*))SEKTM)(s,W);
    if(((int(TC*)(char*,char*))SAMMESEK)(f,b)) ((void(TC*)(char*,float*))I(P(f,0),0xb4))(f,W); else ((void(TC*)(char*,char*,float*))I(P(f,0),0xac))(f,s,W); }
static void folgalle(En *e){ int i; char *b=e->boat; for(i=0;i<6;i++) folg(e->fxs[i],b); for(i=0;i<4;i++) folg(e->fxb[i],b); folg(e->fxr,b); }
static void allelos(En *e){ int i; for(i=0;i<6;i++){ los(&e->fxs[i]); e->satt[i]=0; } for(i=0;i<4;i++) los(&e->fxb[i]); los(&e->fxr); }
static void slippe(En *e){ char *b=e->boat; allelos(e); e->boat=0; rel(b); }
/* holder skadelag, brann og røyk i takt med skaden (hvert sekund, og straks etter et treff) */
static void vedlike(En *e,char *b,float andel){
    static const float bp[4][3]={{0,0,-12},{-16,205,-12},{14,35,-2},{8,130,-14}}; int i,nb,id;
    if(!D->idtreff){ char nv[16]; int k; int (*lk)(const char*)=(int(*)(const char*))LOOKUP;
        #define SL(x) ({ int r_=lk(x); r_>0?r_:-1; })
        D->idtreff=SL("FX_RC_SKIP_TREFF"); D->idb1=SL("FX_RC_SKIP_BRANN1"); D->idb2=SL("FX_RC_SKIP_BRANN2"); D->idroyk=SL("FX_RC_SKIP_ROYK"); D->iddod=SL("FX_RC_SKIP_DOD");
        for(i=0;i<14;i++) nv[i]="FX_RC_SKADE_11"[i];
        nv[14]=0; for(i=0;i<6;i++) for(k=0;k<3;k++){ nv[12]='1'+i; nv[13]='1'+k; D->idsk[i][k]=SL(nv); } }
    for(i=0;i<6;i++){ if(!lever(&e->fxs[i])) e->satt[i]=0;
        if(e->niva[i]>e->satt[i]){ char *f=fest(D->idsk[i][e->niva[i]-1],b,0,0,0); if(f){ los(&e->fxs[i]); e->fxs[i]=f; e->satt[i]=e->niva[i]; } } }
    nb=andel<=0?4:andel<=0.25f?3:andel<=0.45f?2:andel<=0.7f?1:0;
    for(i=0;i<4;i++) if(!lever(&e->fxb[i])&&i<nb){ id=i&1?D->idb2:D->idb1; if(id<=0) id=D->idbrann;
        e->fxb[i]=i?fest(id,b,bp[i][0],bp[i][1],bp[i][2]):fest(id,b,e->bx,e->by,-12); }
    if(!lever(&e->fxr)&&andel<=0.45f) e->fxr=fest(D->idroyk,b,0,110,0);
}
static float fwdx(float*m){return m[1];} static float fwdy(float*m){return m[4];}
static void lok(float *m,float x,float y,float z,float *o){
    o[0]=m[0]*x+m[1]*y+m[2]*z+m[9]; o[1]=m[3]*x+m[4]*y+m[5]*z+m[10]; o[2]=m[6]*x+m[7]*y+m[8]*z+m[11]; }

static int ini(int k,const char*sec,const char*key,int def){ return k?((int(SC*)(const char*,const char*,int,const char*))k)(sec,key,def,(const char*)S_INI):def; }
static void start(void){
    int k=0,h; if(D->init) return; D->init=1; ((void(*)(void))KINST)(); D->seed=now()|1;
    h=((int(SC*)(const char*))G(GMH))((const char*)S_K32);
    if(h) k=((int(SC*)(int,const char*))G(GPA))(h,(const char*)S_GPPI);
    D->c_hp=ini(k,"fiende","hp",100); D->c_dmg=ini(k,"fiende","dmg",10); D->c_avst=ini(k,"fiende","avstand",2500);
    D->c_oml=ini(k,"fiende","omlading_ms",9000); D->c_arc=ini(k,"fiende","bredside",45); D->c_akt=ini(k,"fiende","aktiv_radius",2400);
    D->c_fart=ini(k,"fiende","fart",120); D->c_skade=ini(k,"fiende","skade",4);
    D->c_v=ini(k,"kanon","kulefart",900); D->c_g=ini(k,"kanon","tyngde",98);
    D->c_mann=ini(k,"mannskap","start",4);   /* 29: skip.ini start=0 (tomt skip); 4 uten ini */ D->c_mmaks=ini(k,"mannskap","maks",12); D->c_kontr=ini(k,"mannskap","kontrakt",5); if(D->c_mmaks<0) D->c_mmaks=0; D->c_snu=ini(k,"ror","snu",0)?-1:1; D->c_shp=ini(k,"skiphelse","hp",100); D->c_land=ini(k,"skiphelse","land",100); D->c_treff=ini(k,"skiphelse","treff",3); if(D->c_shp<1) D->c_shp=1;
    /* runde 17: kameraet om bord (TW2s interface.Camera.BoatZoomMax 0xd71758 = 100, AddZOnBoat 0xd71788 = 48; brukt i 0x4e48e9 når helten er om bord) */
    { int av=ini(k,"kamera","avstand",350),ho=ini(k,"kamera","hoyde",60); D->kmin0=GF(0xd71918); D->kbmax0=GF(0xd71758);
      D->kmax=av>=60?(float)av:350; D->kz=(float)ini(k,"kamera","start",250); if(D->kz>D->kmax) D->kz=D->kmax; if(D->kz<KNAER) D->kz=KNAER;
      D->kopp=ini(k,"kamera","tast_inn",0x26); D->kned=ini(k,"kamera","tast_ut",0x28); D->kfart=ini(k,"kamera","fart",250); D->kin=1;
      (void)ho; }
    D->hpaa=ini(k,"hud","paa",1); D->sint=ini(k,"sprut","intervall",500); D->c_senkpaa=ini(k,"skiphelse","synk",1); D->c_senk=ini(k,"skiphelse","synk_ved",0); D->c_ksperr=ini(k,"kamp","sperr_roret",1); D->c_kro=ini(k,"kamp","ro_sekunder",8);
    D->c_lyd=ini(k,"lyd","paa",1); D->c_vol=ini(k,"lyd","volum",70); if(D->c_vol<0) D->c_vol=0; if(D->c_vol>200) D->c_vol=200;
    if(D->c_hp<1) D->c_hp=1; if(D->c_v<1) D->c_v=900;
}
/* innkjøring: hver nye del slås på for seg (1 lagring/helse, 2 rormann, 3 mannskap, 4 lyd), 6 s hver ved roret. RCMusket\\steg.bin sier hvilken som er under prøve;
   står den der ved neste start, krasjet spillet i den delen, og bare den slås av (av). 9 = ferdig. */
#define PMS 6000
typedef struct { u32 m; int steg; u32 av; int ok; } Steg;
static int paa(int k){ return D->trinn>=k&&!((D->av>>k)&1); }
static int stegfil(void *r,int skriv,const char *navn,u32 len){
    int k=((int(SC*)(const char*))G(GMH))((const char*)S_K32),f; u32 n=0; int (SC*gp)(int,const char*)=(int(SC*)(int,const char*))G(GPA);
    int cf,rw,ch; if(!k) return -1; cf=gp(k,"CreateFileA"); rw=gp(k,skriv?"WriteFile":"ReadFile"); ch=gp(k,"CloseHandle"); if(!cf||!rw||!ch||!gp(k,"WriteFile")) return -1;
    f=((int(SC*)(const char*,u32,u32,int,u32,u32,int))cf)(navn,skriv?0x40000000u:0x80000000u,1,0,skriv?2:3,0x80,0); if(f==-1) return 0;
    ((int(SC*)(int,void*,u32,u32*,int))rw)(f,r,len,&n,0); ((int(SC*)(int))ch)(f); return n==len; }
static const char SFIL[]="RCMusket\\steg.bin";
static void nestesteg(int fra,u32 T){
    Steg r; while(fra<=4&&((D->av>>fra)&1)) fra++;
    D->trinn=fra>4?9:fra; D->tpr=T; r.m=0x32475453; r.steg=fra>4?0:fra; r.av=D->av; r.ok=fra>4; stegfil(&r,1,SFIL,16); }
static void innkjor(u32 T){
    Steg r; int i;
    if(D->trinn==9) return;
    if(!D->trinn){ i=stegfil(&r,0,SFIL,16); if(i<0){ D->trinn=9; return; }
        if(!i||r.m!=0x32475453||r.steg<0||r.steg>4){ D->av=0; nestesteg(1,T); return; }
        D->av=r.av; if(r.steg){ D->av|=1u<<r.steg; nestesteg(r.steg+1,T); } else if(r.ok) D->trinn=9; else nestesteg(1,T);
        return; }
    if(T-D->tpr>PMS) nestesteg(D->trinn+1,T); }
/* alt godkjent i en tidligere økt: slå på med en gang, også før roret tas */
static void godkjent(void){ Steg r; if(stegfil(&r,0,SFIL,16)==1&&r.m==0x32475453&&r.ok&&!r.steg){ D->av=r.av; D->trinn=9; } }
static void aktiv(void){ if(D->c_akt>0&&G(AKTR)<D->c_akt) ((void(*)(int))AKTSET)(D->c_akt); }
/* spillets eget navngitte lager på hvert objekt (obj+0x74); lagres og lastes med objektet (0x622520) */
static int hent(char *o,const char *k,char *ut){ char *s=0; int i=0;
    if(((int(TC*)(char*,const char*,char**))HENTATTR)(o,k,&s)&&s) for(;i<15&&s[13+i];i++) ut[i]=s[13+i];
    ut[i]=0; ((void(TC*)(char**))STRFRI)(&s); return i; }
static void sett(char *o,const char *k,const char *v){ ((void(TC*)(char*,const char*,const char*))SETTATTR)(o,k,v); }
static void lagre(En *e){ char t[8]; int n=e->hp>0?(int)(e->hp+0.99f):0,i; if(!e->boat) return; if(n>9999) n=9999;
    t[0]='0'+n/1000; t[1]='0'+n/100%10; t[2]='0'+n/10%10; t[3]='0'+n%10; t[4]=0; sett(e->boat,"RC_SKIP_HP",t);
    for(i=0;i<6;i++) t[i]='0'+e->niva[i];
    t[6]=0; sett(e->boat,"RC_SKIP_SONER",t); }
static void les(En *e,int maks){ char t[16]; int i,n=0; e->hp=maks; if(hent(e->boat,"RC_SKIP_HP",t)==4){ for(i=0;i<4;i++) n=n*10+(t[i]-'0'); e->hp=n>maks?maks:n; }
    if(hent(e->boat,"RC_SKIP_SONER",t)==6) for(i=0;i<6;i++) if(t[i]>='0'&&t[i]<='3') e->niva[i]=t[i]-'0'; }
static void tom(En *e){ int i; for(i=0;i<(int)(sizeof(En)/4);i++) ((int*)e)[i]=0; }
static char *hero(void){ return *(char**)HERO_PTR; }

/* mannskap: frittstående modeller i spillets egen liste (0x4591d0, modus 4 = tegnes hver frame), plass og bilde settes hver tikk */
typedef struct { float x,y,z,c,s; int slag,len; const char *sti; } Plass;
static const Plass PL[10]={{-33.90f,94.90f,-15.80f,-0.08814f,0.99611f,0,130,"MOD\\RC\\MANN_1.chv?MOD\\RC\\ANI_KANON1.chm"},
    {30.70f,95.20f,-15.20f,-0.00000f,-1.00000f,1,130,"MOD\\RC\\MANN_2.chv?MOD\\RC\\ANI_KANON3.chm"},
    {-35.50f,175.50f,-18.20f,0.05674f,0.99839f,0,130,"MOD\\RC\\MANN_3.chv?MOD\\RC\\ANI_KANON3.chm"},
    {33.50f,174.90f,-18.00f,-0.00000f,-1.00000f,1,130,"MOD\\RC\\MANN_4.chv?MOD\\RC\\ANI_KANON2.chm"},
    {-26.30f,230.40f,-15.10f,0.05674f,0.99839f,0,130,"MOD\\RC\\MANN_5.chv?MOD\\RC\\ANI_KANON3.chm"},
    {24.30f,229.50f,-15.10f,-0.00000f,-1.00000f,1,130,"MOD\\RC\\MANN_6.chv?MOD\\RC\\ANI_KANON2.chm"},
    {-17.60f,35.50f,-4.10f,-0.04624f,0.99893f,2,133,"MOD\\RC\\MANN_3.chv?MOD\\RC\\ANI_SKRUBB.chm"},
    {-0.10f,138.70f,-16.80f,1.00000f,-0.00000f,2,1215,"MOD\\RC\\MANN_5.chv?MOD\\RC\\ANI_STA.chm"},
    {21.00f,11.40f,-1.40f,-0.00000f,-1.00000f,2,1215,"MOD\\RC\\MANN_1.chv?MOD\\RC\\ANI_STA.chm"},
    {-3.30f,152.90f,-15.00f,-0.65500f,-0.75563f,2,220,"MOD\\RC\\MANN_4.chv?MOD\\RC\\ANI_KOST.chm"}};
static char *modell(int id){ char *p=*(char**)0xd6eff4; int n=G(0xd6eff8),i; for(i=0;i<n;i++,p+=100) if(I(p,0)==id) return p; return 0; }
static void modbort(int *id){ if(*id){ if(modell(*id-1)) ((void(*)(int))MODFJERN)(*id-1); *id=0; } }
static void mannbort(void){ int i; for(i=0;i<10;i++) modbort(&D->mid[i]); }
/* plass i skipet -> modellens matrise; lager modellen hvis den mangler (høyst én ny per tikk) */
static int modsett(char *b,const Plass *q,const char *sti,int *id,int *ny,float f){
    char *s=P(b,0x24),*p; float *B=&F(b,0x28),*W=D->m2; int j,n;
    for(j=0;j<3;j++){ W[j]=q->c*B[j]+q->s*B[4+j]; W[4+j]=-q->s*B[j]+q->c*B[4+j]; W[8+j]=B[8+j]; W[12+j]=q->x*B[j]+q->y*B[4+j]+q->z*B[8+j]+B[12+j]; }
    W[3]=W[7]=W[11]=0; W[15]=1; W[12]+=I(s,0x310); W[13]+=I(s,0x314);
    p=*id?modell(*id-1):0;
    if(!p){ if(*ny) return 0; *ny=1; n=((int(*)(int,const char*,float*,int,int))MODNY)(4,sti,W,0,0); *id=n>=0?n+1:0; if(n<0) return 0; }
    else { for(j=0;j<16;j++) F(p,8+4*j)=W[j]; ((void(*)(int))MODPLASS)(*id-1); }
    ((void(*)(int,float))MODBILDE)(*id-1,f); return 1; }
/* bilde i RCs ladeanimasjon for kanon k (0-2) når salven startet i t0: mannen hopper unna på 150 ms (130-160), resten følger ladetiden. -1 = ladd */
static float ladebilde(u32 T,u32 t0,int k,int lade){
    int d=k*G(G_SALVEMS),si=(int)(T-t0)-d; lade-=d;
    return si<0||si>=lade?-1.0f:si<150?130+0.2f*si:160+257.0f*(si-150)/(lade-150); }
/* kanonene er egne modeller på alle RC-skip (ruller inn ved skudd og skyves ut igjen, samme bilde som mannen) */
static void lanterner(char *b,int i,u32 T,int *ny); static void lantbort(int i); static void sprut(char *b,int i); static void sprutbort(int i); static void kamera(int paa); void kontrakt(char *b); void mannlagre(char *b,int n); static int senkeget(char *b,u32 T);
static void kanoner(char *b,u32 T){
    int i,j,ny=0,l[2]; u32 t0[2]; float f; En *e=0;
    if(T-D->ktp>500) for(i=0;i<NKS;i++) D->ks[i].t=T;          /* pause/lasting */
    D->ktp=T;
    for(i=0;i<NKS;i++) if(D->ks[i].b&&D->ks[i].b!=b&&T-D->ks[i].t>3000){ for(j=0;j<6;j++) modbort(&D->ks[i].id[j]); lantbort(i); D->ks[i].b=0; }
    if(!b) return;
    for(i=0;i<NKS;i++) if(D->ks[i].b==b) break;
    if(!(I(b,8)&1)){ if(i<NKS){ for(j=0;j<6;j++) modbort(&D->ks[i].id[j]); lantbort(i); D->ks[i].b=0; } return; }
    if(!P(b,0x24)) return;
    if(i==NKS){ for(i=0;i<NKS;i++) if(!D->ks[i].b) break; if(i==NKS) return; D->ks[i].b=b; for(j=0;j<6;j++) D->ks[i].id[j]=0; D->ks[i].lid[0]=D->ks[i].lid[1]=0; D->ks[i].lfx[0]=D->ks[i].lfx[1]=0; D->ks[i].lok=0; D->ks[i].lt=T; }
    D->ks[i].t=T; l[0]=l[1]=0; t0[0]=t0[1]=0;
    if(D->my.boat==b){ l[0]=l[1]=G(G_LADE)?G(G_LADE):10000; t0[0]=G(G_COOLL); t0[1]=G(G_COOLR); }
    else { for(j=0;j<NE;j++) if(D->e[j].boat==b) e=&D->e[j];
        if(e&&!e->dead&&e->side){ j=e->side>0; l[j]=D->c_oml<6000?D->c_oml:6000; t0[j]=e->tlast; } }
    for(j=0;j<6;j++){ f=l[j&1]>1500?ladebilde(T,t0[j&1],j>>1,l[j&1]):-1; modsett(b,&PL[j],"MOD\\RC\\KANON.chv?MOD\\RC\\ANI_KANONREKYL.chm",&D->ks[i].id[j],&ny,f<0?0:f); }
    lanterner(b,i,T,&ny); sprut(b,i); }
/* Runde 15: lanternene på mastene (LAMP_02, MOD\\RC\\LANTERNE.chv med origo i kroken). Kroken følger skipet; lanterna er en pendel i verden
   (Verlet: treghet, tyngde 98 enheter/s², demping), høyst 50 grader fra skipets loddlinje. Lyset (FX_RC_LANTERNE_LYS) sitter 9,35 under kroken langs pendelen. */
static const float LK[2][3]={{-1.967f,62.432f,22.105f},{-1.667f,199.032f,38.405f}};   /* krokene, cfg - O (build_var.py: lanterner) */
#define LLEN 7.988f
#define LLYS 9.35f
static void lantbort(int i){ int j; for(j=0;j<2;j++){ modbort(&D->ks[i].lid[j]); los(&D->ks[i].lfx[j]); } D->ks[i].lok=0; sprutbort(i); }
static void lanterner(char *b,int i,u32 T,int *ny){
    float *B=&F(b,0x28),*W=D->m2,p[3],d[3],u[3],dn,dt,k,l,c,cm=0.6428f,v[3],R[9],ax[3]; int j,m,n_; char *s=P(b,0x24),*f,*q;
    dt=(T-D->ks[i].lt)*0.001f; D->ks[i].lt=T; if(dt>0.05f) dt=0.05f; if(dt<0) dt=0;
    for(m=0;m<3;m++) ax[m]=-B[8+m];                              /* skipets loddlinje ned */
    for(j=0;j<2;j++){ float *X=D->ks[i].lx[j],*Xp=D->ks[i].lq[j];
        for(m=0;m<3;m++) p[m]=LK[j][0]*B[m]+LK[j][1]*B[4+m]+LK[j][2]*B[8+m]+B[12+m];
        if(!D->ks[i].lok||fabs_(X[0]-p[0])+fabs_(X[1]-p[1])+fabs_(X[2]-p[2])>3*LLEN){ for(m=0;m<3;m++) Xp[m]=X[m]=p[m]+ax[m]*LLEN; }
        k=0.99f-0.6f*dt;                                           /* demping */
        for(m=0;m<3;m++){ float x=X[m]; X[m]+=(X[m]-Xp[m])*k; Xp[m]=x; } X[2]-=98.0f*dt*dt;
        for(m=0;m<3;m++) d[m]=X[m]-p[m];
        l=fsq(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]); if(l<1e-4f){ for(m=0;m<3;m++) d[m]=ax[m]; l=1; }
        for(m=0;m<3;m++) d[m]/=l;
        c=d[0]*ax[0]+d[1]*ax[1]+d[2]*ax[2];
        if(c<cm){ float t[3],tl; for(m=0;m<3;m++) t[m]=d[m]-c*ax[m]; tl=fsq(t[0]*t[0]+t[1]*t[1]+t[2]*t[2]); if(tl<1e-4f){ for(m=0;m<3;m++) t[m]=B[m]; tl=1; }
            for(m=0;m<3;m++) d[m]=cm*ax[m]+0.7660f*t[m]/tl; }
        for(m=0;m<3;m++) X[m]=p[m]+d[m]*LLEN;
        for(m=0;m<3;m++) u[m]=d[0]*B[4*m]+d[1]*B[4*m+1]+d[2]*B[4*m+2];  /* retning i skipets ramme (radene i B er skipets akser) */
        dn=fsq(u[0]*u[0]+u[1]*u[1]+u[2]*u[2]); for(m=0;m<3;m++){ u[m]/=dn; D->ks[i].lu[j][m]=u[m]; }
        /* R tar (0,0,-1) til u; radene i W = bildet av skipets akser: W_r = sum_m R[m][r] B_m */
        v[0]=u[1]; v[1]=-u[0]; v[2]=0; c=-u[2]; k=1/(1+c);       /* v = (0,0,-1) x u */
        R[0]=1-k*v[1]*v[1]; R[1]=k*v[0]*v[1];   R[2]=v[1];
        R[3]=k*v[0]*v[1];   R[4]=1-k*v[0]*v[0]; R[5]=-v[0];
        R[6]=-v[1];         R[7]=v[0];          R[8]=1-k*(v[0]*v[0]+v[1]*v[1]);
        for(n_=0;n_<3;n_++) for(m=0;m<3;m++) W[4*n_+m]=R[n_]*B[m]+R[3+n_]*B[4+m]+R[6+n_]*B[8+m];
        W[3]=W[7]=W[11]=0; W[15]=1; for(m=0;m<3;m++) W[12+m]=p[m]; W[12]+=I(s,0x310); W[13]+=I(s,0x314);
        q=D->ks[i].lid[j]?modell(D->ks[i].lid[j]-1):0;
        if(!q){ if(!*ny){ *ny=1; n_=((int(*)(int,const char*,float*,int,int))MODNY)(4,"MOD\\RC\\LANTERNE.chv?MOD\\RC\\ANI_KANONREKYL.chm",W,0,0); D->ks[i].lid[j]=n_>=0?n_+1:0; if(n_>=0) ((void(*)(int,float))MODBILDE)(n_,0); } }
        else { for(m=0;m<16;m++) F(q,8+4*m)=W[m]; ((void(*)(int))MODPLASS)(D->ks[i].lid[j]-1); ((void(*)(int,float))MODBILDE)(D->ks[i].lid[j]-1,0); }
        if(!D->idlys) D->idlys=((int(*)(const char*))LOOKUP)("FX_RC_LANTERNE_LYS");
        for(m=0;m<3;m++) v[m]=LK[j][m]+u[m]*LLYS;
        if(D->idlys>0&&!lever(&D->ks[i].lfx[j])) D->ks[i].lfx[j]=fest(D->idlys,b,v[0],v[1],v[2]);
        if((f=D->ks[i].lfx[j])&&P(f,0xd0)==b){ F(f,0xdc+48)=v[0]; F(f,0xdc+52)=v[1]; F(f,0xdc+56)=v[2]; folg(f,b); } }
    D->ks[i].lok=1; }
static void mannskap(char *b,u32 T){
    char t[16]; float f; int i,j,n,ny=0,lade; const Plass *q;
    if(!P(b,0x24)) return;
    if(!D->nmann){ i=hent(b,"RC_SKIP_MANN",t); n=0; if(i) for(j=0;j<i;j++) n=n*10+(t[j]-'0'); else n=D->c_mann; D->nmann=(n<0?0:n>D->c_mmaks?D->c_mmaks:n)+1; }   /* 29: opptil maks (12); bare 10 plasser vises */
    n=D->my.hp>0?D->nmann-1:0; j=n>6?6:n; lade=10000-1000*j; G(G_LADE)=lade;     /* 0 mann 10 s, 6 eller flere 4 s */
    for(i=0;i<10;i++){ q=&PL[i];
        if(i>=n){ modbort(&D->mid[i]); continue; }
        if(q->slag<2){ f=ladebilde(T,(u32)G(q->slag?G_COOLR:G_COOLL),i>>1,lade); if(f<0) f=(float)((T*3/100+i*37)%130); }
        else f=(float)((T*3/100+i*53)%q->len);
        modsett(b,q,q->sti,&D->mid[i],&ny,f); }
}
/* skadelag og brann på ditt skip: brann først når det er ille */
static void mittvedl(void){ En *e=&D->my; float a=e->hp/D->c_shp; vedlike(e,e->boat,a<=0?0:a<=0.15f?0.4f:a<=0.3f?0.6f:1); }
/* vern: grafikkparametrene 0xe44c84-0xe44db4 (77 pekere, satt av 0xb66900) ble funnet overskrevet med 0x01-byte (krasj 0xb1cfdb). Friskt sett huskes hver tikk;
   er en peker uleselig, dumpes 0xe44400-0xe44e00 til RCMusket\\vern.bin (første gang per økt) og den riktige settes tilbake. */
#define VP ((char**)0xe44c84)
static int daarlig(char *p){ int f=G(IBRP); return ((int)p&3)||(f&&((int(SC*)(void*,int))f)(p,0x40)); }
char *c_vern(char *p){
    int i,d=0; char *ut=p;
    if(p&&!daarlig(p)) return p;
    for(i=0;i<77;i++) if(D->vok&&VP[i]!=D->vs[i]&&daarlig(VP[i])){
        if(!d++&&!D->vn++) stegfil((void*)0xe44400,1,"RCMusket\\vern.bin",0xa00);
        if(VP[i]==p) ut=D->vs[i];
        VP[i]=D->vs[i]; }
    return ut==p&&p?0:ut; }
static void vern(void){ int i,b=0; if(!G(IBRP)) return;
    for(i=0;i<77;i++) if(!VP[i]) return; else if(VP[i]!=D->vs[i]&&daarlig(VP[i])) b=1;
    if(b){ c_vern((char*)1); return; }
    for(i=0;i<77;i++) D->vs[i]=VP[i];
    D->vok=1; }
/* hver båts tick */
void c_ai(char *pb);
void c_tick(char *b){
    char *h=hero(),*a,*sm,t[16]; int i,f,ror,rc; En *e; u32 T;
    if(!D->init){ start(); godkjent(); } vern(); if(!h) return; aktiv();
    a=P(b,0x178); rc=a&&shapes(a)>=100; ror=P(h,0x140)==b;
    /* 29c/29f: uten deg ved roret på ditt skip styres fiendene videre (de flykter) fra hvilken som helst båts tikk – ditt sunkne skip tikker
       ikke lenger når det ligger på bunnen (Rancor 21:56: «de andre fleed, men stoppet etter en stund og ble bare stående») */
    if(D->my.boat&&P(h,0x140)!=D->my.boat&&now()-D->tprev>150){ D->aflykt=1; c_ai(D->my.boat); D->aflykt=0; }
    if(ror&&rc) innkjor(now());
    if(ror||!P(h,0x140)) kamera(ror&&rc);
    if(ror&&rc) kontrakt(b);
    if(ror&&paa(2)&&(sm=P(h,HELT_SM))){                           /* hero.smt: res1 = 0 ikke RC-skip, 1 rett fram, 2 babord, 3 styrbord (0x32c > 0 gir moment om -z = styrbord) */
        float u=F(b,0x32c)*D->c_snu,g=F(sm,0x14c)>1.5f?0.06f:0.14f; F(sm,0x14c)=!rc?0:u>g?3:u<-g?2:1; }
    if(rc&&!P(h,0x140)&&paa(2)&&(sm=P(h,HELT_SM))&&P(h,0x24)&&P(b,0x24)){      /* nær et RC-skip: si fra på forhånd, så går han rett til rattet uten TW2s sittestilling */
        char *q=P(h,0x24),*s=P(b,0x24); float dx=F(h,0x58)+I(q,0x310)-F(b,0x58)-I(s,0x310),dy=F(h,0x5c)+I(q,0x314)-F(b,0x5c)-I(s,0x314); if(dx*dx+dy*dy<360000) F(sm,0x14c)=1; }
    kanoner(rc?b:0,now());
    if(!rc||(ror&&!paa(1))) return;
    if(D->my.boat&&!(I(D->my.boat,8)&1)){ slippe(&D->my); mannbort(); D->nmann=0; }
    if(!(I(b,8)&1)) return;
    for(i=0;i<NO;i++) if(D->own[i]==b) goto eget;
    if(ror) sett(b,"RC_SKIP_EIER","1"); else if(!hent(b,"RC_SKIP_EIER",t)) goto fremmed;
    i=D->nown++&(NO-1); if(D->own[i]) rel(D->own[i]); D->own[i]=b; I(b,4)++;
  eget:
    if(ror) for(i=0;i<NE;i++) if(D->e[i].boat==b) slippe(&D->e[i]);
    e=&D->my;
    if(e->boat!=b){ if(e->boat&&!ror) return; if(e->boat) slippe(e); mannbort(); D->nmann=0; tom(e); e->boat=b; I(b,4)++; les(e,D->c_shp); }
    T=now(); i=senkeget(b,T); if(i==2) return; if(T-e->tved>1000){ e->tved=T; mittvedl(); }
    folgalle(e); if(!i&&paa(3)) mannskap(b,T);
    return;                                              /* ditt skip er aldri fiende, heller ikke etter lasting */
  fremmed:
    for(i=0;i<NE;i++) if(D->e[i].boat==b){ folgalle(&D->e[i]); return; }
    f=-1;
    for(i=0;i<NE;i++) if(D->e[i].boat&&!(I(D->e[i].boat,8)&1)) slippe(&D->e[i]);
    for(i=0;i<NE;i++) if(!D->e[i].boat){ f=i; break; }
    if(f<0) return;
    e=&D->e[f]; tom(e);
    e->boat=b; I(b,4)++; les(e,D->c_hp); if(e->hp<=0){ e->dead=1; e->tdead=now()-60000; e->z0=F(b,0x60); } e->circ=(f&1)?1:-1;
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

/* støt: brått farstap (land, stein, brygge, skip) og skraping mot bunnen. Vanlig bremsing er under 15 per s (målt), støt mer enn 20 på et øyeblikk */
static const float kpt[6][2]={{0,285},{-18,200},{18,200},{-22,90},{22,90},{0,-20}};
static void stoet(char *b,char *a,char *s,float *pv,u32 T,float dt){
    En *e=&D->my; float v=fsq(pv[0]*pv[0]+pv[1]*pv[1]),c[3],best=0,d,sk=0,x,y,z; int i,full,kp=-1; char *t;
    if(e->boat!=b) return;
    if(e->hp<=0){ F(b,0x1dc)=0; G(G_COOLL)=G(G_COOLR)=T; if(!kinem(a)&&v>1){ float *q=getv(a,0xe8,c); setv(a,0xe0,pv[0]*0.97f,pv[1]*0.97f,q[2]); } return; }   /* vrak: ingen seil, ingen kanoner */
    if(T-D->tg>300) { D->gref=v; D->tslag=0; }
    D->tg=T; if(v>D->gref) D->gref=v; else { D->gref-=30*dt; if(D->gref<v) D->gref=v; }
    for(i=0;i<6;i++){ lok(D->pp,kpt[i][0],kpt[i][1],-55,c); x=c[0]; y=c[1]; t=norm(s,&x,&y,&full); if(!full||!P(t,0x90)) continue;
        z=(float)((long double(TC*)(char*,int,int))TERRH)(t,(int)x,(int)y)-c[2]; if(z>best){ best=z; kp=i; } }
    if(!D->tslag&&D->gref-v>20&&T-D->tstoet>1200){ D->tslag=T; D->vfor=D->gref; D->vmin=v; }
    if(D->tslag){ if(v<D->vmin) D->vmin=v;
        if(T-D->tslag>250){ d=D->vfor-D->vmin; sk=clamp((d-15)*0.22f,2,30); D->tslag=0; D->tstoet=D->tskrap=T; D->gref=v;
            c_spill(15,clamp(0.4f+d*0.008f,0,1.2f),0,1); c_spill(5,1,0,1); if(d>80) c_spill(14,0.8f,0,1); } }
    else if(kp>=0&&v>12&&T-D->tskrap>1200){ D->tskrap=T; sk=1; c_spill(5,0.9f,0,1); c_spill(15,0.35f,0,0.8f); }
    if(sk<=0||D->c_land<=0) return;
    if(kp<0) kp=1+(rnd()>0);                             /* ikke land under: baugen tok støtet */
    e->hp-=sk*D->c_land*0.01f; if(e->hp<0) e->hp=0;
    if(sk>1){ i=(kpt[kp][1]>174?0:kpt[kp][1]>82?2:4)+(kpt[kp][0]>0?1:0); if(e->niva[i]<3) e->niva[i]++; lok(D->pp,kpt[kp][0],kpt[kp][1],-20,c); fx(D->idtreff,s,c[0],c[1],c[2]); }
    e->bx=0; e->by=kpt[kp][1]*0.8f; e->tved=0; lagre(e); GF(G_TZ)=e->hp+1000*(int)(sk*10); post(0x4e555247,b,0);   /* GRUN */
}
/* fra spillerskipets tick, én gang per frame */
/* Runde 16: fiendeskip i nabosektor. Ved sektorbytte (spilleren ved roret): sjanse for et nytt RC_SKONNERT_01 i en nabosektor som ikke ligger bak
   (retning til naboens origo mot baugen, prikkprodukt >= -0,3). Plassen er naboens kant mot spilleren, 700 inn, på sjø (høydekartet lastet, 5 punkter under
   flytehøyden - 120), minst f_avst unna. Laget med sektorens egen metode 0x59b250 (det samme Create gjør via 0x8f6d10). Inntil f_maks levende fiender. */
#define LAG 0x59b250
#define T3 __attribute__((section(".t3"),noinline))
#define T3D __attribute__((section(".t3d")))
#define T2 __attribute__((section(".t2"),noinline))
#define T4 __attribute__((section(".t4"),noinline))
#define T4D __attribute__((section(".t4d")))
#define T5 __attribute__((section(".t5"),noinline))
#define T5D __attribute__((section(".t5d")))
T2 static void fobj_bort(char *o){ if(I(o,8)&1) ((void(TC*)(char*,int,int))I(P(o,0),0x90))(o,0,0); }
T2 static void flogg(int kode,int k,float x,float y,float z){ int i=D->fl.n++%16; D->fl.m=0x4b534e46; D->fl.r[i][0]=now(); D->fl.r[i][1]=kode; D->fl.r[i][2]=k; D->fl.r[i][3]=(int)x; D->fl.r[i][4]=(int)y; D->fl.r[i][5]=(int)z;
    stegfil(&D->fl,1,"RCMusket\\fiendeskip.bin",sizeof(D->fl)); }
T2 static int sjo(char *n,float x,float y,float zmax){ static const float o[5][2]={{0,0},{220,0},{-220,0},{0,220},{0,-220}}; int k;
    if(!P(n,0x90)) return 0;
    for(k=0;k<5;k++){ float px=x+o[k][0],py=y+o[k][1]; if(px<1||py<1||px>F(n,0x25c)-1||py>F(n,0x260)-1) return 0;
        if((float)((long double(TC*)(char*,int,int))TERRH)(n,(int)px,(int)py)>zmax) return 0; }
    return 1; }
T2 static int erfiende(char *o){ int i; for(i=0;i<NE;i++) if(D->e[i].boat==o) return 1; return 0; }
T2 static void nabofiende(char *pb,char *ps,u32 T){
    int i,k,nk=0,cnt=0,kand[4]; float cx,cy,fl,gx,gy,zmax;
    if(!D->f_init){ int h=((int(SC*)(const char*))G(GMH))((const char*)S_K32),kk=h?((int(SC*)(int,const char*))G(GPA))(h,(const char*)S_GPPI):0; D->f_init=1;
        D->f_sj=ini(kk,"fiendeskip","sjanse",30); D->f_maks=ini(kk,"fiendeskip","maks",3); D->f_pause=ini(kk,"fiendeskip","pause",30);
        D->f_fjern=ini(kk,"fiendeskip","fjern_sunket",20); D->f_avst=ini(kk,"fiendeskip","min_avstand",1600); if(D->f_maks>NE) D->f_maks=NE; D->ft=T-600000; }
    /* rydde: borte fra verden, eller aldri engasjert og mer enn én sektor unna */
    for(i=0;i<4;i++){ char *o=D->sp[i],*s; if(!o) continue;
        if(!(I(o,8)&1)){ D->sp[i]=0; rel(o); continue; }
        s=P(o,0x24); if(s&&!erfiende(o)){ int dx=I(s,0x310)-I(ps,0x310),dy=I(s,0x314)-I(ps,0x314),w=(int)F(ps,0x25c)*3/2;
            if(dx>w||dx<-w||dy>w||dy<-w){ flogg(9,i,(float)dx,(float)dy,0); fobj_bort(o); D->sp[i]=0; rel(o); } } }
    if(ps==D->fsek) return;
    i=!D->fsek; D->fsek=ps; if(i) return;                                   /* første gang: ingen sektorbytte ennå */
    for(i=0;i<NE;i++) if(D->e[i].boat&&!D->e[i].dead&&(I(D->e[i].boat,8)&1)) cnt++;
    for(i=0;i<4;i++) if(D->sp[i]&&!erfiende(D->sp[i])) cnt++;
    if(cnt>=D->f_maks){ flogg(1,cnt,0,0,0); return; }
    if(T-D->ft<(u32)D->f_pause*1000){ flogg(2,(int)(T-D->ft),0,0,0); return; }
    if((rnd()+1)*50>=D->f_sj){ flogg(3,0,0,0,0); return; }
    cx=fwdx(D->pp); cy=fwdy(D->pp); fl=fsq(cx*cx+cy*cy); if(fl<0.05f) return; cx/=fl; cy/=fl;
    for(k=0;k<4;k++){ char *n=P(ps,0x290+4*k); float dx,dy,d; if(!n) continue;
        dx=(float)(I(n,0x310)-I(ps,0x310)); dy=(float)(I(n,0x314)-I(ps,0x314)); d=fsq(dx*dx+dy*dy); if(d<1) continue;
        if((dx*cx+dy*cy)/d>=-0.3f) kand[nk++]=k; }
    if(!nk){ flogg(4,0,0,0,0); return; }
    gx=F(pb,0x58)+I(ps,0x310); gy=F(pb,0x5c)+I(ps,0x314); zmax=F(pb,0x60)-120;
    for(i=0;i<nk;i++){ int kk=kand[((int)((rnd()+1)*50)+i)%nk]; char *n=P(ps,0x290+4*kk); float dx=(float)(I(n,0x310)-I(ps,0x310)),dy=(float)(I(n,0x314)-I(ps,0x314)),d=fsq(dx*dx+dy*dy),px,py,W=F(n,0x25c),H=F(n,0x260); int j;
        static const float lat[5]={0,900,-900,1800,-1800};
        dx/=d; dy/=d; px=-dy; py=dx;
        for(j=0;j<5;j++){ float x=gx-I(n,0x310)+px*lat[j],y=gy-I(n,0x314)+py*lat[j],ex,ey; char *o;
            x=clamp(x,700,W-700); y=clamp(y,700,H-700);
            ex=x+I(n,0x310)-gx; ey=y+I(n,0x314)-gy; if(ex*ex+ey*ey<(float)D->f_avst*D->f_avst) continue;
            if(!sjo(n,x,y,zmax)) continue;
            o=((char*(TC*)(char*,const char*,float,float,float,int,int,int,int))LAG)(n,"RC_SKONNERT_01",x,y,F(pb,0x60),0,1,-1,1);
            flogg(o?8:5,kk,x,y,zmax);
            if(!o) return;
            for(k=0;k<4;k++) if(!D->sp[k]){ D->sp[k]=o; I(o,4)++; break; }
            D->ft=T; return; } }
    flogg(6,nk,gx,gy,zmax); }
/* Runde 16: vannsprut fra RC (SHIP\\splash1 / splashLeft / splashRight / splashBack) ved WATER_01 / WATER_LEFT / WATER_RIGHT / WATER_BACK i SHIP_01.vdf,
   regnet om til båtens ramme (cfg - O: -x - 1,6, z + 152, y - 28,5; vannlinja = vdf y 0). På over 35 i fart (vannrett), av under 20. En effekt som er brent ut, festes på nytt. */
static const float SPP[4][3]={{-1.6f,296.87f,-28.5f},{-31.70f,249.96f,-28.5f},{28.50f,249.96f,-28.5f},{-1.6f,2.28f,-28.5f}};
static const char *const SPN[4]={"FX_RC_SPRUT_BAUG","FX_RC_SPRUT_V","FX_RC_SPRUT_H","FX_RC_SPRUT_AKTER"};
T3 static void sprutbort(int i){ int k; for(k=0;k<4;k++) los(&D->sfx[i][k]); D->spon[i]=0; }
T3 static void sprut(char *b,int i){ char *a=P(b,0x178); float v_[4],*v,s; int k; u32 T=now();
    if(!a||!actor(b)) return;
    v=getv(a,0xe8,v_); s=v[0]*v[0]+v[1]*v[1];
    if(s>35*35) D->spon[i]=1; else if(s<20*20&&D->spon[i]) sprutbort(i);
    if(!D->spon[i]) return;
    for(k=0;k<4;k++){ if(!D->idsp[k]) D->idsp[k]=((int(*)(const char*))LOOKUP)(SPN[k]);
        /* 19c: RC-spruten brenner ut på brøkdelen av et sekund, og hver ny festing leser .prt-fila fra disken (filelog: 1611 ganger for baugen i én test).
           Ny festing tidligst skip.ini [sprut] intervall ms (standard 500) etter forrige på samme punkt. */
        if(D->idsp[k]>0&&!lever(&D->sfx[i][k])&&(int)(T-D->snext[i][k])>=0){ D->sfx[i][k]=fest(D->idsp[k],b,SPP[k][0],SPP[k][1],SPP[k][2]); D->snext[i][k]=T+D->sint; } } }
/* Runde 17b (Rancor 27.12: «musehjulet setter vinkel på kanon nå; piltastene opp og ned til kamerazoom»): ved roret på et RC-skip låses TW2s båtzoom
   (cam.mount.zoom.min 0xd71918 = interface.Camera.BoatZoomMax 0xd71758 = kz), og piltastene flytter kz (fart enheter/s, 60..avstand). Ellers tilbake til spillets verdier. */
/* 28 (Rancor 20:36 «ok»): kamerasporet stoppet – ingen kamerakroker, ingen kameralogg; kameraet ved roret er spillets eget (TW2 + Pirat-DLC).
   Funnene (runde 26–27) står i docs/rc-vendor-kartlegging.md. */
T2 static void kamera(int paa){ (void)paa; }
/* Runde 19 (Rancor 27.12: «bruke TW2s egne HUD-elementer: hestens stolpe viser kanonvinkelen, heltens helse viser skipets når man er i kontroll»).
   Runde 18 (RCs bredsidehjul tegnet selv) er tatt bort. Kroken 0x80ceeb i TW2s HUD-tegning (etter at verdiene er lest inn, før heltens helsekule)
   kaller c_hudv(L) med funksjonens lokale tall: L[1] = maks helse, L[2] = helse, L[11] = delgrense (den røde kula +0x2c8), L[6] = maks og L[15] = nå for hestestolpen (+0x2fc).
   Ved roret på ditt RC-skip byttes de: kula = skrogets helse (c_shp / my.hp), hestestolpen = kanonvinkelen (G_ELEV mellom KEMIN og KEMAX) i prosent. Bare det som tegnes endres. */
/* Merkeverktøy (Rancor 29.12: «pil opp tasten. lag verktøyet»): pil opp (VK_UP 0x26) legger én post til RCMusket\\posisjon.bin:
   'MERK', tid, heltens x/y/z og retning (matrisens rad +0x38/+0x3c) i sektorens egne koordinater, sektorpekeren, sektorens opphav (+0x310/+0x314),
   størrelse (+0x25c/+0x260) og de første 0x600 byte av sektorobjektet (for å finne navnet). ready.wav spilles som kvittering. Leser bare. */
typedef struct { u32 m,t; float x,y,z,fx,fy; char *s; int ox,oy; float sx,sy; int n,pad; int sek[0x180]; } Merk;
static const char MK1[]="RCMusket\\posisjon.bin"; static const char MK2[]="RCMusket\\ready.wav"; static const char MK3[]="winmm.dll"; static const char MK4[]="PlaySoundA";
T2 static void merk(void){
    int ned=(((short(SC*)(int))G(GAKS))(0x26)&0x8000)!=0,ny=ned&&!D->mkned,k,f,cf,wr,ch,i; u32 n=0; char *h,*s; Merk r; int (SC*gp)(int,const char*);
    D->mkned=ned; if(!ny||!(h=hero())||!(s=P(h,0x24))) return;
    r.m=0x4b52454d; r.t=now(); r.x=F(h,0x58); r.y=F(h,0x5c); r.z=F(h,0x60); r.fx=F(h,0x38); r.fy=F(h,0x3c); r.s=s;
    r.ox=I(s,0x310); r.oy=I(s,0x314); r.sx=F(s,0x25c); r.sy=F(s,0x260); r.n=++D->nmk; r.pad=0;
    for(i=0;i<0x180;i++) r.sek[i]=((int*)s)[i];
    k=((int(SC*)(const char*))G(GMH))((const char*)S_K32); if(!k) return; gp=(int(SC*)(int,const char*))G(GPA);
    cf=gp(k,"CreateFileA"); wr=gp(k,"WriteFile"); ch=gp(k,"CloseHandle"); if(!cf||!wr||!ch) return;
    f=((int(SC*)(const char*,u32,u32,int,u32,u32,int))cf)(MK1,4,1,0,4,0x80,0); if(f==-1) return;   /* FILE_APPEND_DATA, OPEN_ALWAYS */
    ((int(SC*)(int,void*,u32,u32*,int))wr)(f,&r,sizeof(r),&n,0); ((int(SC*)(int))ch)(f);
    { int m=((int(SC*)(const char*))G(GMH))(MK3),p=m?gp(m,MK4):0; if(p) ((int(SC*)(const char*,int,int))p)(MK2,0,0x20001); } }
/* Fast plassering, første forsøk (Rancor 29.12: «plassere han akkurat der»): Shipwright (RC_SHIP_VENDOR) settes én gang på stedet fra
   skip.ini [shipwright] x, y, z (sektorens egne koordinater, fra merkeverktøyet; Map_5_A01 ANTATT ut fra filloggen). Sektoren kjennes igjen ved
   opphav (+0x310/+0x314) = 0 og terrenghøyden på stedet innen 15 av z. Lages med sektorens egen metode 0x59b250 (som Create), får butikken
   av c_vend, og heltens egenskap RC_SHIPWRIGHT_1 = 1 hindrer at han lages på nytt (følger lagringen). Logg i fiendeskip.bin: kode 30 = laget, 31 = feil sektor. */
static const char PL0[]="RC_SHIPWRIGHT_1"; static const char PL1[]="shipwright"; void c_vend(char *o);
T2 static void plasser(void){ char *h=hero(),*s=h?P(h,0x24):0,t[16],*o; float dx,dy,g;
    if(!s||s==D->plsek||!P(s,0x90)) return;            /* 0x90 = terrenget (som sjo); uten det prøves det igjen neste frame */
    D->plsek=s;
    if(!D->plinit){ int m=((int(SC*)(const char*))G(GMH))((const char*)S_K32),kk=m?((int(SC*)(int,const char*))G(GPA))(m,(const char*)S_GPPI):0; D->plinit=1;
        D->plpaa=ini(kk,PL1,"paa",1); D->plx=ini(kk,PL1,"x",3537); D->ply=ini(kk,PL1,"y",4861); D->plz=ini(kk,PL1,"z",-157); }
    if(!D->plpaa||I(s,0x310)||I(s,0x314)||hent(h,PL0,t)) return;
    if(D->plx<1||D->ply<1||D->plx>F(s,0x25c)-1||D->ply>F(s,0x260)-1) return;
    g=(float)((long double(TC*)(char*,int,int))TERRH)(s,D->plx,D->ply);
    dx=g-(float)D->plz; if(dx<0) dx=-dx; if(dx>15){ flogg(31,(int)g,(float)D->plx,(float)D->ply,(float)D->plz); return; }
    o=((char*(TC*)(char*,const char*,float,float,float,int,int,int,int))LAG)(s,"RC_SHIP_VENDOR",(float)D->plx,(float)D->ply,(float)D->plz,0,1,-1,1);
    flogg(30,o?1:0,(float)D->plx,(float)D->ply,g); (void)dy;
    if(!o) return;
    c_vend(o); sett(h,PL0,"1"); }
/* Plasseringsmodus (Rancor 29.12: «du legger inn prop, jeg sjekker at det stemmer in game ... velge en npc, trader, quest giver (kommer) eller props.
   Jeg ser så en preview ... lokasjon og rotasjon. Jeg lukker spillet, du kan lese hva som er lagt inn»). Numpad (NumLock på):
   0 = modus av/på, 4/6 = forrige/neste i katalogen, 8/2 = lenger unna/nærmere, 7/1 = drei, 9/3 = opp/ned, 5 = plasser, , (desimal) = angre siste.
   Forhåndsvisningen er et ekte objekt laget med sektorens 0x59b250 foran helten (retning = matrisens rad +0x38/+0x3c). 0x59b250s 6. argument er
   retningen i 1/256 omdreining (int * pi / 128, 0x59b414). z = 0 gir bakkehøyden (0x587f00); ellers terrenghøyde + høyde. Katalogen leses fra
   skip.ini [plassering] antall, 1, 2, ... Hver plassering og angring legges til RCMusket\\plassering.bin ('PLAS'). RC_SHIP_VENDOR får butikk ved plassering. */
typedef struct { u32 m,t; int type,n; char kl[32]; char *s; int ox,oy; float sx,sy,x,y,z; int rot,hoy,dist; char *o; float hx,hy,hz,fx,fy; int ob[24]; } Plas;
static const char PM0[] T4D="plassering"; static const char PM1[] T4D="RCMusket\\plassering.bin"; static const char PM2[] T4D="GetPrivateProfileStringA"; static const char PM3[] T4D="antall"; static const char PM4[] T4D="RCMusket\\dry.wav"; static const char PM5[] T4D="CreateFileA"; static const char PM6[] T4D="WriteFile"; static const char PM7[] T4D="CloseHandle"; static const char PM8[] T4D="GetPrivateProfileIntA"; static const char PM9[] T4D=""; static const char PM10[] T4D="RCMusket\\ready.wav"; static const char PM11[] T4D="navn"; static const char PM12[] T4D="Props"; static const char PM13[] T4D=" "; static const char PM14[] T4D="/"; static const char PM15[] T4D=": "; static const char PM16[] T4D="kategorier"; static const char PM17[] T4D="Placement: "; static const char PM18[] T4D="Placement mode off"; static const char PM19[] T4D="Placed: "; static const char PM20[] T4D="Undone: "; static const char PM21[] T4D="(removed)"; static const char PM22[] T4D="Removed"; static const char PM23[] T4D="Nothing to remove (aim at it so the interact icon shows)";
static const char PMK[] T4D="PHX_BARREL_01\0PHX_CRATE_01\0PHX_CRATE_02\0PHX_LADDER_01\0PHX_WHEEL_01\0PHX_BUCKET_01\0PHX_ROADBLOCK\0PHX_RAFT_01\0PHX_BOOKS\0SHOPKEEPER_01\0CITIZEN_10_1\0RC_SHIP_VENDOR";
#define NPMK 12
T4 static int k32(const char *f){ int k=((int(SC*)(const char*))G(GMH))((const char*)S_K32); return k?((int(SC*)(int,const char*))G(GPA))(k,f):0; }
T4 static void pmlyd(const char *w){ int m=((int(SC*)(const char*))G(GMH))(MK3),p=m?((int(SC*)(int,const char*))G(GPA))(m,MK4):0; if(p) ((int(SC*)(const char*,int,int))p)(w,0,0x20001); }
/* Kategorier (Rancor 22.26): skip.ini [plassering] kategorier = antall; seksjon [katN]: navn, antall, 1, 2, ... Mangler [kat1], brukes den
   innebygde lista (PMK) som kategori 1 «Props». Tekst på skjermen med spillets egen SetConsoleText (0x47a170, cdecl, ett argument:
   vanlig tekst eller «translate...»-nøkkel; samme vei som quest-skriptenes meldinger, forsvinner av seg selv). */
T4 static void tall(char *b,int k){ int i=0; if(k>=10) b[i++]='0'+k/10%10; b[i++]='0'+k%10; b[i]=0; }
T4 static int kat_sek(int c,char *sek){ sek[0]='k'; sek[1]='a'; sek[2]='t'; tall(sek+3,c); return 0; }
T4 static int kat_ant(int c){ char sek[8]; int g=k32(PM8); kat_sek(c,sek); return ini(g,sek,PM3,c==1?NPMK:0); }
T4 static void katalog2(int c,int k,const char *key,char *b){ char n[4],sek[8]; int g=k32(PM2); const char *d=PM9;
    if(c==1&&key==0&&k>=1&&k<=NPMK){ int j=1; d=PMK; while(j<k){ while(*d) d++; d++; j++; } }
    if(key==PM11&&c==1) d=PM12;
    tall(n,k); kat_sek(c,sek);
    b[0]=0; if(g) ((int(SC*)(const char*,const char*,const char*,char*,int,const char*))g)(sek,key?key:n,d,b,64,(const char*)S_INI);
    else { int i=0; while(d[i]&&i<63){ b[i]=d[i]; i++; } b[i]=0; } b[63]=0; }
/* katalogpost «KLASSE|Visningsnavn» (29.12, stor katalog): klassen er delen før |, teksten på skjermen viser delen etter */
T4 static void katalog(int k,char *b){ int i; katalog2(D->pc,k,0,b); for(i=0;b[i];i++) if(b[i]=='|'){ b[i]=0; break; } }
T4 static const char *visnavn(int k,char *b){ int i,j; katalog2(D->pc,k,0,b); for(i=0;b[i];i++) if(b[i]=='|'){ for(j=i+1;b[j];j++) if(b[j]=='|'){ b[j]=0; break; } return b+i+1; } return b; }
/* 30.12 (Rancor 00.48: «npc's og physic based objekts må være statiske inntil man har trykket 5»): 3. felt i posten er en statisk klasse
   uten kollisjon (PV_n, MID_S_NOCLIP) som brukes som forhåndsvisning; den ekte klassen lages først på numpad 5. Uten 3. felt: klassen selv. */
T4 static void pvklasse(int k,char *b){ int i,j,n=0; katalog2(D->pc,k,0,b); for(i=0;b[i];i++) if(b[i]=='|'&&++n==2){ for(j=0;b[i+1+j]&&b[i+1+j]!='|';j++) b[j]=b[i+1+j]; b[j]=0; return; } for(i=0;b[i];i++) if(b[i]=='|'){ b[i]=0; break; } }
T4 static int leggtil(char *t,int i,const char *s){ while(*s&&i<126) t[i++]=*s++; t[i]=0; return i; }
T4 static void vis(const char *forst,int full){ char t[128],nm[64],kl[64],n[4]; int i=0;
    i=leggtil(t,i,forst);
    if(full){ katalog2(D->pc,0,PM11,nm); i=leggtil(t,i,nm); i=leggtil(t,i,PM13); tall(n,D->pk); i=leggtil(t,i,n); i=leggtil(t,i,PM14); tall(n,D->pn); i=leggtil(t,i,n); i=leggtil(t,i,PM15); i=leggtil(t,i,visnavn(D->pk,kl)); }
    ((void(*)(const char*))0x47a170)(t); }
T4 static void velgkat(int c,int dir){ int f; if(D->pnc<1) D->pnc=1;   /* hopper over tomme kategorier i retning dir */
    for(f=0;f<D->pnc;f++){ if(c<1) c=D->pnc; if(c>D->pnc) c=1; if(kat_ant(c)>0) break; c+=dir; }
    D->pc=c; D->pn=kat_ant(c); if(D->pn<1) D->pn=1; if(D->pn>99) D->pn=99; if(D->pk<1||D->pk>D->pn) D->pk=1; }
T4 static void plaslogg(int type,char *o,const char *kl,float x,float y,float z){ Plas r; char *h=hero(),*s=h?P(h,0x24):0; int f,cf,wr,ch,i; u32 n=0;
    r.m=0x53414c50; r.t=now(); r.type=type; r.n=++D->pnr; for(i=0;i<32;i++) r.kl[i]=0; for(i=0;i<31&&kl[i];i++) r.kl[i]=kl[i];
    r.s=s; r.ox=s?I(s,0x310):0; r.oy=s?I(s,0x314):0; r.sx=s?F(s,0x25c):0; r.sy=s?F(s,0x260):0; r.x=x; r.y=y; r.z=z; r.rot=D->pr; r.hoy=D->ph; r.dist=D->pd; r.o=o;
    r.hx=h?F(h,0x58):0; r.hy=h?F(h,0x5c):0; r.hz=h?F(h,0x60):0; r.fx=h?F(h,0x38):0; r.fy=h?F(h,0x3c):0;
    for(i=0;i<24;i++) r.ob[i]=o?((int*)o)[i]:0;
    cf=k32(PM5); wr=k32(PM6); ch=k32(PM7); if(!cf||!wr||!ch) return;
    f=((int(SC*)(const char*,u32,u32,int,u32,u32,int))cf)(PM1,4,1,0,4,0x80,0); if(f==-1) return;
    ((int(SC*)(int,void*,u32,u32*,int))wr)(f,&r,sizeof(r),&n,0); ((int(SC*)(int))ch)(f); }
/* plass2 krasjet (Rancor 22.16, etter mange forhåndsvisninger av RC_SHIP_VENDOR): objekter som fjernes slippes ikke med en gang, men ligger i en
   ring på 8 og slippes først når plassen brukes igjen (sekunder senere), så spillet rekker å slutte å bruke dem (modell som lastes, markør, AI). */
/* katalog1 krasjet (Rancor 23.22: «etter en stund bytta mellom ulike npc's»): et objekt i ringen slippes bare hvis det har ligget der i minst
   10 s; ellers blir det liggende (et par fjernede figurer i minnet). Personer (enheter, 0x112 som markørsjekken 0x657421) lages høyst én gang i
   sekundet og først når målet har flyttet seg 3 m. */
/* tom3 (Rancor 00.42: krasj da en forhåndsvist NPC som var drept/i vannet ble byttet bort): fjernes nå med spillets egen ec.RemoveObject-kjerne
   0x8ae730 (stdcall: [o+8] & 2, så o->vt+0x90(0,0)), ikke vår egen sjekk på bit 1. */
T4 static void grav(char *o){ int i=D->pgi++&7; ((void(SC*)(char*))0x8ae730)(o); if(D->pgrav[i]&&now()-D->pgt[i]>=10000) rel(D->pgrav[i]); D->pgrav[i]=o; D->pgt[i]=now(); }
T4 static void pvbort(void){ char *o=D->pv; D->pv=0; if(o) grav(o); }
/* tast: bit = tastens plass i D->pmned. 1 ved nytt trykk; rep=1 gir gjentakelse når den holdes (etter 350 ms, så hvert 70. ms) */
T4 static int tast(int vk,int bit,int rep){ int ned=(((short(SC*)(int))G(GAKS))(vk)&0x8000)!=0,var=(D->pmned>>bit)&1; u32 T=now();
    if(ned) D->pmned|=1<<bit; else D->pmned&=~(1<<bit);
    if(!ned) return 0; if(!var){ D->prt=T+350; return 1; }
    if(rep&&(int)(T-D->prt)>=0){ D->prt=T+70; return 1; } return 0; }
/* fjern3 (Rancor 30.12 16.13: «se siktekors i placemode og fjerne ting med å sikte på de og trykke - på numpad»). Fjern2-loggen viste at
   0x4f16d0/[0xddbf90] bare gir ting med interaksjonsikon, og at rutenettet på sektor+0x1f0 bare har enheter. Alle objekter ligger i sektorens
   hovedrutenett (0x57cc10): bredde +0x1d0, høyde +0x1d4, ruter +0x1d8 à 20 byte, 160 enheter per rute. Liste 1 (løse: enheter, kister, boder;
   vt+0xc0 = 1): start rute+4, neste objekt+0x18. Liste 0 (statiske: hus, brygger, props; vt+0xc0 = 0): start rute+8, neste objekt+0x1c.
   Numpad - i plasseringsmodus slår på fjernemodus: forhåndsvisningen tas bort, og siktepunktet (samme sted som forhåndsvisningen, 8/2 = avstand)
   velger nærmeste objekt innen 6 m; navnet (klasse-id) og avstanden vises. Numpad - igjen fjerner det (0x8ae730, som RemoveObject; våre egne
   siste plasseringer via ringen). Numpad 5 går tilbake til plassering. Aldri helten, ditt skip eller forhåndsvisningen. Logg: type 3. */
static const char FJ0[] T5D="Remove: "; static const char FJ1[] T5D="Remove: nothing within 6 m (aim with 8/2, 5 = back)"; static const char FJ2[] T5D=" m) | numpad - = remove, 5 = back";
static const char FJ3[] T5D="object "; static const char FJ4[] T5D="person "; static const char FJ5[] T5D="Removed: "; static const char FJ6[] T5D="IsBadReadPtr";
static int FJ[7] __attribute__((section(".t5w")))={0,0,-1,0,0,0,-1}; static char FJN[40] __attribute__((section(".t5w")));   /* på, mål, sist viste mål, sist viste avstand, IsBadReadPtr, «Removed» vises til */
T5 static int fjok(char *p,int n){ if(!FJ[4]) FJ[4]=k32(FJ6); return p&&FJ[4]&&!((int(SC*)(void*,u32))FJ[4])(p,n); }
T5 static int fjtall(char *b,int i,u32 v){ char t[12]; int n=0; do { t[n++]='0'+v%10; v/=10; } while(v&&n<11); while(n) b[i++]=t[--n]; b[i]=0; return i; }
T5 static char *fjfinn(char *h,char *s,float ax,float ay,float *db,int *lst){ char *best=0,*o; int W,H,cx,cy,x,y,l,k; float d,dx,dy; *db=60.0f*60.0f;
    if(!fjok(s,0x264)) return 0; W=I(s,0x1d0); H=I(s,0x1d4); if(W<=0||H<=0||W>256||H>256||!fjok(P(s,0x1d8),W*H*20)) return 0;
    cx=(int)(ax/160.0f); cy=(int)(ay/160.0f);
    for(y=cy-1;y<=cy+1;y++) for(x=cx-1;x<=cx+1;x++){ char *c; if(x<0||y<0||x>=W||y>=H) continue; c=P(s,0x1d8)+(y*W+x)*20;
        for(l=0;l<2;l++) for(o=P(c,l?4:8),k=0;o&&k<2000&&fjok(o,0x64);o=P(o,l?0x18:0x1c),k++){
            if(o==h||o==D->my.boat||o==D->pv||!(I(o,8)&2)) continue;
            dx=F(o,0x58)-ax; dy=F(o,0x5c)-ay; d=dx*dx+dy*dy; if(d<*db){ *db=d; best=o; *lst=l; } } }
    return best; }
/* bake2: klassenavn fra id via spillets navnetabell (hash på 0xd71110, 0x5ca3e0: bøtter +4, antall +8; node: neste +0, navn (char*) +8, id +0xc).
   Bare bokstaver, tall, _ og - godtas; ellers tomt navn (da vises og logges id-en). Siste oppslag huskes (FJ[6]). */
T5 static const char *fjnavn(int id){ char *m=(char*)0xd71110,*b=P(m,4),*nd,*q; int n=I(m,8),i,k,j;
    if(id==FJ[6]&&FJN[0]) return FJN; FJ[6]=-1; FJN[0]=0;
    if(id<=0||n<=0||n>4000000||!fjok(b,n*4)) return FJN;
    for(i=0;i<n;i++) for(nd=P(b,i*4),k=0;nd&&k<64;nd=P(nd,0),k++) if(I(nd,0xc)==id){ q=P(nd,8); if(!fjok(q,1)) return FJN;
        for(j=0;j<39&&q[j];j++){ char c=q[j]; if(!((c>='A'&&c<='Z')||(c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='_'||c=='-')){ FJN[0]=0; return FJN; } FJN[j]=c; } FJN[j]=0; FJ[6]=id; return FJN; }
    return FJN; }
/* bake2: skip.ini [fjern] antall, og per post «ID,KLASSE,x,y,opphavx,opphavy» (KLASSE kan være #id). Når helten kommer inn i sektoren med det
   opphavet, fjernes objektet av den klassen som står innen 3 enheter fra x,y (hovedrutenettet), én gang: heltens egenskap PLR_<ID> = 1 (følger
   lagringen; spillet husker selv at det er borte). Finnes det ikke (allerede borte), prøves det igjen neste gang uten skade. Logg 35. */
static const char RF0[] T5D="fjern"; static const char RF1[] T5D="PLR_"; static const char RF2[] T5D="1";
T4 static int tallen(const char **p);
/* sett1 (Rancor 30.12 «set-dresse stedet som en dock»): [fast]-feltet z kan være «@X;Y;tillegg» = terrenghøyden i X,Y + tillegg, absolutt.
   Da står brygge-deler ute i vannet på samme høyde som Pier 2 (laget på bakken i 3517,4900), ikke på havbunnen. Ugyldig punkt = bakken. */
T5 static int fjzref(const char **p,char *s,float *zz){ const char *q=*p; int v[3]={0,0,0},n=0,neg;
    if(*q!='@') return 0; q++;
    while(n<3){ neg=0; if(*q=='-'){ neg=1; q++; } else if(*q=='+') q++; while(*q>='0'&&*q<='9') v[n]=v[n]*10+(*q++-'0'); if(neg) v[n]=-v[n]; n++; if(*q==';') q++; else break; }
    while(*q&&*q!=',') q++; if(*q==',') q++; *p=q; *zz=0;
    if(v[0]>=1&&v[1]>=1&&v[0]<F(s,0x25c)-1&&v[1]<F(s,0x260)-1){ *zz=(float)((long double(TC*)(char*,int,int))TERRH)(s,v[0],v[1])+v[2]; if(*zz==0) *zz=0.01f; }
    return 1; }
T5 static void plfjern(char *h,char *s){ int g=k32(PM2),gi=k32(PM8),ant,k,i,x,y,ox,oy,cid,W,H,cx,cy,l,n; char b[96],nn[4],id[24],kl[40],at[32],t[16],*o,*best,*c; const char *p;
    if(!g||!gi||!fjok(s,0x264)) return; ant=ini(gi,RF0,PM3,0); if(ant>99) ant=99;
    W=I(s,0x1d0); H=I(s,0x1d4); if(W<=0||H<=0||W>256||H>256||!fjok(P(s,0x1d8),W*H*20)) return;
    for(k=1;k<=ant;k++){
        tall(nn,k); b[0]=0; ((int(SC*)(const char*,const char*,const char*,char*,int,const char*))g)(RF0,nn,PM9,b,96,(const char*)S_INI); b[95]=0;
        p=b; for(i=0;*p&&*p!=','&&i<15;i++) id[i]=*p++; id[i]=0; while(*p&&*p!=',') p++; if(*p==',') p++;
        for(i=0;*p&&*p!=','&&i<39;i++) kl[i]=*p++; kl[i]=0; while(*p&&*p!=',') p++; if(*p==',') p++;
        if(!id[0]||!kl[0]) continue;
        x=tallen(&p); y=tallen(&p); ox=tallen(&p); oy=tallen(&p);
        if(I(s,0x310)!=ox||I(s,0x314)!=oy) continue;
        i=leggtil(at,0,RF1); leggtil(at,i,id); if(hent(h,at,t)) continue;
        if(kl[0]=='#'){ const char *q=kl+1; cid=tallen(&q); } else cid=((int(*)(const char*))LOOKUP)(kl);
        if(cid<=0) continue;
        best=0; cx=x/160; cy=y/160;
        for(n=0;n<9&&!best;n++){ int xx=cx+n%3-1,yy=cy+n/3-1; if(xx<0||yy<0||xx>=W||yy>=H) continue; c=P(s,0x1d8)+(yy*W+xx)*20;
            for(l=0;l<2&&!best;l++){ int kk=0; for(o=P(c,l?4:8);o&&kk<2000&&fjok(o,0x64);o=P(o,l?0x18:0x1c),kk++){ float dx=F(o,0x58)-x,dy=F(o,0x5c)-y;
                if(o!=h&&o!=D->my.boat&&(I(o,8)&2)&&I(o,0xc)==cid&&dx*dx+dy*dy<=9.0f){ best=o; break; } } } }
        flogg(35,best?1:0,(float)x,(float)y,(float)k);
        if(best){ ((void(SC*)(char*))0x8ae730)(best); sett(h,at,RF2); } } }
T5 static void fjvis(char *o,float db,int l,int alltid){ char t[128]; int i,dm=0; float r=db,g;
    if(o){ int n; g=r>1?r/2:1; for(n=0;n<20;n++) g=(g+r/g)/2; dm=(int)(g+0.5f); }   /* avstand i enheter (1 enhet = 10 cm = 1 dm) */
    if(!alltid&&o==(char*)FJ[2]&&(dm-FJ[3])*(dm-FJ[3])<4) return;
    FJ[2]=(int)o; FJ[3]=dm; if(!o){ ((void(*)(const char*))0x47a170)(FJ1); return; }
    i=leggtil(t,0,FJ0); { const char *nm=fjnavn(I(o,0xc)); if(nm[0]) i=leggtil(t,i,nm); else { i=leggtil(t,i,(l&&I(o,0)==0xc9106c)?FJ4:FJ3); i=fjtall(t,i,(u32)I(o,0xc)); } }
    t[i++]=' '; t[i++]='('; i=fjtall(t,i,(u32)(dm/10)); t[i++]='.'; t[i++]='0'+dm%10; t[i]=0; i=leggtil(t,i,FJ2);
    ((void(*)(const char*))0x47a170)(t); }
/* work1 (Rancor 30.12 «finn en måte å plassere statiske vendors på»): diagnose. Handlerne i grunnspillet står ved usynlige arbeidspunkter
   (work_config.xml, «Selling», NODE_SELL.vdf). I fjernemodus skriver Numpad + RCMusket\workdump.bin: alle objekter innen 8 m fra siktepunktet
   i hovedrutenettet (0x400 byte hver + navn), og for nærmeste enhet 0x1400 byte + 0x200 byte av hvert objekt den peker på (vtabell i .rdata).
   Bare lesing. */
static const char WD0[] __attribute__((section(".t5d")))="RCMusket\\workdump.bin";
typedef struct { u32 m; int tag,l,n; char *o,*vt; int id; char nm[40]; } Wdr;
T5 static void wdw(int f,int wr,const void *b,int n){ u32 k=0; ((int(SC*)(int,const void*,u32,u32*,int))wr)(f,b,n,&k,0); }
T5 static void wdrec(int f,int wr,int tag,int l,char *o,int n){ Wdr r; int i; const char *nm; r.m=0x31524457; r.tag=tag; r.l=l; r.n=n; r.o=o; r.vt=0; r.id=0; for(i=0;i<40;i++) r.nm[i]=0;
    if(fjok(o,n)){ r.vt=P(o,0); r.id=I(o,0xc); if(tag<3){ nm=fjnavn(r.id); for(i=0;i<39&&nm[i];i++) r.nm[i]=nm[i]; } wdw(f,wr,&r,sizeof r); wdw(f,wr,o,n); } else { r.n=0; wdw(f,wr,&r,sizeof r); } }
T5 static void wdump(char *h,char *s,float ax,float ay){ int cf=k32(PM5),wr=k32(PM6),ch=k32(PM7),f,W,H,x,y,l,k,cx,cy,i,cnt=0; char *c,*o,*u=0; float bu=1e9f,dx,dy,d;
    if(!cf||!wr||!ch||!fjok(s,0x264)) return; W=I(s,0x1d0); H=I(s,0x1d4); if(W<=0||H<=0||W>256||H>256||!fjok(P(s,0x1d8),W*H*20)) return;
    f=((int(SC*)(const char*,u32,u32,int,u32,u32,int))cf)(WD0,4,1,0,4,0x80,0); if(f==-1) return;
    { float hd[4]; hd[0]=ax; hd[1]=ay; hd[2]=F(h,0x58); hd[3]=F(h,0x5c); wdrec(f,wr,0,0,h,0x100); wdw(f,wr,hd,16); }
    cx=(int)(ax/160.0f); cy=(int)(ay/160.0f);
    for(y=cy-1;y<=cy+1;y++) for(x=cx-1;x<=cx+1;x++){ if(x<0||y<0||x>=W||y>=H) continue; c=P(s,0x1d8)+(y*W+x)*20;
        for(l=0;l<2;l++) for(o=P(c,l?4:8),k=0;o&&k<2000&&fjok(o,0x64);o=P(o,l?0x18:0x1c),k++){ dx=F(o,0x58)-ax; dy=F(o,0x5c)-ay; d=dx*dx+dy*dy;
            if(d<80.0f*80.0f&&cnt<120){ wdrec(f,wr,1,l,o,0x400); cnt++; if(o!=h&&I(o,0)==0xc9106c&&d<bu){ bu=d; u=o; } } } }
    if(u){ wdrec(f,wr,2,0,u,0x1400); for(i=0;i<0x1400;i+=4){ char *q=P(u,i); if(q&&fjok(q,0x200)&&P(q,0)>=(char*)0xc70000&&P(q,0)<(char*)0xd00000) wdrec(f,wr,3,i,q,0x200); } }
    { char *m=(char*)0xd71110,*b=P(m,4),*nd; int n=I(m,8),j,t=0; wdrec(f,wr,5,0,m,0x20);   /* navnetabellen: hode + noen noder og nøkler */
      if(n>0&&n<4000000&&fjok(b,n*4)) for(j=0;j<n&&t<12;j++) if((nd=P(b,j*4))){ wdrec(f,wr,6,j,nd,0x20); if(fjok(P(nd,8),4)) wdrec(f,wr,7,j,P(nd,8),0x40); t++; } }
    ((int(SC*)(int))ch)(f); pmlyd(PM4); }
/* gud1 (Rancor 31.12 00.39: «når placement mode er på, kan god mode skru seg på da? samt sette move speed opp og ned med noen ubrukte keys»).
   Gud: spillets egen konsollkommando Immortal (0x744260) kaller [0xdd4b6c]->0x62d200(på/av) (thiscall, ret 4); tilstanden ligger i [[h+0x10a0]] (2 = udødelig).
   Slås på når modusen slås på, og av igjen når modusen slås av, men bare hvis det var vi som slo den på.
   Fart: spillets innstilling hero.move.fastrunspeed (0xd7f360, 1,0) og fastswimspeed (0xd7f364, 1,3), som ganger farten når helten sprinter (0x635154).
   Home = raskere, End = saktere, bare i modusen; tilbake til spillets verdier når modusen slås av. */
static int GU[4] __attribute__((section(".t5w")));   /* 0 vi slo på gud, 1 farttrinn, 2 lagret? */ static float GUF[2] __attribute__((section(".t5w")));
static const unsigned char GUT[6] __attribute__((section(".t5d")))={10,15,20,30,40,60};   /* x0,1 */
static const char GU0[] __attribute__((section(".t5d")))="Sprint speed x"; static const char GU1[] __attribute__((section(".t5d")))="  (Home/End)";
T5 static void gudfart(void){ float m=GUT[GU[1]]/10.0f; if(!GU[2]){ GUF[0]=*(float*)0xd7f360; GUF[1]=*(float*)0xd7f364; GU[2]=1; }
    *(float*)0xd7f360=GUF[0]*m; *(float*)0xd7f364=GUF[1]*m; }
T5 static void gud(void){ char *c=*(char**)0xdd4b6c,*t; int pa=D->pm!=0;
    if(c&&fjok(c,0x10a4)&&(t=P(c,0x10a0))&&fjok(t,4)){
        if(pa&&!GU[0]&&I(t,0)!=2){ ((void(TC*)(char*,int))0x62d200)(c,1); if(I(t,0)==2) GU[0]=1; }
        else if(!pa&&GU[0]){ GU[0]=0; if(I(t,0)==2) ((void(TC*)(char*,int))0x62d200)(c,0); } }
    else if(!pa) GU[0]=0;
    if(!pa){ if(GU[2]){ *(float*)0xd7f360=GUF[0]; *(float*)0xd7f364=GUF[1]; GU[2]=0; } GU[1]=0; return; }
    { int d=tast(0x24,14,0)?1:tast(0x23,15,0)?-1:0; if(d){ char b[64]; int i,v; GU[1]+=d; if(GU[1]<0) GU[1]=0; if(GU[1]>5) GU[1]=5; gudfart(); v=GUT[GU[1]];
        i=leggtil(b,0,GU0); i=fjtall(b,i,v/10); b[i++]=','; b[i++]='0'+v%10; b[i]=0; leggtil(b,i,GU1); ((void(*)(const char*))0x47a170)(b); pmlyd(PM4); } } }
/* lenke1 (Rancor 23.26: «kan vi sette walk speed til 0? eller som i unreal, attach actor?»): eksperiment. En lenket person settes tilbake
   til hjemmepunktet sitt hver runde: posisjonen (+0x58/+0x5c/+0x60, matrisens 4. rad) skrives, og spillets egen oppdatering vt+0xb4
   (0x6240c0, flytter objektet i sektorens rutenett) kalles. I fjernemodus mot vist person: Numpad 7 = lenk/slipp, Numpad 1 = slipp alle.
   Høyst 8; glemmes ved lasting, og når personen er borte fra verden. */
static char *LNK[8] __attribute__((section(".t5w"))); static float LNP[8][16] __attribute__((section(".t5w")));
static const char SY0[] __attribute__((section(".t5d")))="Leashed here (numpad 7 again = release)"; static const char SY1[] __attribute__((section(".t5d")))="Released"; static const char SY2[] __attribute__((section(".t5d")))="All released";
T5 static void lenke(void){ int i; char *u; for(i=0;i<8;i++) if((u=LNK[i])){
        if(!fjok(u,0x100)||I(u,0)!=0xc9106c||!(I(u,8)&2)){ LNK[i]=0; continue; }
        { char *b_=P(u,0x3f4),*m_,*r_;   /* lenke3: tøm gangruten hver runde, som SuspendUnit gjør (0x512270 -> hjerne vt+0x20(1) -> [[hjerne+0x78]+0x10] -> 0x8d64f0) */
          if(b_&&fjok(b_,0x80)&&I(b_,0)==0xc99eec&&(m_=P(b_,0x78))&&fjok(m_,0x14)&&(r_=P(m_,0x10))&&fjok(r_,8)&&P(r_,4)) ((void(TC*)(char*))0x8d64f0)(r_); }
        if(F(u,0x58)!=LNP[i][12]||F(u,0x5c)!=LNP[i][13]) ((void(TC*)(char*,float*))I(P(u,0),0xb4))(u,LNP[i]); } }   /* vt+0xb4 = 0x6240c0 (ret 4): ny 4x4-matrise, kopieres til +0x28 */
T5 static void syordre(char *u,int typ){ int i,fri=-1;
    if(typ==0){ for(i=0;i<8;i++) LNK[i]=0; ((void(*)(const char*))0x47a170)(SY2); pmlyd(PM10); return; }
    if(typ!=2||!u||I(u,0)!=0xc9106c||!fjok(u,0x100)) return;
    for(i=0;i<8;i++){ if(LNK[i]==u){ LNK[i]=0; ((void(*)(const char*))0x47a170)(SY1); pmlyd(PM10); return; } if(!LNK[i]&&fri<0) fri=i; }
    if(fri<0) fri=0; LNK[fri]=u; { int q_; for(q_=0;q_<16;q_++) LNP[fri][q_]=F(u,0x28+4*q_); } ((void(*)(const char*))0x47a170)(SY0); pmlyd(PM10); }
/* plass1 (Rancor 22.54 «man kan feilplassere ting da blir plassert oppå forhåndsvismeshen»): stedfortreder -> ekte lages ikke i samme
   runde som stedfortrederen fjernes (spillet fjerner kollisjonen først senere, så den ekte landet oppå). Ventende plassering i PV[]. */
static char PVK[40] __attribute__((section(".t5w"))); static float PVF[4] __attribute__((section(".t5w"))); static int PVI[3] __attribute__((section(".t5w")));
T5 static void plvent_sett(const char *kl,float x,float y,float z,int r){ int i; for(i=0;i<39&&kl[i];i++) PVK[i]=kl[i]; PVK[i]=0; PVF[0]=x; PVF[1]=y; PVF[2]=z; PVI[0]=r; PVI[1]=(int)now(); PVI[2]=1; }
T5 static void plvent(char *s){ char *o; if(!PVI[2]||now()-(u32)PVI[1]<400u) return;   /* plass2: 0,4 s, så stedfortrederens kollisjon er borte (én runde var for kort for personer) */ PVI[2]=0; if(!s) return;
    o=((char*(TC*)(char*,const char*,float,float,float,int,int,int,int))LAG)(s,PVK,PVF[0],PVF[1],PVF[2],PVI[0],1,-1,1); if(!o) return;
    I(o,4)++; plaslogg(1,o,PVK,PVF[0],PVF[1],0);
    if(D->pnob==8){ int i; rel(D->pob[0]); for(i=0;i<7;i++) D->pob[i]=D->pob[i+1]; D->pnob=7; }
    D->pob[D->pnob++]=o; c_vend(o);
    pmlyd(PM10); { char t[128],v[64]; int i=leggtil(t,0,PM19); leggtil(t,i,visnavn(D->pk,v)); vis(t,0); } }
/* fiender1 (Rancor 30.12 22.54: «kunne plassere fiender ... må enkelt kunne justere level»): katalogposten «EN_X|Navn|PV|L» er en fiende;
   klassen som lages er EN_X_Lnn (make_katalog.py lager nivåene under). Numpad 9/3 velger nivå (i stedet for høyde) når en fiende er valgt. */
static const unsigned char ENN[17] __attribute__((section(".t5d")))={1,3,5,8,10,13,15,18,20,25,30,35,40,45,50,55,60};
static int ENI[1] __attribute__((section(".t5w")))={4};   /* nivå 10 */
static const char EN0[] __attribute__((section(".t5d")))=": level "; static const char EN1[] __attribute__((section(".t5d")))="  (numpad 9/3 = level, 5 = place)";
T5 static int fiende(int k){ char b[64]; int i,n=0; katalog2(D->pc,k,0,b); for(i=0;b[i];i++) if(b[i]=='|'&&++n==3) return b[i+1]=='L'; return 0; }
T5 static void fiendeklasse(char *kl){ int i=0,L=ENN[ENI[0]]; while(kl[i]&&i<56) i++; kl[i++]='_'; kl[i++]='L'; kl[i++]='0'+L/10; kl[i++]='0'+L%10; kl[i]=0; }
T5 static void fiendenivaa(int d){ char t[128],v[64]; int i; ENI[0]+=d; if(ENI[0]<0) ENI[0]=0; if(ENI[0]>16) ENI[0]=16;
    i=leggtil(t,0,visnavn(D->pk,v)); i=leggtil(t,i,EN0); i=fjtall(t,i,ENN[ENI[0]]); leggtil(t,i,EN1); ((void(*)(const char*))0x47a170)(t); pmlyd(PM4); }
/* Kalles fra pmodus hver ramme når plasseringsmodus er på: tast = numpad - ble trykket nå. Returnerer 1 når fjernemodus er på (pmodus hopper da over
   forhåndsvisningen). */
T5 static int fjmodus(char *h,int tast){ char *s=h?P(h,0x24):0,*o; float ax,ay,db; int l=0,i,j;
    if(!h||!s){ FJ[0]=0; return 0; }
    if(FJ[0]&&(((short(SC*)(int))G(GAKS))(0x65)&0x8000)){ FJ[0]=0; FJ[1]=0; FJ[2]=-1; vis(PM17,1); return 0; }   /* numpad 5: tilbake til plassering */
    if(!FJ[0]&&!tast) return 0;
    if(!FJ[0]){ FJ[0]=1; FJ[1]=0; FJ[2]=-1; pvbort(); pmlyd(PM10); tast=0; }
    ax=F(h,0x58)+F(h,0x38)*D->pd; ay=F(h,0x5c)+F(h,0x3c)*D->pd;
    { static int wk __attribute__((section(".t5w"))); int ned=(((short(SC*)(int))G(GAKS))(0x6b)&0x8000)!=0; if(ned&&!wk) wdump(h,s,ax,ay); wk=ned; }   /* work1: Numpad + (/ bytter kategori) */
    o=fjfinn(h,s,ax,ay,&db,&l);
    { static int sk __attribute__((section(".t5w"))); int k7=(((short(SC*)(int))G(GAKS))(0x67)&0x8000)?1:0, k9=(((short(SC*)(int))G(GAKS))(0x69)&0x8000)?2:0, k1=(((short(SC*)(int))G(GAKS))(0x61)&0x8000)?4:0, n=k7|k9|k1;
      if(n&&!sk&&o&&o==(char*)FJ[1]) syordre(o,k7?2:k9?3:0); sk=n; if(n) return 1; }   /* stay1 */
    if(tast&&FJ[1]&&o==(char*)FJ[1]){ const char *nm;
        wdump(h,s,F(o,0x58),F(o,0x5c));   /* work1: det som fjernes, dumpes først (Rancor 22.17/22.23) */
        nm=fjnavn(I(o,0xc)); plaslogg(3,o,nm[0]?nm:PM21,F(o,0x58),F(o,0x5c),F(o,0x60));
        for(i=0;i<D->pnob;i++) if(D->pob[i]==o) break;
        if(i<D->pnob){ for(j=i;j<D->pnob-1;j++) D->pob[j]=D->pob[j+1]; D->pob[--D->pnob]=0; grav(o); }
        else ((void(SC*)(char*))0x8ae730)(o);
        pmlyd(PM4); { char t[80]; int k=leggtil(t,0,FJ5); if(nm[0]) leggtil(t,k,nm); else { k=leggtil(t,k,FJ3); fjtall(t,k,(u32)I(o,0xc)); } ((void(*)(const char*))0x47a170)(t); } FJ[1]=0; FJ[2]=-1; FJ[5]=(int)(now()+1500); return 1; }
    FJ[1]=(int)o; if(tast||(int)(now()-(u32)FJ[5])>=0) fjvis(o,db,l,tast); return 1; }
T4 static void pmodus(void){ char *h=hero(),*s=h?P(h,0x24):0,kl[64],*o; float x,y,z,dx,dy;
    /* fast1 (Rancor 23.39: modusen var på da han lagret, og ved lasting ble det plassert tilfeldige ting): ny helt = spill lastet. Modusen slås av,
       og alle pekere til objekter fra forrige verden glemmes uten å røres (de finnes ikke lenger). */
    if(h&&h!=D->phelt){ int i; if(D->phelt){ D->pm=0; D->pv=0; D->pnob=0; PVI[2]=0; { int q_; for(q_=0;q_<8;q_++) LNK[q_]=0; } GU[0]=0; for(i=0;i<8;i++){ D->pob[i]=0; D->pgrav[i]=0; } } D->phelt=h; }
    /* Meny/pause (HUD-en ikke tegnet i over 3 s, samme helt): forhåndsvisningen fjernes og modusen slås av, så den ikke havner i neste lagring. */
    if(D->pm&&D->ptid&&now()-D->ptid>3000){ pvbort(); D->pm=0; }
    D->ptid=now();
    plvent(D->pm?s:0);   /* plass1: ventende ekte ting etter stedfortreder */
    lenke();   /* lenke1: lenkede personer tilbake til hjemmepunktet, også når modusen er av */
    gud();   /* gud1: udødelig og sprintfart mens modusen er på */
    if(tast(0x60,0,0)){ D->pm=!D->pm; FJ[0]=0; FJ[1]=0;
        if(D->pm){ int g=k32(PM8); D->pnc=ini(g,PM0,PM16,1); if(D->pnc<1) D->pnc=1; if(D->pnc>99) D->pnc=99; if(D->pc<1||D->pc>D->pnc) D->pc=1; velgkat(D->pc,1); if(!D->pd) D->pd=30; pmlyd(PM10); vis(PM17,1); }
        else { pvbort(); pmlyd(PM4); vis(PM18,0); } }
    if(!D->pm) return;
    if(tast(0x66,1,0)){ D->pk=D->pk%D->pn+1; vis(PM17,1); }
    if(tast(0x64,2,0)){ D->pk=D->pk>1?D->pk-1:D->pn; vis(PM17,1); }
    if(tast(0x6a,11,0)){ D->pk=1; velgkat(D->pc+1,1); vis(PM17,1); }   /* numpad * = neste kategori */
    if(tast(0x6f,12,0)){ D->pk=1; velgkat(D->pc-1,-1); vis(PM17,1); }   /* numpad / = forrige kategori */
    if(tast(0x68,3,1)&&D->pd<1000) D->pd+=5;   /* 1 enhet ≈ 10 cm: 30 = 3 m, steg 0,5 m */
    if(tast(0x62,4,1)&&D->pd>10) D->pd-=5;
    if(tast(0x67,5,1)) D->pr=(D->pr+4)&255;
    if(tast(0x61,6,1)) D->pr=(D->pr-4)&255;
    if(tast(0x69,7,1)){ if(fiende(D->pk)) fiendenivaa(1); else D->ph+=2; }   /* fiender1: 9/3 = nivå for fiender */
    if(tast(0x63,8,1)){ if(fiende(D->pk)) fiendenivaa(-1); else D->ph-=2; }
    if(tast(0x6e,9,0)&&D->pnob>0){ o=D->pob[--D->pnob]; D->pob[D->pnob]=0; katalog(D->pk,kl); plaslogg(2,o,kl,0,0,0); grav(o); pmlyd(PM4); vis(PM20,0); }
    /* Fjerneverktøy: fjern1 brukte 0x4f16d0 (bare ting med interaksjonsikon); fjern3 bruker sektorens hovedrutenett, se fjmodus i .t5. */
    if(fjmodus(h,tast(0x6d,13,0))) return;   /* fjern3: fjernemodus (se .t5) */
    if(!h||!s||!P(s,0x90)) return;
    x=F(h,0x58)+F(h,0x38)*D->pd; y=F(h,0x5c)+F(h,0x3c)*D->pd;
    if(tast(0x65,10,0)&&D->pv){ char pk_[64]; o=D->pv; katalog(D->pk,kl); if(fiende(D->pk)) fiendeklasse(kl); pvklasse(D->pk,pk_);
        { const char *a=kl,*c=pk_; while(*a&&*a==*c){ a++; c++; } if(*a||*c){   /* forhåndsvisningen er en stedfortreder: lag den ekte nå */
            float z_=0; if(D->ph&&D->pvx>=1&&D->pvy>=1&&D->pvx<F(s,0x25c)-1&&D->pvy<F(s,0x260)-1) z_=(float)((long double(TC*)(char*,int,int))TERRH)(s,(int)D->pvx,(int)D->pvy)+D->ph;
            grav(o); D->pv=0; D->pvt=now()-250u; plvent_sett(kl,D->pvx,D->pvy,z_,D->pr); return; } }   /* plass1: den ekte lages neste runde, når stedfortrederen er borte */
        D->pv=0;
        plaslogg(1,o,kl,D->pvx,D->pvy,0);   /* z: 0 = bakken (spillet), ellers terrenghøyde + hoy */
        if(D->pnob==8){ rel(D->pob[0]); { int i; for(i=0;i<7;i++) D->pob[i]=D->pob[i+1]; } D->pnob=7; }   /* bare de 8 siste kan angres; den eldste blir stående */
        D->pob[D->pnob++]=o;
        c_vend(o);
        pmlyd(PM10); { char t[128],v[64]; int i=leggtil(t,0,PM19); leggtil(t,i,visnavn(D->pk,v)); vis(t,0); } return; }
    if(D->pv&&!(I(D->pv,8)&1)){ D->pv=0; }   /* borte av seg selv (drept, fjernet av spillet): glemmes uten å røres */
    dx=x-D->pvx; dy=y-D->pvy; if(dx<0) dx=-dx; if(dy<0) dy=-dy;
    if(D->pv&&dx<(D->pvu?30:3)&&dy<(D->pvu?30:3)&&D->pvk==D->pc*100+D->pk&&D->pvh==D->ph&&D->pvr==D->pr) return;
    if(PVI[2]) return;   /* plass2: ingen ny forhåndsvisning før den ekte er laget */
    if(now()-D->pvt<(D->pvu?1000u:250u)) return;   /* høyst 4 nye forhåndsvisninger i sekundet */
    if(D->pv){ pvbort(); D->pvt=now()-(D->pvu?1000u:250u); return; }   /* plass1 (Rancor 22.54): lag den nye først når den gamle er borte, ellers lander den oppå den gamles kollisjon */
    D->pvt=now(); D->pvk=D->pc*100+D->pk; D->pvh=D->ph; D->pvr=D->pr; D->pvx=x; D->pvy=y;
    pvklasse(D->pk,kl); if(!kl[0]) return;
    z=0; if(D->ph&&x>=1&&y>=1&&x<F(s,0x25c)-1&&y<F(s,0x260)-1) z=(float)((long double(TC*)(char*,int,int))TERRH)(s,(int)x,(int)y)+D->ph;
    o=((char*(TC*)(char*,const char*,float,float,float,int,int,int,int))LAG)(s,kl,x,y,z,D->pr,1,-1,1);
    if(o){ I(o,4)++; D->pv=o; D->pvu=(((int(TC*)(char*))I(P(o,0),0xc))(o)&0x112)==0x112; } }
/* Faste plasseringer (Rancor 23.29: «kan du bake inn» Pier 2, Stand meet big, Table2): skip.ini [fast] antall, og per post
   «ID,KLASSE,x,y,z,retning,opphavx,opphavy» (sektorens egne koordinater, retning i 1/256 omdreining, z 0 = bakken). Når helten kommer inn i en
   sektor med det opphavet (og terrenget er lastet), lages hver post én gang per lagring med 0x59b250, som Shipwright; heltens egenskap
   PLF_<ID> = 1 hindrer at den lages igjen (følger lagringen). RC_SHIP_VENDOR får butikk. */
static const char PF0[] T4D="fast"; static const char PF1[] T4D="PLF_"; static const char PF2[] T4D="RC_SHIP_VENDOR"; static const char PF3[] T4D="1";
T4 static int tallen(const char **p){ int v=0,neg=0; const char *q=*p; while(*q==' ') q++; if(*q=='-'){ neg=1; q++; } while(*q>='0'&&*q<='9') v=v*10+(*q++-'0'); while(*q&&*q!=',') q++; if(*q==',') q++; *p=q; return neg?-v:v; }
T4 static void plfast(void){ char *h=hero(),*s=h?P(h,0x24):0,b[96],sek[8],n[4],id[24],kl[40],at[32],t[16],*o; const char *p; int g,gi,k,ant,i,x,y,z,r,ox,oy,za; float zab;
    if(!s||s==D->pfsek||!P(s,0x90)) return;
    D->pfsek=s; plfjern(h,s); g=k32(PM2); gi=k32(PM8); if(!g||!gi) return;
    ant=ini(gi,PF0,PM3,0); if(ant>99) ant=99;
    for(k=1;k<=ant;k++){
        tall(n,k); b[0]=0; ((int(SC*)(const char*,const char*,const char*,char*,int,const char*))g)(PF0,n,PM9,b,96,(const char*)S_INI); b[95]=0;
        p=b; for(i=0;*p&&*p!=','&&i<15;i++) id[i]=*p++; id[i]=0; while(*p&&*p!=',') p++; if(*p==',') p++;
        for(i=0;*p&&*p!=','&&i<39;i++) kl[i]=*p++; kl[i]=0; while(*p&&*p!=',') p++; if(*p==',') p++;
        if(!id[0]||!kl[0]) continue;
        x=tallen(&p); y=tallen(&p); za=fjzref(&p,s,&zab); z=za?0:tallen(&p); r=tallen(&p); ox=tallen(&p); oy=tallen(&p);
        if(I(s,0x310)!=ox||I(s,0x314)!=oy) continue;
        i=leggtil(at,0,PF1); leggtil(at,i,id);
        if(hent(h,at,t)) continue;
        { float zz=0;   /* 30.12 (bakeverktøyet): z er høyde over bakken (0 = bakken, som plasseringsmodusens 9/3), ikke absolutt */
          if(za) zz=zab; else if(z&&x>=1&&y>=1&&x<F(s,0x25c)-1&&y<F(s,0x260)-1) zz=(float)((long double(TC*)(char*,int,int))TERRH)(s,x,y)+z;
          o=((char*(TC*)(char*,const char*,float,float,float,int,int,int,int))LAG)(s,kl,(float)x,(float)y,zz,r&255,1,-1,1); }
        flogg(32,o?1:0,(float)x,(float)y,(float)k);
        if(!o) continue;
        c_vend(o);
        /* kiste (Rancor 00.01: «legg lead-shot i kista»): 9. felt «KLASSE:antall;KLASSE:antall». Lagt i med spillets egen kjerne bak
           konsollkommandoen ec.AddObjectToContainer (0x7434c0 «%s %d %d» -> 0x8b6a70(beholder, klasse, plass, antall), stdcall; beholderen må ha
           typebitene 0x410412, ellers gjør den ingenting). */
        while(*p){ char it[40]; int j=0,nn; while(*p&&*p!=':'&&*p!=';'&&j<39) it[j++]=*p++; it[j]=0; nn=1;
            if(*p==':'){ p++; nn=0; while(*p>='0'&&*p<='9') nn=nn*10+(*p++-'0'); }
            while(*p&&*p!=';') p++; if(*p==';') p++;
            if(it[0]&&nn>0){ ((void(SC*)(char*,const char*,int,int))0x8b6a70)(o,it,-1,nn);   /* tom1 (Rancor 00.26: ingen Lead Shot): 3. argument er plassen (-1 = hvor som helst, som 0x64d7dd), 4. er antallet (0x540f80 [esp+0xf4]) */ flogg(33,nn,(float)k,0,0); } }
        sett(h,at,PF3); } }
/* Handlere fra skip.ini (30.12, Rancor: «vanlige butikktypene ... og en ny type som er firearm dealer»): [butikker] antall, og [butikkN] med
   klasse, type (spillets butikktype; 51 = våpenhandler, SP_RC_GUN_* i ZZ_Placement_1.wd), antall og varer «KLASSE:antall». Som c_vend:
   0x8af360(unit, type, 1, 1) (ec.CreateUnitShop), 0x8b5bf0(unit, vare, 0, antall) (ec.AddObjectToShop), 0x53f940(butikk, 1) (pris og antall
   etter pristypen), 0x8af530(unit, 1) (ec.EnableShop) og 0x8b26e0(unit, 0) (samtaleenhet). Kalles for alt som lages (Create, plassering, [fast]). */
static const char BU0[] T4D="butikker"; static const char BU1[] T4D="klasse"; static const char BU2[] T4D="type"; static const char BU3[] T4D="butikk";
T4 void vend2(char *o){ int g=k32(PM2),gi=k32(PM8),ant,k,i,j,nn,typ,id; char sek[12],kl[48],n[4],b[64];
    if(!o||!g||!gi||P(o,0x198)) return;
    ant=ini(gi,BU0,PM3,0); if(ant>40) ant=40;
    for(k=1;k<=ant;k++){
        i=leggtil(sek,0,BU3); tall(sek+i,k);
        ((int(SC*)(const char*,const char*,const char*,char*,int,const char*))g)(sek,BU1,PM9,kl,48,(const char*)S_INI); kl[47]=0;
        if(!kl[0]) continue; id=((int(*)(const char*))LOOKUP)(kl); if(id<=0||I(o,0xc)!=id) continue;
        typ=ini(gi,sek,BU2,0); nn=ini(gi,sek,PM3,0); if(nn>99) nn=99;
        ((void(SC*)(char*,int,int,int))0x8af360)(o,typ,1,1);
        if(!P(o,0x198)) return;
        for(i=1;i<=nn;i++){ int c=1; tall(n,i); ((int(SC*)(const char*,const char*,const char*,char*,int,const char*))g)(sek,n,PM9,b,64,(const char*)S_INI); b[63]=0;
            for(j=0;b[j]&&b[j]!=':';j++); if(b[j]==':'){ const char *q=b+j+1; b[j]=0; c=0; while(*q>='0'&&*q<='9') c=c*10+(*q++-'0'); }
            if(b[0]&&c>0) ((void(SC*)(char*,const char*,int,int))0x8b5bf0)(o,b,0,c); }
        ((void(__attribute__((thiscall))*)(char*,int))0x53f940)(P(o,0x198),1);
        ((void(SC*)(char*,int))0x8af530)(o,1);
        ((void(SC*)(char*,int))0x8b26e0)(o,0);
        flogg(34,typ,(float)k,(float)nn,0);
        return; } }
T3 void kul_init(void); static const char HV1[] T3D="RC_CANNONBALL";
T3 void c_hudv(int *L){ char *h=hero(),*b=D->my.boat; float e,e0,e1; int p;
    merk(); plasser(); pmodus(); plfast();
    if(!h||!b||P(h,0x140)!=b||!D->hpaa) return;
    /* 22 (Rancor 23:33: «health bar viser ikke helsen til skipet fortsatt. Jeg tror vi stryker det»): helsekula viser alltid heltens helse igjen.
       Skaden på skipet ses på skadelagene (brann, røyk, hull). Hestestolpen = kanonvinkelen beholdes. */
    e0=GF(KEMIN); e1=GF(KEMAX); e=GF(G_ELEV);
    if(e1>e0){ p=(int)(100*(e-e0)/(e1-e0)+0.5f); if(p<1) p=1; if(p>100) p=100; L[6]=100; L[15]=p; }
    /* 25b (Rancor 13:32: «vanskelig å teste uten å se hvor mange som er i magasinet»): ved roret viser den neste kula (HUD-element +0x2d8,
       verdiene L[3] = maks og L[12] = nå, ANTATT mana-kula) magasinet: full = per_pakke kuler, tom = ingen kuler lastet. skip.ini [kanonkuler] hud=0 slår av. */
    if(((int(*)(const char*))LOOKUP)(HV1)>0){ kul_init(); if(D->kpaa&&D->khud&&D->kpakke>0){ L[3]=D->kpakke; L[12]=D->kb; } } }
__asm__(".section .t3,\"ax\",@progbits\n.globl hudstub\nhudstub:\n pushal\n lea 0x20(%esp),%eax\n push %eax\n call c_hudv\n add $4,%esp\n popal\n mov 0xc(%esp),%ecx\n test %ecx,%ecx\n jmp 0x80cef1\n.text\n");
/* Runde 21 (Rancor 27.12: «kan vi få skuta til å synke når den har lav helse»; skipsverft kommer senere): når ditt skip har helse <= skip.ini [skiphelse] synk_ved
   (standard 0) synker det som fiendene: helten tas fra roret med spillerens egen avstigning 0x52c7c0, eksplosjoner de første 6 s, ned 330 og krengning,
   og skipet fjernes etter [fiendeskip] fjern_sunket s. Gir 1 når skipet er sunket/synker (resten av oppdateringen hoppes over). */
void tvangav(void);
__asm__(".section .t3,\"ax\",@progbits\n.globl tvangav\ntvangav:\n push %esi\n mov %ecx,%esi\n mov 0x24(%esi),%eax\n jmp 0x52c7c6\n.text\n");
T3 static int senkeget(char *b,u32 T){ En *e=&D->my; char *a=P(b,0x178),*h=hero(),*s=P(b,0x24); float E[16],c[3],cx,cy,kr; int kin,ned;
    if(!e->dead){ if(!D->c_senkpaa||e->hp>D->c_senk||!e->boat) return 0; e->dead=1; e->tdead=T; e->z0=F(b,0x60); e->hp=0; lagre(e); mannbort(); D->nmann=0; }   /* 22: mannskapet fjernes når skipet ødelegges */
    /* 21b (Rancor 23:19: «skipet sank ikke … prøvde ta kontroll på nytt så crasha spillet»): parkeringa (0x7abd38 / 0xf10000) frøs skipet uten fører,
       så farten nedover ble borte. Skipet tines nå hver frame mens det synker (0x7079c0(båt, 0), samme som spillet gjør), og blir IKKE fjernet
       (krasjlogg: kall til NULL fra båtkoden 0x7abdc8 etter at ditt skip var fjernet). Et sunket skip kan ikke styres: helten tas av med en gang. */
    /* 29b (Rancor 21:19: «hvis skipet blir ødelagt kan man ikke gå fra roret»): 0x52c7c0 går via kant-sperra 0xf10100 (skip2), som nekter avstigning
       uten land i nærheten – også når skipet synker. Sunket skip: tvangav går forbi sperra rett inn i spillets egen avstigning (0x52c7c6). */
    if(h&&P(h,0x140)==b) ((void(TC*)(char*))tvangav)(h);
    if(!a) return 1;
    getpose(a,E); cx=fwdx(E); cy=fwdy(E);
    if(E[11]<=e->z0-330||T-e->tdead>60000){                            /* på bunnen: parkeringa får fryse det der */
        /* 29f: fjerning av ditt sunkne skip (29e) er tatt bort – det krasjet i spillet (0x7abdca, samme som i 21b) rett etter fjerningen.
           Skipet blir liggende på bunnen. */
        return 1; }
    ((void(TC*)(char*,int))0x7079c0)(b,0);
    if(T-e->tdead<6000&&T-e->tfx>700&&s){ e->tfx=T; lok(E,rnd()*35,125+rnd()*140,10,c); fx(G(G_FX3),s,c[0],c[1],c[2]); }
    kin=kinem(a);
    if(!kin){ ned=E[11]>e->z0-330; kr=T-e->tdead<9000?0.07f:0;
        setv(a,0xe0,0,0,ned?-(4+clamp((T-e->tdead)*0.003f,0,24)):0); setv(a,0xe4,cx*kr,cy*kr,0); }
    return 1; }
/* Runde 23 (Rancor 27.12: «gjør det umulig å gå fra roret når man er i skipskamp»). Spillerens avstigning (kommando 0x1b: 0x52e2c5 call 0x52c7c0)
   går nå via avstub -> c_avstig(helten). Kamp = et levende fiendeskip som har deg som mål (tilstand 1, 2 eller 4; 3 = flykter teller ikke), eller treff på
   skipet ditt de siste [kamp] ro_sekunder (8). Da skjer ingenting, bortsett fra klikket dry.wav (som kant-sperra). Tvungen avstigning (synking) kaller 0x52c7c0 direkte. */
static const char KW1[] T3D="winmm.dll"; static const char KW2[] T3D="PlaySoundA"; static const char KW3[] T3D="RCMusket\\dry.wav";
T3 static int ikamp(void){ int i; if(D->tkamp&&now()-D->tkamp<(u32)D->c_kro*1000) return 1;
    for(i=0;i<NE;i++){ En *e=&D->e[i]; if(e->boat&&!e->dead&&(I(e->boat,8)&1)&&e->state&&e->state!=3) return 1; }
    return 0; }
T3 void c_avstig(char *h){
    if(D->c_ksperr&&h&&P(h,0x140)==D->my.boat&&D->my.boat&&!D->my.dead&&ikamp()){
        int m=((int(SC*)(const char*))G(GMH))(KW1),p=m?((int(SC*)(int,const char*))G(GPA))(m,KW2):0; D->nsperr++;
        if(p) ((int(SC*)(const char*,int,int))p)(KW3,0,0x20001);
        return; }
    ((void(TC*)(char*))0x52c7c0)(h); }
__asm__(".section .t3,\"ax\",@progbits\n.globl avstub\navstub:\n push %ecx\n call c_avstig\n add $4,%esp\n ret\n.text\n");
/* Vendor steg 1 (Rancor 28.12: «ny type vendor som kan selge crew, kanonkuler etc.», «holder med create enn så lenge», engelske navn).
   Create-kommandoen (0x8f6d10) lager objektet med 0x59b250 og returnerer det. Kroken 0x8f6d54 (call 0x59b250; ret 0x1c) -> vendstub -> c_vend(obj).
   Er objektet en RC_SHIP_VENDOR uten butikk (unit+0x198 == 0), får den en: 0x8af360(unit,1,1,1) (som ec.CreateUnitShop med standardtallene),
   0x8b5bf0(unit, navn, 0, antall) for hver vare (som ec.AddObjectToShop), og 0x8af530(unit,1) (som ec.EnableShop 1).
   Antall fra skip.ini [handel] kanonkuler (300) og mannskap (20). */
void vend2(char *o);
static const char VN0[] T3D="RC_SHIP_VENDOR"; static const char VN1[] T3D="RC_CANNONBALL"; static const char VN2[] T3D="RC_CREW";
static const char VS0[] T3D="handel"; static const char VLF[] T3D="RCMusket\\vendor.bin"; static const char VBT[] T3D="butikktype"; static const char VS1[] T3D="kanonkuler"; static const char VS2[] T3D="mannskap";
T3 void c_vend(char *o){ int id,h,kk;
    if(!o) return;
    id=((int(*)(const char*))LOOKUP)(VN0); if(id<=0||I(o,0xc)!=id){ vend2(o); return; }
    if(P(o,0x198)) return;
    h=((int(SC*)(const char*))G(GMH))((const char*)S_K32); kk=h?((int(SC*)(int,const char*))G(GPA))(h,(const char*)S_GPPI):0;
    /* 24g (Rancor 01:18: «samme class, ulike item tables»): butikktype 50 = SP_RC_SHIP_* i ZZ_RCVendor_1.wd (kanonkuler pristype 91, mannskap 92).
       Varene fylles av spillet selv ut fra varetabellen (0x5419b0 -> 0x53f940); ingen AddObjectToShop lenger. */
    /* 24k (Rancor 12:28: «lage en vanlig trader og bestemme varene»): butikktypen fra skip.ini [handel] butikktype (50 = vår SP_RC_SHIP_*); spillets egne typer (f.eks. 0, 4, 6, 23) for å teste handleren med vanlige varer. */
    ((void(SC*)(char*,int,int,int))0x8af360)(o,ini(kk,VS0,VBT,50),1,1);
    D->vl.m=0x444e4556; D->vl.laget++; D->vl.butikk=P(o,0x198)?1:0; D->vl.v0=D->vl.v1=D->vl.v2=-1;
    if(!P(o,0x198)){ stegfil(&D->vl,1,VLF,sizeof(D->vl)); return; }
    D->vl.v0=I(P(o,0x198),8);
    /* 24h (Rancor 01:46: «nå hadde han items, men bare attribute crystals»): butikktypen gir pris/antall per pristype (0x53f940 slår opp hver vare
       i +0x28-lista i typens tabell), men varene må fortsatt legges inn. Krystallene er PRICETYPE1 (pristype 37). */
    ((void(SC*)(char*,const char*,int,int))0x8b5bf0)(o,VN1,0,ini(kk,VS0,VS1,300));
    ((void(SC*)(char*,const char*,int,int))0x8b5bf0)(o,VN2,0,ini(kk,VS0,VS2,20));
    /* 24i (Rancor 12:10: «selger fortsatt bare krystaller»; logg: type 50 funnet, 2 varer i lista): pris/antall settes av 0x53f940 da butikken ble laget,
       før varene var lagt inn. Som når en butikk lastes fra lagring (0x540f6d: push 1; mov ecx,shop; call 0x53f940): kjør den igjen med 1. */
    ((void(__attribute__((thiscall))*)(char*,int))0x53f940)(P(o,0x198),1);
    D->vl.v1=(int)P(P(o,0x198),0x54); D->vl.v2=I(P(o,0x198),0x2c); D->vl.nett=G(0xddc6f4)?1+(G(0xdd4aa8)?2:0)+(I((char*)G(0xddc6f4),0xbc)?4:0):0;
    ((void(SC*)(char*,int))0x8af530)(o,1);
    /* 24b (Rancor 00:20: «ship vendor kan ikke samhandles med»): som byens handelsmenn (0x6069a0) merkes han som samtaleenhet, verdi 0 (ec.SetIsDialogUnit -> 0x8b26e0 -> unit+0x360) */
    ((void(SC*)(char*,int))0x8b26e0)(o,0);
    D->nvend++; stegfil(&D->vl,1,VLF,sizeof(D->vl)); }
__asm__(".section .t3,\"ax\",@progbits\n.globl vendstub\nvendstub:\n call 0x59b250\n push %eax\n push %eax\n call c_vend\n add $4,%esp\n pop %eax\n ret $0x1c\n.text\n");
/* 24c (Rancor 00:28: «ikonet dukker opp, men ingenting skjedde da jeg trykket på det»). Samtale med en samtaleenhet (0x62e9..): spillet kaller
   unit+0x3f4 (samtaleobjektet quest-systemet gir NPC-er) ->vt+0x54(helten). Handleren har ikke det. Kroken 0x62ea84 -> talestub -> c_tale(unit):
   er det en RC_SHIP_VENDOR med butikk, åpnes handelsvinduet slik ec.OpenHeroDialog gjør med valgt enhet (0x747ec6: 0x85fa50([spiller+4], 0, unit)
   -> 0x428640(idx)+0x24 ->vt+0x260(unit,1,1,0)), og samtalen regnes som utført (retur 1). Ellers som før. */
T3 int c_tale(char *u,char *h,u32 ra){ int id,idx; char *pl;
    if(!u) return 0;
    /* 30.12 (Rancor: «plassert noen shopkeepers, får ikke interacted»): alle handlere vi har gitt butikk (unit+0x198) og som ikke har spillets eget
       samtaleobjekt (unit+0x3f4, quest-systemets NPC-er), åpnes på samme måte som Shipwright. Det valgte målet sjekkes først, så space-trykket
       ikke brukes opp av en annen handler i nærheten (markørsjekken kalles for alle enheter nær helten). */
    if(!P(u,0x198)) return 0;
    id=((int(*)(const char*))LOOKUP)(VN0); if((id<=0||I(u,0xc)!=id)&&P(u,0x3f4)) return 0;
    if(P((char*)0xddbf90,0)!=u) return 0;
    D->vl.ra=ra; D->vl.n++;
    /* 24d (Rancor 00:40: «trade vinduet popper opp umiddelbart, umulig å lukke»): 0x62e980 kalles også for markøren hver gang (0x657405).
       Bare spillerens trykk (retur til 0x64dead eller 0x64df91, nettversjonen) med helten som den som snakker åpner vinduet, høyst én gang per 2 s. */
    /* 24f (Rancor 01:27: samhandling er space): spillets eget trykk når aldri hit for handleren, men markørsjekken (0x657405/0x6574e8) gjør det hele tiden
       mens han er i siktet og innen rekkevidde. Vinduet åpnes når space går fra sluppet til trykket (én gang per trykk), helten er den som ser på ham, høyst hvert 1. s. */
    { int ned=(((short(SC*)(int))G(GAKS))(0x20)&0x8000)!=0, ny=ned&&!D->vl.sp; D->vl.sp=ned;
      if(!ny||h!=hero()||now()-D->vl.t<1000) return 0; }
    /* 29.12 (Rancor: «shoppen kan åpnes med space selvom man ikke står fremfor han og ser interact ikonet ... må ha en bool som sier at interact shown, can open shop»):
       markørsjekken (0x4f6b2f/0x4f6bff/0x4f6d26 -> 0x4f1230 -> 0x6572d0 -> hit) går gjennom alle enheter nær helten. Den valgte, den som har interact-ikonet,
       legger spillet i [0xddbf90] (0x4f788e, fra kandidatlista 0xd71d44 +8) med handlingen i [0xddbe90]. Bare når den er denne handleren åpnes butikken. */
    D->vl.mal=(u32)P((char*)0xddbf90,0); D->vl.akt=(u32)G(0xddbe90);
    idx=G(0xd6d42c); if(idx<0||idx>=G(0xd6da34)) return 0;
    pl=P((char*)G(0xd6da30),4*idx); if(!pl||!P(pl,4)) return 0;
    D->vl.t=now(); D->vl.vare=I(P(u,0x198),8);
    ((void(SC*)(char*,int,char*))0x85fa50)(P(pl,4),0,u);
    D->ntale++; D->vl.ntale=D->ntale; stegfil(&D->vl,1,VLF,sizeof(D->vl)); return 1; }
__asm__(".section .t3,\"ax\",@progbits\n.globl talestub\ntalestub:\n pushal\n pushl 40(%esp)\n push %edi\n push %esi\n call c_tale\n add $12,%esp\n mov %eax,28(%esp)\n popal\n test %eax,%eax\n jnz 1f\n mov 0x3f4(%esi),%ecx\n jmp 0x62ea8a\n1:\n jmp 0x62ea9a\n.text\n");
/* 25 (Rancor 12:59: «kan dette funka med faktisk kuler på skipet» – «ja»): hver bredside (én side) bruker 3 kanonkuler. Kulene kjøpes i pakker
   RC_CANNONBALL («Cannonballs (x100)»). skudd (spillerens bredside, make_fiende17.py) kaller FKULE -> c_kuler(side) før salven startes.
   Magasinet D->kb fylles med 100 ved å ta én pakke fra heltens inventar: hero->0x6481b0(id, -1, 1) (som ec.RemoveObjectFromInventory, 0x8b4aff).
   Inventaret: [h+0xa2c] lista, [h+0xa30] antall, steg 0x2c, id +4, antall word +0x18 ^ 0x6a39 (0x631d90, 0x6481f5). Tomt -> ingen salve, tørt klikk.
   skip.ini [kanonkuler] paa=1 (0 = uten kuler, som før), per_side=3, per_pakke=100. Magasinet lagres ikke i lagringen (ANTATT: høyst 99 kuler tapt). Finnes ikke klassen RC_CANNONBALL (vendor-pakka mangler), er kanonene gratis. */
static const char KU0[] T3D="kanonkuler"; static const char KU1[] T3D="paa"; static const char KU2[] T3D="per_side"; static const char KU3[] T3D="per_pakke";
T3 int pakker(char *h,int id){ int i,n=0,c; char *l=P(h,0xa2c);
    if(!l) return 0;
    for(i=0;i<I(h,0xa30);i++) if(I(l+i*0x2c,4)==id){ c=(short)((*(unsigned short*)(l+i*0x2c+0x18))^0x6a39); if(c>0) n+=c; }
    return n; }
static const char KU4[] T3D="hud";
T3 void kul_init(void){ if(!D->kinit){ int hh=((int(SC*)(const char*))G(GMH))((const char*)S_K32),kk=hh?((int(SC*)(int,const char*))G(GPA))(hh,(const char*)S_GPPI):0;
        D->kpaa=ini(kk,KU0,KU1,1); D->kside=ini(kk,KU0,KU2,3); D->kpakke=ini(kk,KU0,KU3,100); D->khud=ini(kk,KU0,KU4,1); D->kinit=1; } }
static const char MK0[] T3D="RC_CREW";
T3 int c_kuler(int side){ char *h=hero(); int id,m,p;
    (void)side;
    if(D->nmann==1&&((int(*)(const char*))LOOKUP)(MK0)>0){ m=((int(SC*)(const char*))G(GMH))(KW1); p=m?((int(SC*)(int,const char*))G(GPA))(m,KW2):0; if(p) ((int(SC*)(const char*,int,int))p)(KW3,0,0x20001); return 0; }   /* 29: uten mannskap ingen salve */
    id=((int(*)(const char*))LOOKUP)(VN1); if(id<=0) return 1;          /* uten vendor-pakka (ingen RC_CANNONBALL): kanonene som før */
    kul_init();
    if(!D->kpaa) return 1;
    if(D->kb<D->kside&&h){
        if(pakker(h,id)>0){ ((int(__attribute__((thiscall))*)(char*,int,int,int))0x6481b0)(h,id,-1,1); D->kb+=D->kpakke; D->kpk++; } }
    if(D->kb<D->kside){ m=((int(SC*)(const char*))G(GMH))(KW1); p=m?((int(SC*)(int,const char*))G(GPA))(m,KW2):0; D->ktom++;
        if(p) ((int(SC*)(const char*,int,int))p)(KW3,0,0x20001);
        return 0; }
    D->kb-=D->kside; D->kskudd++; return 1; }
/* 29 (Rancor 20:42: «vi går med dine forslag»): crew-kontrakter. Skipet starter uten mannskap ([mannskap] start=0). Ved roret tas én
   «Crew Contract (x5)» (RC_CREW) fra inventaret når det er plass til 5 til (maks 12), og gir 5 mann. Antallet lagres på skipet (RC_SKIP_MANN,
   som før) og følger lagringen. Uten mannskap: ingen salve (c_kuler). Treff på ditt skip: 30 % sjanse for at én mann dør. */
T2 void mannlagre(char *b,int n){ char t[4]; if(n<0) n=0; if(n>99) n=99; D->nmann=n+1; t[0]='0'+n/10; t[1]='0'+n%10; t[2]=0; if(b) sett(b,"RC_SKIP_MANN",n<10?t+1:t); }
T2 void kontrakt(char *b){ char *h=hero(); int id,n; u32 T=now();
    if(!D->nmann||!h||T-D->tkontr<1000) return; D->tkontr=T;
    n=D->nmann-1; if(D->c_kontr<=0||n+D->c_kontr>D->c_mmaks) return;
    id=((int(*)(const char*))LOOKUP)(MK0); if(id<=0||pakker(h,id)<=0) return;
    ((int(__attribute__((thiscall))*)(char*,int,int,int))0x6481b0)(h,id,-1,1); D->nkontr++; mannlagre(b,n+D->c_kontr); }
/* sunket fiende: borte fra spillet f_fjern sekunder etter at den gikk ned */
T2 static void fjern(En *e){ char *b=e->boat; I(b,4)++; slippe(e); flogg(7,0,0,0,0); fobj_bort(b); rel(b); }

void c_ai(char *pb){
    u32 T=now(); float dt=(T-D->tprev)*0.001f; int i; char *pa,*ps; float pv_[4],*pv;
    static const float cand[13]={0,20,-20,40,-40,60,-60,85,-85,115,-115,150,180};
    D->tprev=T; if(dt>0.1f) dt=0.1f; if(dt<0) dt=0;
    G(G_EIER)=(int)hero();
    pa=P(pb,0x178); ps=P(pb,0x24); if(!pa||!ps) return;
    if(!D->aflykt&&paa(4)) lyd(pb,pa,T); D->bvol=0;
    getpose(pa,D->pp); pv=getv(pa,0xe8,pv_); pv_[0]=pv[0]; pv_[1]=pv[1];
    if(!D->aflykt){ stoet(pb,pa,ps,pv_,T,dt); nabofiende(pb,ps,T); }   /* 29c: uten deg ved roret verken støt, lyd eller nye fiender */
    for(i=0;i<NE;i++) if(D->e[i].boat) break;
    if(i==NE) return;
    /* flytehøyden: glidende snitt av spillerskipets egen høyde (spillet løfter bare skip nær helten) */
    /* 29d (Rancor 21:35: «de prøver og flee, men de synker også til bunn»): høyden følger ditt skip – ikke når du er av roret eller det synker */
    if(!D->aflykt&&!D->my.dead){
    if(!D->zinit||fabs_(D->pp[11]-D->zref)>60){ D->zinit=1; D->zref=D->pp[11]; }
    D->zref+=(D->pp[11]-D->zref)*clamp(dt*0.4f,0,1); }
    for(i=0;i<NE;i++){
        En *e=&D->e[i]; char *b=e->boat,*a,*s; float *E=D->ep,c[3],pw[3],pc[3],dx,dy,d=99999,brg=0,h,fl,cx,cy,vmax,want,spd,tur,er,arc,off,lx,ly,zmin; int have,j,kin,full;
        if(!b) continue;
        if(!(I(b,8)&1)){ slippe(e); continue; }
        a=actor(b); s=P(b,0x24); if(!a||!s) continue;
        getpose(a,E); kin=kinem(a);
        
        cx=fwdx(E); cy=fwdy(E); fl=fsq(cx*cx+cy*cy); if(fl<0.05f) continue; cx/=fl; cy/=fl;
        if(T-e->tved>1000){ e->tved=T; if(!e->dead) vedlike(e,b,e->hp/D->c_hp); else if(E[11]>e->z0-70) vedlike(e,b,0); else { for(j=0;j<4;j++) los(&e->fxb[j]); los(&e->fxr); } }
        if(e->fxb[0]){ float q[3]; lok(D->pp,0,125,-15,pw); lok(E,0,125,0,c); if(conv(s,ps,c,q)){ float x=q[0]-pw[0],y=q[1]-pw[1],dd=fsq(x*x+y*y),vv=clamp(1-dd/1500,0,1); vv*=vv*1.1f;
            if(vv>D->bvol){ D->bvol=vv; D->bpan=clamp((D->pp[0]*x+D->pp[3]*y)/(dd+1),-0.7f,0.7f); } } }
        if(e->dead){                                    /* synker: ned 330 enheter mens det krenger */
            if(T-e->tdead>(u32)D->f_fjern*1000){ fjern(e); continue; }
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
        /* 29e (Rancor 21:41: «blir fleed ships slettet … når de er x antall unna»): et skip som har flyktet, fjernes fra spillet når det er utenfor
           rekkevidde (3000, eller ikke i samme/nabosektor) */
        if(e->fly&&!have){ flogg(10,i,0,0,0); fjern(e); continue; }
        /* --- valg av oppførsel, RCs rekkefølge: flykte, jage, sirkle; ellers patrulje --- */
        vmax=D->c_fart;
        /* 29c (Rancor 21:27: «fiendeskip stopper med engang helten mister roret … kan vi få de til å flee?»): er ditt skip sunket, eller er du
           ikke ved roret (c_ai kjøres da fra c_tick med aflykt), flykter de: bort fra skipet ditt i 3/4 fart, og skyter ikke. Utenfor 3000: patrulje som før. */
        if(have&&(D->aflykt||D->my.dead)){ e->state=3; want=brg+PI; spd=vmax*0.75f; e->fly=1; }
        else if(!have){ e->state=0; want=h; spd=vmax*0.4f; }
        else if(e->hp<=D->c_hp*0.3f){ e->state=3; want=brg+PI; spd=vmax*0.75f; e->fly=1; }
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
        if(T-e->tlog>2000){ e->tlog=T; GF(G_TZ)=(have?d:9999)+10000*e->state; post(0x56414e46,b,0); }
        /* --- skyting: egen oppførsel ved siden av styringen --- */
        if(!have||D->aflykt||D->my.dead) { e->rem=0; continue; }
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
    for(i=0;i<3;i++,k+=6) if(l[0]>=k[0]&&l[0]<=k[1]&&l[1]>=k[2]&&l[1]<=k[3]&&l[2]>=k[4]&&l[2]<=k[5]){ D->l[0]=l[0]; D->l[1]=l[1]; D->l[2]=l[2]; return i+1; }
    return 0;
}
static float avst(char *m){                             /* fra heltens skip til kula, for lydstyrken */
    char *h=hero(),*b=h?P(h,0x140):0; float p[3]; if(!b||!conv(P(m,0x24),P(b,0x24),&F(m,0x58),p)) return 3000;
    p[0]-=F(b,0x58); p[1]-=F(b,0x5c); return fsq(p[0]*p[0]+p[1]*p[1]); }
static void slutt(char *m){ char *s=P(m,0x24); fx(D->idtreff>0?D->idtreff:G(G_FX3),s,F(m,0x58),F(m,0x5c),F(m,0x60)); I(m,0x1d0)=I(m,0x1d4)+1; }

static void sone(En *e){ int z=(D->l[1]>174?0:D->l[1]>82?2:4)+(D->l[0]>0?1:0); if(e->niva[z]<3) e->niva[z]++;
    if(!e->fxb[0]){ e->bx=clamp(D->l[0],-24,24); e->by=clamp(D->l[1],-10,250); } }
/* vakta spør for hver kule hver frame: 1 = truffet et skip */
int c_hit(char *m,int slot){
    char *h=hero(),*b,*a; int i,bk;
    if(D->sown[slot]==m){                               /* fiendens kule mot heltens skip */
        if(!h||!(b=P(h,0x140))||!(a=P(b,0x178))||!(bk=iboks(a,P(b,0x24),P(m,0x24),m))) return 0;
        /* runde 20 (Rancor 27.12: «helsen til spilleren kan aldri bli 0. Drep helten når helsen er 0 selv om man seiler»): før stoppet helsa på 1.
           Når treffet tar resten, kalles spillets egen død 0x513000 (thiscall: skade = resten av helsa med 0x5357f0, så vt+0x110; samme vei som 0x51a0d1). */
        i=I(h,0x1c4)-(I(h,0x1c8)*D->c_skade+99)/100;
        if(I(h,0x1c4)>0){ if(i<=0) ((void(TC*)(char*))0x513000)(h); else ((void(TC*)(char*,int))SETHP)(h,i); }
        if(D->my.boat==b&&D->my.hp>0){ if(D->nmann>1&&rnd()<-0.4f) mannlagre(b,D->nmann-2);   /* 29: 30 % (rnd i [-1,1)) – én mann dør */
            D->my.hp-=D->c_treff; if(D->my.hp<0) D->my.hp=0; if(bk==1) sone(&D->my); D->my.tved=0; lagre(&D->my); }
        D->tkamp=now(); GF(G_TZ)=D->my.hp; post(0x52545046,m,slot); c_spill(13,1.0f,D->l[0]*0.01f,1); slutt(m); D->sown[slot]=0; return 1;
    }
    for(i=0;i<NE;i++){ En *e=&D->e[i];
        if(!e->boat||e->dead||!(I(e->boat,8)&1)||!(a=actor(e->boat))) continue;
        if(!(bk=iboks(a,P(e->boat,0x24),P(m,0x24),m))) continue;
        e->hp-=D->c_dmg; GF(G_TZ)=e->hp; post(0x46525446,m,slot); slutt(m);
        { float vv=clamp(1-avst(m)/1800,0.1f,1); c_spill(13,vv,0,1); if(e->hp<=0) c_spill(14,vv,0,1);
          if(bk==1) sone(e);
          e->tved=0; lagre(e); }
        if(e->hp<=0){ e->dead=1; e->rem=0; e->tdead=now(); e->z0=D->hp_[11]; { char *q=fest(D->iddod,e->boat,0,125,0); if(q) rel(q); } post(0x4b4e4553,m,slot); }
        return 1;
    }
    return 0;
}
/* spillerens skudd: MAT-posisjonen (i båtens sektor) flyttes til riktig sektor; returnerer sektoren */
char *c_norm(char *b){
    float *M=(float*)MAT; int full; char *h=hero(),*s=P(b,0x24); if(!s&&h) s=P(h,0x24); if(!s) return 0;
    return D->sek=norm(s,&M[12],&M[13],&full);
}

/* Runde 14: muskettpiraten. Kroken står på spillets eget kall til skadeskriptet (0x525a88, 0x5d6670: rustning, blokkering og kroppsdel er regnet inn).
   Skriptet kjøres som før. Bare når helten er truffet av en av våre pirater OG skriptet selv ga skade, holdes skaden innenfor min-maks prosent av heltens fulle helse.
   0 skade (blokkert, udødelig) røres ikke. Siste 12 treff logges i RCMusket\\pirat.bin: treff nr., pirat, full helse, spillets skade, ny skade. */
static int erpirat(char *u,const char *navn){ int id=((int(*)(const char*))LOOKUP)(navn); return id>0&&I(u,0xc)==id; }
__attribute__((regparm(1),used)) void c_pirat(char *u,char *atk,char *def,int a,int b,int c,int *d,int *m,int *f){
    int hv,mx,lo,hi,r,*q;
    ((void(*)(char*,char*,int,int,int,int*,int*,int*))SKADE)(atk,def,a,b,c,d,m,f);
    if(!u||!def||def!=P(HERO_PTR,0)||u==def||*d<=0) return;
    hv=erpirat(u,"RC_PIRAT_MUSKETT_01")?1:erpirat(u,"RC_PIRAT_MUSKETT_02")?2:0; if(!hv) return;
    if(!D->p_init){ int h=((int(SC*)(const char*))G(GMH))((const char*)S_K32),k=h?((int(SC*)(int,const char*))G(GPA))(h,(const char*)S_GPPI):0; D->p_init=1;
        D->p_min=ini(k,"pirat","min",25); D->p_max=ini(k,"pirat","maks",40); D->p_el=ini(k,"pirat","elite",15); }
    mx=I(def,0x1c8); if(mx<=0) return;
    lo=D->p_min+(hv==2?D->p_el:0); hi=D->p_max+(hv==2?D->p_el:0); if(hi<lo) hi=lo;
    lo=mx*lo/100; hi=mx*hi/100; r=*d; r=r<lo?lo:r>hi?hi:r; if(r<1) r=1;
    q=D->pl.r[D->pl.n%12]; D->pl.m=0x54524950; D->pl.n++; q[0]=D->pl.n; q[1]=hv; q[2]=mx; q[3]=*d; q[4]=r; *d=r;
    stegfil(&D->pl,1,"RCMusket\\pirat.bin",sizeof(D->pl));
}
__asm__(".text\n.globl c_pkrok\nc_pkrok:\n movl 0x10(%ebp),%eax\n jmp c_pirat\n");      /* 0x10(%ebp) = skytteren i spillets ramme 0x525950 */
