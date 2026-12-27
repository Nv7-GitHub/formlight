// Two-layer grid router with negotiated congestion (0.1 mm grid, 0.2 mm tracks, 0.5 mm vias). Input/output: see route_signals.py
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define NX 501
#define NY 1106
#define N (NX*NY)
#define T(l,x,y) ((l)*N+(y)*NX+(x))
static int stT[2*N],stV[N]; static unsigned short ocT[2*N],ocV[N]; static float base[2*N],hist[2*N],hV[N];
static float g[2*N]; static int from[2*N],stamp[2*N],cur=0; static char goal[2*N];
typedef struct{int net,l,x0,y0,x1,y1,comp;}Term; static Term tm[4000]; static int nt;
typedef struct{int *p,n,cap;}Path; static Path path[500];
static void own(int*a,int i,int net){if(a[i]==0)a[i]=net;else if(a[i]!=net)a[i]=-1;}
static void block(int*a,int net,double x0,double y0,double x1,double y1,double r){
  for(int y=fmax(0,floor((y0-r)*10));y<=fmin(NY-1,ceil((y1+r)*10));y++)for(int x=fmax(0,floor((x0-r)*10));x<=fmin(NX-1,ceil((x1+r)*10));x++){
    double dx=fmax(fmax(x0-x*.1,x*.1-x1),0),dy=fmax(fmax(y0-y*.1,y*.1-y1),0); if(dx*dx+dy*dy<r*r-1e-9)own(a,y*NX+x,net);}}
static void disc(unsigned short*a,int x,int y,double r,int s){int R=ceil(r*10);for(int j=-R;j<=R;j++)for(int i=-R;i<=R;i++)if((i*i+j*j)*.01<r*r&&x+i>=0&&x+i<NX&&y+j>=0&&y+j<NY)a[(y+j)*NX+x+i]+=s;}
static void put(int n,int s){Path*p=&path[n];for(int i=0;i<p->n;i++){int a=p->p[i];int via=a<0;if(via)a=-a-1;int l=a/N,x=(a%N)%NX,y=(a%N)/NX;
  if(via){disc(ocT,x,y,.51,s);disc(ocT+N,x,y,.51,s);disc(ocV,x,y,.66,s);}else{disc(ocT+l*N,x,y,.36,s);disc(ocV,x,y,.51,s);}}}
static struct{float f;int i;}hp[8000000];static int hn;
static void push(float f,int i){int k=hn++;while(k&&hp[(k-1)/2].f>f){hp[k]=hp[(k-1)/2];k=(k-1)/2;}hp[k].f=f;hp[k].i=i;}
static int pop(void){int r=hp[0].i;float f=hp[--hn].f;int i=hp[hn].i,k=0;for(;;){int c=2*k+1;if(c>=hn)break;if(c+1<hn&&hp[c+1].f<hp[c].f)c++;if(hp[c].f>=f)break;hp[k]=hp[c];k=c;}hp[k].f=f;hp[k].i=i;return r;}
static void add(Path*p,int v){if(p->n==p->cap)p->p=realloc(p->p,(p->cap=p->cap*2+256)*sizeof(int));p->p[p->n++]=v;}
static double pres=.5; static int ban[N],bn=0; static const int DX[]={1,-1,0,0,1,1,-1,-1},DY[]={0,0,1,-1,1,-1,1,-1};
static int route(int net){Path*P=&path[net];P->n=0;int id[600],k=0;for(int i=0;i<nt;i++)if(tm[i].net==net)id[k++]=i;if(k<2)return 1;int comp[600];for(int i=0;i<k;i++)comp[i]=tm[id[i]].comp;int ok=1;
  // connect component of terminal 0 outwards
  int C0=comp[0];
  for(;;){int best=-1;for(int i=0;i<k;i++)if(comp[i]!=C0){best=i;break;}if(best<0)break;
    bn++;for(int i=0;i<P->n;i++)if(P->p[i]<0){int a=-P->p[i]-1,X=a%NX,Y=a/NX;for(int j=-6;j<=6;j++)for(int h=-6;h<=6;h++)if(X+h>=0&&X+h<NX&&Y+j>=0&&Y+j<NY)ban[(Y+j)*NX+X+h]=bn;}
    cur++;hn=0;static int seeds[2000000];int ns=0;memset(goal,0,sizeof goal);
    int gx0=1e9,gx1=-1,gy0=1e9,gy1=-1;
    for(int i=0;i<k;i++){Term*t=&tm[id[i]];for(int l=0;l<2;l++)if(t->l==l||t->l==2)for(int y=t->y0;y<=t->y1;y++)for(int x=t->x0;x<=t->x1;x++){int a=T(l,x,y);if(comp[i]==C0)seeds[ns++]=a;else{goal[a]=1;if(x<gx0)gx0=x;if(x>gx1)gx1=x;if(y<gy0)gy0=y;if(y>gy1)gy1=y;}}}
    for(int i=0;i<P->n;i++){int a=P->p[i];if(a<0){a=-a-1;seeds[ns++]=a%N;seeds[ns++]=N+a%N;}else seeds[ns++]=a;}
    #define H(x,y) (fmaxf(0,fmaxf(fmaxf(gx0-(x),(x)-gx1),fmaxf(gy0-(y),(y)-gy1))))
    for(int i=0;i<ns;i++){int a=seeds[i];if(stamp[a]==cur)continue;stamp[a]=cur;g[a]=0;from[a]=-1;push(H((a%N)%NX,(a%N)/NX),a);}
    int end=-1;while(hn){float f=hp[0].f;int a=pop();int l=a/N,x=(a%N)%NX,y=(a%N)/NX;if(f>g[a]+H(x,y)+1e-3)continue;if(goal[a]){end=a;break;}
      for(int d=0;d<9;d++){int b;float c;if(d<8){int X=x+DX[d],Y=y+DY[d];if(X<0||Y<0||X>=NX||Y>=NY)continue;b=T(l,X,Y);if(stT[b]&&stT[b]!=net)continue;if(base[b]>900)continue;c=(d<4?1:1.4142f)*(base[b]+hist[b])*(1+pres*ocT[b]);
          if(from[a]>=0&&from[a]/N==l){int px=x-(from[a]%N)%NX,py=y-(from[a]%N)/NX;if(px!=DX[d]||py!=DY[d])c+=.3f+(px*DX[d]+py*DY[d]<=0?3:0);}}
        else{int q=y*NX+x;b=T(1-l,x,y);if(stV[q]&&stV[q]!=net)continue;if(stV[q]==net||ban[q]==bn)continue;if(base[b]>900||base[a]>900)continue;if(stT[b]&&stT[b]!=net)continue;c=(14+hV[q])*(1+pres*ocV[q]);}
        float G=g[a]+c;if(stamp[b]!=cur||G<g[b]-1e-4){stamp[b]=cur;g[b]=G;from[b]=a;if(hn<7999990)push(G+H((b%N)%NX,(b%N)/NX),b);}}}
    if(end<0){ok=0;fprintf(stderr,"net %d: no path from terminal near %.1f %.1f\n",net,tm[id[best]].x0*.1,tm[id[best]].y0*.1);for(int i=0;i<k;i++)if(i==best)comp[i]=C0;continue;}
    int ge=-1;for(int i=0;i<k;i++){Term*t=&tm[id[i]];int l=end/N,x=(end%N)%NX,y=(end%N)/NX;if(comp[i]!=C0&&(t->l==2||t->l==l)&&x>=t->x0&&x<=t->x1&&y>=t->y0&&y<=t->y1){ge=comp[i];break;}}
    for(int i=0;i<k;i++)if(comp[i]==ge)comp[i]=C0;
    for(int a=end;a>=0;a=from[a]){add(P,a);if(from[a]>=0&&from[a]/N!=a/N)add(P,-(a%N)-1);}}
  return ok;}
int main(int c,char**v){FILE*f=fopen(v[1],"r");srand(c>2?atoi(v[2]):1);char k;static char fail[500];int nn=0;for(int i=0;i<2*N;i++)base[i]=1;
  for(int l=0;l<2;l++)for(int y=0;y<NY;y++)for(int x=0;x<NX;x++)if(x<4||y<4||x>NX-5||y>NY-5){stT[T(l,x,y)]=-1;if(!l)stV[y*NX+x]=-1;}
  for(int y=0;y<NY;y++)for(int x=0;x<NX;x++)if(x<6||y<6||x>NX-7||y>NY-7)stV[y*NX+x]=-1;
  while(fscanf(f," %c",&k)==1){if(k=='B'){int net,l;double a,b,d,e,x;if(fscanf(f,"%d %d %lf %lf %lf %lf %lf",&net,&l,&a,&b,&d,&e,&x)!=7)return 2;for(int q=0;q<2;q++)if(l==q||l==2)block(stT+q*N,net,a,b,d,e,.1+.151+x);block(stV,net,a,b,d,e,.25+.151+x);}
    else if(k=='T'){Term*t=&tm[nt++];double a,b,d,e;if(fscanf(f,"%d %d %lf %lf %lf %lf %d",&t->net,&t->l,&a,&b,&d,&e,&t->comp)!=7)return 2;t->x0=ceil(a*10-1e-6);t->y0=ceil(b*10-1e-6);t->x1=floor(d*10+1e-6);t->y1=floor(e*10+1e-6);if(t->x1<t->x0)t->x0=t->x1=round((a+d)*5);if(t->y1<t->y0)t->y0=t->y1=round((b+e)*5);if(t->net>nn)nn=t->net;}
    else if(k=='C'){int l;double a,b,d,e,w;if(fscanf(f,"%d %lf %lf %lf %lf %lf",&l,&a,&b,&d,&e,&w)!=6)return 2;for(int y=fmax(0,ceil(b*10));y<=fmin(NY-1,floor(e*10));y++)for(int x=fmax(0,ceil(a*10));x<=fmin(NX-1,floor(d*10));x++)if(base[T(l,x,y)]<w)base[T(l,x,y)]=w;}}
  int bad=0;for(int it=0;it<220;it++){bad=0;int rr=0;int off=it?rand()%nn:0;for(int q=0;q<nn;q++){int n=(q*7919+off)%nn+1;if(nn%7919==0)n=q+1;if(it){int cf=0;for(int i=0;i<path[n].n;i++){int a=path[n].p[i];if(a<0?ocV[-a-1]>1:ocT[a]>1){/* own stamps overlap */}}
          put(n,-1);for(int i=0;i<path[n].n;i++){int a=path[n].p[i];if(a<0){if(ocV[-a-1]){cf=1;hV[-a-1]+=6+it*.3;}}else if(ocT[a]){cf=1;hist[a]+=.4+it*.03;}}if(!cf&&!fail[n]&&!(it%12==11&&rand()%4==0)){put(n,1);continue;}bad+=cf;}
        rr++;fail[n]=!route(n);put(n,1);}
      fprintf(stderr,"pass %d rerouted %d conflicts %d\n",it,rr,bad);if(it&&!bad){int any=0;for(int n=1;n<=nn;n++)any+=fail[n];if(!any||it>60)break;}pres=pres*1.12+.1;if(pres>60)pres=8;}
  int nf=0;for(int n=1;n<=nn;n++){nf+=fail[n];for(int i=0;i<path[n].n;i++)printf("%d %d\n",n,path[n].p[i]);printf("%d E\n",n);}double tc=0;for(int n=1;n<=nn;n++)for(int i=0;i<path[n].n;i++)tc+=path[n].p[i]<0?14:base[path[n].p[i]];fprintf(stderr,"failed nets %d, conflicts %d, cost %.0f\n",nf,bad,tc);return 0;}
