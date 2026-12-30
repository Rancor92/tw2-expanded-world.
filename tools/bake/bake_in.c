/* ExpandedWorld_BakeIn.exe (Rancor 30.12: «et offline Windows tool som baker inn alt jeg har plassert»; bake2 30.12: fjerninger også).
   Leser RCMusket\plassering.bin (plasseringsmodusen) og RCMusket\skip.ini, viser hva som endres, spør, og skriver skip.ini (kopi først) og
   flytter plassering.bin til RCMusket_backup\bakt\ så neste kjøring bare tar nye poster. Sletter ingenting. Kjøres fra spillmappa.
   Post i plassering.bin (212 byte): 'PLAS', t, type, n, klasse[32], sektor, opphav x/y, størrelse x/y, x, y, z, retning, høyde, avstand, objekt,
   helt x/y/z, retning x/y, objektets første 24 dword (ob[3] = klasse-id). Type 1 plassert, 2 angret, 3 fjernet, 4 forsøk (brukes ikke).
   bake2: en fjerning (type 3) kjennes igjen på posisjon (innen 3 enheter, samme sektoropphav) og klasse (navn eller id), ikke bare på objektpekeren,
   som er ny hver gang spillet startes:
     1. fjerner den en plassering fra plassering.bin -> den bakes ikke inn;
     2. ellers fjerner den en post i [fast] -> posten tas ut av [fast];
     3. ellers var det noe som hørte til kartet -> ny post i [fjern] («ID,KLASSE,x,y,opphavx,opphavy», KLASSE = #id hvis navnet mangler),
        og spillet fjerner det én gang per lagring når du kommer til stedet. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef _WIN32
#include <direct.h>
#define MKDIR(p) _mkdir(p)
#define SEP "\\"
#else
#include <sys/stat.h>
#define MKDIR(p) mkdir(p,0777)
#define SEP "/"
#endif
typedef unsigned int u32;
typedef struct { u32 m,t,type,n; char kl[32]; u32 s; int ox,oy; float sx,sy,x,y,z; int rot,hoy,dist; u32 o; float hx,hy,hz,fx,fy; int ob[24]; } Plas;
typedef struct { char kl[32]; int cid,x,y,rot,hoy,ox,oy; u32 o; int aktiv,nr; } Akt;            /* plassering som kan bakes inn */
typedef struct { char id[24],kl[40],rest[200]; int x,y,ox,oy,slett,nr; } Fast;               /* post i [fast] */
typedef struct { char kl[40]; int x,y,ox,oy,aktiv,nr; } Fjern;                               /* ny post i [fjern] */
static char *les_fil(const char *p,long *n){ FILE *f=fopen(p,"rb"); char *b; if(!f) return 0; fseek(f,0,SEEK_END); *n=ftell(f); fseek(f,0,SEEK_SET); b=malloc(*n+1); if(fread(b,1,*n,f)!=(size_t)*n){ fclose(f); free(b); return 0; } b[*n]=0; fclose(f); return b; }
static int skriv_fil(const char *p,const char *b,long n){ FILE *f=fopen(p,"wb"); if(!f) return 0; if(fwrite(b,1,n,f)!=(size_t)n){ fclose(f); return 0; } fclose(f); return 1; }
static int rnd(float v){ return (int)(v<0?v-0.5f:v+0.5f); }
static int gyldig(const char *k){ int i; if(!k[0]) return 0; for(i=0;k[i];i++){ char c=k[i]; if(!((c>='A'&&c<='Z')||(c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='_'||c=='-')) return 0; } return 1; }
static int naer(int x1,int y1,float x2,float y2){ float dx=x1-x2,dy=y1-y2; return dx*dx+dy*dy<=9.0f; }
/* visningsnavn fra katalogen: «KLASSE|Navn» */
static void navn(const char *ini,const char *kl,char *ut,int max){ char nl[64]; const char *p=ini; int n=snprintf(nl,sizeof nl,"=%s|",kl);
    strncpy(ut,kl,max-1); ut[max-1]=0;
    if((p=strstr(p,nl))){ const char *q=p+n; int i=0; while(*q&&*q!='|'&&*q!='\r'&&*q!='\n'&&i<max-1) ut[i++]=*q++; ut[i]=0; } }
/* seksjon [navn]: start = første tegn etter overskriftslinja, slutt = starten av neste seksjon (eller filslutt); 0 hvis den mangler */
static char *seksjon(char *ini,const char *nm,char **slutt){ char h[32]; char *p=ini,*e; int n=snprintf(h,sizeof h,"[%s]",nm);
    while((p=strstr(p,h))){ if(p==ini||p[-1]=='\n') break; p+=n; }
    if(!p) return 0; p+=n; while(*p&&*p!='\n') p++; if(*p) p++;
    e=p; while(*e){ if(*e=='['&&(e==ini||e[-1]=='\n')) break; e++; } *slutt=e; return p; }
/* «k=verdi»-linjer i en seksjon (nøkler som bare er tall), i rekkefølge */
static int poster(char *a,char *e,char v[][256],int max){ int n=0; while(a<e&&n<max){ char *l=a,*q; while(a<e&&*a!='\n') a++; q=l;
        if(*q>='0'&&*q<='9'){ while(*q>='0'&&*q<='9') q++; if(*q=='='){ int i=0; q++; while(q<a&&*q!='\r'&&*q!='\n'&&i<255) v[n][i++]=*q++; v[n][i]=0; n++; } }
        if(a<e) a++; } return n; }
static char *felt(char *p,char *ut,int max){ int i=0; while(*p&&*p!=','&&i<max-1) ut[i++]=*p++; ut[i]=0; while(*p&&*p!=',') p++; if(*p==',') p++; return p; }
int main(int argc,char **argv){
    const char *rot=argc>1?argv[1]:"."; char pb[512],pi[512],bk[512],pa[512],ts[32],idb[16]; long nb=0,ni=0; char *bin,*ini,*fa,*fe,*ra,*re;
    static char fv[200][256],rv[200][256]; int nrec,i,j,na=0,nf=0,nrv=0,nfj=0,k=0,nny=0,nsl=0,nfn=0;
    Akt *a; Fast *f; Fjern *fj; time_t tt=time(0); struct tm *lt=localtime(&tt);
    printf("Two Worlds II Expanded World - bake inn plasseringer og fjerninger\n\n");
    snprintf(pb,sizeof pb,"%s" SEP "RCMusket" SEP "plassering.bin",rot); snprintf(pi,sizeof pi,"%s" SEP "RCMusket" SEP "skip.ini",rot);
    bin=les_fil(pb,&nb); if(!bin||nb<212){ printf("Ingenting nytt (fant ikke RCMusket\\plassering.bin).\nKjor verktoyet fra spillmappa etter at du har plassert eller fjernet ting og lukket spillet.\n"); return 0; }
    ini=les_fil(pi,&ni); if(!ini){ printf("Fant ikke RCMusket\\skip.ini. Ingenting er endret.\n"); return 1; }
    fa=seksjon(ini,"fast",&fe); if(!fa){ printf("Fant ikke [fast] i skip.ini. Ingenting er endret.\n"); return 1; }
    nf=poster(fa,fe,fv,200); f=calloc(nf+1,sizeof(Fast));
    for(i=0;i<nf;i++){ char t[16],*p=fv[i]; p=felt(p,f[i].id,24); p=felt(p,f[i].kl,40); p=felt(p,t,16); f[i].x=atoi(t); p=felt(p,t,16); f[i].y=atoi(t);
        { char z[16],r[16],ox[16],oy[16]; p=felt(p,z,16); p=felt(p,r,16); p=felt(p,ox,16); p=felt(p,oy,16); f[i].ox=atoi(ox); f[i].oy=atoi(oy); } }
    ra=seksjon(ini,"fjern",&re); if(ra) nrv=poster(ra,re,rv,200);
    if(ra&&ra<fa){ printf("[fjern] star foran [fast] i skip.ini; flytt den til slutten. Ingenting er endret.\n"); return 1; }
    nrec=(int)(nb/212); a=calloc(nrec+1,sizeof(Akt)); fj=calloc(nrec+1,sizeof(Fjern));
    for(i=0;i<nrec;i++){ Plas r; memcpy(&r,bin+i*212,212); if(r.m!=0x53414c50) continue; r.kl[31]=0;
        if(r.type==1){ Akt *q=&a[na++]; memcpy(q->kl,r.kl,32); q->cid=r.ob[3]; q->x=rnd(r.x); q->y=rnd(r.y); q->rot=r.rot&255; q->hoy=r.hoy; q->ox=r.ox; q->oy=r.oy; q->o=r.o; q->aktiv=1; }
        else if(r.type==2){ for(j=na-1;j>=0;j--) if(a[j].aktiv&&a[j].o==r.o){ a[j].aktiv=0; break; } }
        else if(r.type==3){ int navnok=gyldig(r.kl),funnet=0;
            for(j=na-1;j>=0&&!funnet;j--) if(a[j].aktiv&&(a[j].o==r.o||(a[j].ox==r.ox&&a[j].oy==r.oy&&naer(a[j].x,a[j].y,r.x,r.y)&&(navnok?!strcmp(a[j].kl,r.kl):a[j].cid==r.ob[3])))){ a[j].aktiv=0; funnet=1; }
            /* var plasseringen allerede bakt inn i [fast] (for hånd eller tidligere), må den ut der også */
            for(j=0;j<nf;j++) if(!f[j].slett&&f[j].ox==r.ox&&f[j].oy==r.oy&&naer(f[j].x,f[j].y,r.x,r.y)&&(!navnok||!strcmp(f[j].kl,r.kl))){ f[j].slett=1; funnet=1; break; }
            for(j=0;j<nfj&&!funnet;j++) if(fj[j].ox==r.ox&&fj[j].oy==r.oy&&naer(fj[j].x,fj[j].y,r.x,r.y)) funnet=1;   /* samme fjerning to ganger */
            if(!funnet){ Fjern *q=&fj[nfj++]; if(navnok) snprintf(q->kl,sizeof q->kl,"%s",r.kl); else snprintf(q->kl,sizeof q->kl,"#%d",r.ob[3]);
                q->x=rnd(r.x); q->y=rnd(r.y); q->ox=r.ox; q->oy=r.oy; q->aktiv=1; } } }
    /* plasseringer som allerede står i [fast] (samme klasse innen 2 enheter) */
    for(i=0;i<na;i++) if(a[i].aktiv) for(j=0;j<nf;j++) if(!strcmp(f[j].kl,a[i].kl)&&abs(f[j].x-a[i].x)<=2&&abs(f[j].y-a[i].y)<=2){ a[i].aktiv=0; break; }
    /* fjerninger som allerede står i [fjern] */
    for(i=0;i<nfj;i++) for(j=0;j<nrv;j++){ char id[24],kl[40],t[16],*p=rv[j]; int x,y,ox,oy; p=felt(p,id,24); p=felt(p,kl,40); p=felt(p,t,16); x=atoi(t); p=felt(p,t,16); y=atoi(t); p=felt(p,t,16); ox=atoi(t); p=felt(p,t,16); oy=atoi(t);
        if(ox==fj[i].ox&&oy==fj[i].oy&&naer(x,y,fj[i].x,fj[i].y)){ fj[i].aktiv=0; break; } }
    for(i=0;i<na;i++) if(a[i].aktiv) nny++; for(i=0;i<nf;i++) if(f[i].slett) nsl++; for(i=0;i<nfj;i++) if(fj[i].aktiv) nfn++;
    if(!nny&&!nsl&&!nfn){ printf("Ingenting a bake inn (alt er angret, fjernet eller allerede bakt inn).\n"); }
    else {
        char linje[256];
        if(nny){ printf("Legges til (lages en gang per lagring nar du kommer til stedet):\n");
            for(i=0;i<na;i++) if(a[i].aktiv){ char nv[48]; navn(ini,a[i].kl,nv,sizeof nv); a[i].nr=++k;
                printf("  %2d. %-32s x %5d  y %5d  retning %3d  hoyde %3d  sektor %d,%d\n",k,nv,a[i].x,a[i].y,a[i].rot*360/256,a[i].hoy,a[i].ox,a[i].oy); } printf("\n"); }
        if(nsl){ printf("Tas ut av [fast] (du fjernet dem i spillet):\n");
            for(i=0;i<nf;i++) if(f[i].slett){ char nv[48]; navn(ini,f[i].kl,nv,sizeof nv); f[i].nr=++k; printf("  %2d. %-6s %-32s x %5d  y %5d  sektor %d,%d\n",k,f[i].id,nv,f[i].x,f[i].y,f[i].ox,f[i].oy); } printf("\n"); }
        if(nfn){ printf("Fjernes fra kartet (en gang per lagring nar du kommer til stedet):\n");
            for(i=0;i<nfj;i++) if(fj[i].aktiv){ char nv[48]; navn(ini,fj[i].kl,nv,sizeof nv); fj[i].nr=++k; printf("  %2d. %-32s x %5d  y %5d  sektor %d,%d\n",k,nv,fj[i].x,fj[i].y,fj[i].ox,fj[i].oy); } printf("\n"); }
        printf("Trykk Enter for a ta med alt. Skriv numre som skal hoppes over (f.eks. 1,3), eller Q for a avbryte: ");
        fflush(stdout); if(!fgets(linje,sizeof linje,stdin)) linje[0]=0;
        if(linje[0]=='q'||linje[0]=='Q'){ printf("Avbrutt. Ingenting er endret.\n"); return 0; }
        { char *p=linje; while(*p){ if(*p>='0'&&*p<='9'){ int v=strtol(p,&p,10);
            for(i=0;i<na;i++) if(a[i].aktiv&&a[i].nr==v){ a[i].aktiv=0; printf("  hopper over %d\n",v); }
            for(i=0;i<nf;i++) if(f[i].slett&&f[i].nr==v){ f[i].slett=0; printf("  hopper over %d\n",v); }
            for(i=0;i<nfj;i++) if(fj[i].aktiv&&fj[i].nr==v){ fj[i].aktiv=0; printf("  hopper over %d\n",v); } } else p++; } }
    }
    strftime(ts,sizeof ts,"%Y%m%d_%H%M%S",lt); strftime(idb,sizeof idb,"%y%m%d%H%M",lt);
    snprintf(bk,sizeof bk,"%s" SEP "RCMusket_backup",rot); MKDIR(bk); snprintf(bk,sizeof bk,"%s" SEP "RCMusket_backup" SEP "bakt",rot); MKDIR(bk);
    nny=0; nsl=0; nfn=0; for(i=0;i<na;i++) if(a[i].aktiv) nny++; for(i=0;i<nf;i++) if(f[i].slett) nsl++; for(i=0;i<nfj;i++) if(fj[i].aktiv) nfn++;
    if(nny||nsl||nfn){
        int antf=0,antr=nrv,nr; long len=0; char *ny=malloc(ni+(na+nf+nfj+nrv)*300+512);
        for(i=0;i<nf;i++) if(!f[i].slett) antf++; antf+=nny; antr+=nfn;
        if(antf>99||antr>99){ printf("For mange poster (fast %d, fjern %d; hoyst 99 hver). Ingenting er endret.\n",antf,antr); return 1; }
        snprintf(pa,sizeof pa,"%s" SEP "skip_%s.ini",bk,ts); if(!skriv_fil(pa,ini,ni)){ printf("Klarte ikke lage kopi av skip.ini. Ingenting er endret.\n"); return 1; }
        /* alt før [fast]-postene, så ny [fast], så resten (med [fjern] skrevet på nytt) */
        memcpy(ny,ini,fa-ini); len=fa-ini;
        len+=sprintf(ny+len,"antall=%d\r\n",antf); nr=0;
        for(i=0;i<nf;i++) if(!f[i].slett){ len+=sprintf(ny+len,"%d=%s\r\n",++nr,fv[i]); }
        for(i=0,j=0;i<na;i++) if(a[i].aktiv){ len+=sprintf(ny+len,"%d=B%s%02d,%s,%d,%d,%d,%d,%d,%d\r\n",++nr,idb,++j,a[i].kl,a[i].x,a[i].y,a[i].hoy,a[i].rot,a[i].ox,a[i].oy); }
        len+=sprintf(ny+len,"\r\n");
        { char *p=fe; char *e=ini+ni;
          if(ra){ memcpy(ny+len,p,ra-p); len+=ra-p; p=re; }
          else { memcpy(ny+len,p,e-p); len+=e-p; p=e; if(len&&ny[len-1]!='\n') len+=sprintf(ny+len,"\r\n"); len+=sprintf(ny+len,"\r\n[fjern]\r\n"); }
          len+=sprintf(ny+len,"antall=%d\r\n",antr); nr=0;
          for(i=0;i<nrv;i++) len+=sprintf(ny+len,"%d=%s\r\n",++nr,rv[i]);
          for(i=0,j=0;i<nfj;i++) if(fj[i].aktiv) len+=sprintf(ny+len,"%d=R%s%02d,%s,%d,%d,%d,%d\r\n",++nr,idb,++j,fj[i].kl,fj[i].x,fj[i].y,fj[i].ox,fj[i].oy);
          len+=sprintf(ny+len,"\r\n"); memcpy(ny+len,p,e-p); len+=e-p; }
        if(!skriv_fil(pi,ny,len)){ printf("Klarte ikke skrive skip.ini (er spillet apent?). Kopien ligger i RCMusket_backup\\bakt.\n"); return 1; }
        printf("\nBakt inn i RCMusket\\skip.ini: %d lagt til, %d tatt ut av [fast], %d fjernes fra kartet.\nKopi av forrige skip.ini: RCMusket_backup\\bakt\\skip_%s.ini\n",nny,nsl,nfn,ts);
    }
    snprintf(pa,sizeof pa,"%s" SEP "plassering_%s.bin",bk,ts);
    if(rename(pb,pa)==0) printf("plassering.bin er flyttet til RCMusket_backup\\bakt\\plassering_%s.bin, sa neste kjoring bare tar nye.\n",ts);
    else printf("Klarte ikke flytte plassering.bin (er spillet apent?).\n");
    printf("\nTrykk Enter for a lukke."); fflush(stdout); { char l[8]; if(!fgets(l,sizeof l,stdin)) l[0]=0; }
    return 0; }
