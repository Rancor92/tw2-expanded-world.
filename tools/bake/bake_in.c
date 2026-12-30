/* ExpandedWorld_BakeIn.exe (Rancor 30.12: «et offline Windows tool som baker inn alt jeg har plassert»).
   Leser RCMusket\plassering.bin (plasseringsmodusen), tar bort angrede (type 2) og fjernede (type 3) plasseringer og det som allerede står i
   skip.ini [fast], viser lista og spør, legger resten til [fast] i RCMusket\skip.ini (kopi av skip.ini først) og flytter plassering.bin til
   RCMusket_backup\bakt\ så neste kjøring bare tar nye plasseringer. Sletter ingenting. Kjøres fra spillmappa (der TwoWorlds2_ExpandedWorld.exe ligger).
   Post i plassering.bin (212 byte): 'PLAS', t, type, n, klasse[32], sektor, opphav x/y, størrelse x/y, x, y, z, retning, høyde, avstand, objekt, ... */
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
typedef struct { char kl[32]; int x,y,rot,hoy,ox,oy; u32 o; int aktiv, hopp; } Akt;
static char *les_fil(const char *p,long *n){ FILE *f=fopen(p,"rb"); char *b; if(!f) return 0; fseek(f,0,SEEK_END); *n=ftell(f); fseek(f,0,SEEK_SET); b=malloc(*n+1); if(fread(b,1,*n,f)!=(size_t)*n){ fclose(f); free(b); return 0; } b[*n]=0; fclose(f); return b; }
static int skriv_fil(const char *p,const char *b,long n){ FILE *f=fopen(p,"wb"); if(!f) return 0; if(fwrite(b,1,n,f)!=(size_t)n){ fclose(f); return 0; } fclose(f); return 1; }
static int rnd(float v){ return (int)(v<0?v-0.5f:v+0.5f); }
/* visningsnavn fra katalogen: «KLASSE|Navn» */
static void navn(const char *ini,const char *kl,char *ut,int max){ char nål[64]; const char *p=ini; int n=snprintf(nål,sizeof nål,"=%s|",kl);
    strncpy(ut,kl,max-1); ut[max-1]=0;
    while((p=strstr(p,nål))){ const char *q=p+n; int i=0; while(*q&&*q!='|'&&*q!='\r'&&*q!='\n'&&i<max-1) ut[i++]=*q++; ut[i]=0; return; } }
int main(int argc,char **argv){
    const char *rot=argc>1?argv[1]:"."; char pb[512],pi[512],bk[512],pa[512],ts[32]; long nb=0,ni=0; char *bin,*ini; int nrec,i,j,na=0,nny=0;
    Akt *a; time_t tt=time(0); struct tm *lt=localtime(&tt);
    printf("Two Worlds II Expanded World - bake inn plasseringer\n\n");
    snprintf(pb,sizeof pb,"%s" SEP "RCMusket" SEP "plassering.bin",rot); snprintf(pi,sizeof pi,"%s" SEP "RCMusket" SEP "skip.ini",rot);
    bin=les_fil(pb,&nb); if(!bin||nb<212){ printf("Ingen nye plasseringer (fant ikke RCMusket\\plassering.bin).\nKjor verktoyet fra spillmappa etter at du har plassert ting og lukket spillet.\n"); return 0; }
    ini=les_fil(pi,&ni); if(!ini){ printf("Fant ikke RCMusket\\skip.ini. Ingenting er endret.\n"); return 1; }
    nrec=(int)(nb/212); a=calloc(nrec,sizeof(Akt));
    for(i=0;i<nrec;i++){ Plas r; memcpy(&r,bin+i*212,212); if(r.m!=0x53414c50) continue;
        if(r.type==1){ Akt *q=&a[na++]; memcpy(q->kl,r.kl,32); q->kl[31]=0; q->x=rnd(r.x); q->y=rnd(r.y); q->rot=r.rot&255; q->hoy=r.hoy; q->ox=r.ox; q->oy=r.oy; q->o=r.o; q->aktiv=1; }
        else if(r.type==2||r.type==3){ for(j=na-1;j>=0;j--) if(a[j].aktiv&&a[j].o==r.o){ a[j].aktiv=0; break; } } }
    /* allerede i [fast]: samme klasse innen 2 enheter */
    { const char *f=strstr(ini,"[fast]"); for(i=0;i<na&&f;i++) if(a[i].aktiv){ char nål[48]; const char *p=f; snprintf(nål,sizeof nål,",%s,",a[i].kl);
        while((p=strstr(p,nål))&&p<f+200000){ int x,y; if(sscanf(p+strlen(nål),"%d,%d",&x,&y)==2&&abs(x-a[i].x)<=2&&abs(y-a[i].y)<=2){ a[i].aktiv=0; break; } p++; } } }
    for(i=0;i<na;i++) if(a[i].aktiv) nny++;
    if(!nny){ printf("Ingen nye plasseringer a bake inn (alt er angret, fjernet eller allerede bakt inn).\n"); }
    else {
        char linje[64]; int k=0;
        printf("Disse plasseringene blir bakt inn (lages en gang per lagring nar du kommer til stedet):\n\n");
        for(i=0;i<na;i++) if(a[i].aktiv){ char nv[48]; navn(ini,a[i].kl,nv,sizeof nv); k++; a[i].hopp=k;
            printf("  %2d. %-32s x %5d  y %5d  retning %3d  hoyde %3d  sektor %d,%d\n",k,nv,a[i].x,a[i].y,a[i].rot*360/256,a[i].hoy,a[i].ox,a[i].oy); }
        printf("\nTrykk Enter for a bake inn alle. Skriv numre som skal hoppes over (f.eks. 1,3), eller Q for a avbryte: ");
        fflush(stdout); if(!fgets(linje,sizeof linje,stdin)) linje[0]=0;
        if(linje[0]=='q'||linje[0]=='Q'){ printf("Avbrutt. Ingenting er endret.\n"); return 0; }
        { char *p=linje; while(*p){ int v; if(*p>='0'&&*p<='9'){ v=strtol(p,&p,10); for(i=0;i<na;i++) if(a[i].aktiv&&a[i].hopp==v){ a[i].aktiv=0; printf("  hopper over %d\n",v); } } else p++; } }
    }
    /* skriv [fast] */
    strftime(ts,sizeof ts,"%Y%m%d_%H%M%S",lt);
    snprintf(bk,sizeof bk,"%s" SEP "RCMusket_backup",rot); MKDIR(bk); snprintf(bk,sizeof bk,"%s" SEP "RCMusket_backup" SEP "bakt",rot); MKDIR(bk);
    nny=0; for(i=0;i<na;i++) if(a[i].aktiv) nny++;
    if(nny){
        char *f=strstr(ini,"[fast]"),*ant,*slutt,*ny; int gml=0,nyant; long len; char idb[16]; int nr=0;
        if(!f){ printf("Fant ikke [fast] i skip.ini. Ingenting er endret.\n"); return 1; }
        ant=strstr(f,"\nantall="); if(!ant){ printf("Fant ikke antall= under [fast]. Ingenting er endret.\n"); return 1; } ant++;
        gml=atoi(ant+7); nyant=gml+nny; if(nyant>99){ printf("For mange faste plasseringer (%d, hoyst 99). Ingenting er endret.\n",nyant); return 1; }
        snprintf(pa,sizeof pa,"%s" SEP "skip_%s.ini",bk,ts); if(!skriv_fil(pa,ini,ni)){ printf("Klarte ikke lage kopi av skip.ini. Ingenting er endret.\n"); return 1; }
        /* slutten av [fast]: neste seksjon */
        slutt=strstr(f+6,"\n["); if(!slutt) slutt=ini+ni; else slutt++;
        ny=malloc(ni+nny*200+64); len=0;
        { long a0=ant-ini; memcpy(ny,ini,a0); len=a0; len+=sprintf(ny+len,"antall=%d",nyant); { char *e=ant; while(*e&&*e!='\r'&&*e!='\n') e++; memcpy(ny+len,e,slutt-e); len+=slutt-e; } }
        /* fjern tomme linjer på slutten av [fast] før vi legger til */
        while(len>2&&ny[len-1]=='\n'&&(ny[len-2]=='\n'||(ny[len-2]=='\r'&&len>3&&ny[len-3]=='\n'))) len-=(ny[len-2]=='\r')?2:1;
        for(i=0;i<na;i++) if(a[i].aktiv){ nr++; strftime(idb,sizeof idb,"B%y%m%d%H%M",lt);
            len+=sprintf(ny+len,"%d=%s%02d,%s,%d,%d,%d,%d,%d,%d\r\n",gml+nr,idb,nr,a[i].kl,a[i].x,a[i].y,a[i].hoy,a[i].rot,a[i].ox,a[i].oy); }
        len+=sprintf(ny+len,"\r\n"); memcpy(ny+len,slutt,(ini+ni)-slutt); len+=(ini+ni)-slutt;
        if(!skriv_fil(pi,ny,len)){ printf("Klarte ikke skrive skip.ini (er spillet apent?). Kopien ligger i RCMusket_backup\\bakt.\n"); return 1; }
        printf("\n%d plassering(er) bakt inn i RCMusket\\skip.ini [fast]. Kopi av forrige skip.ini: RCMusket_backup\\bakt\\skip_%s.ini\n",nny,ts);
    }
    snprintf(pa,sizeof pa,"%s" SEP "plassering_%s.bin",bk,ts);
    if(rename(pb,pa)==0) printf("plassering.bin er flyttet til RCMusket_backup\\bakt\\plassering_%s.bin, sa neste kjoring bare tar nye.\n",ts);
    else printf("Klarte ikke flytte plassering.bin (er spillet apent?).\n");
    return 0; }
