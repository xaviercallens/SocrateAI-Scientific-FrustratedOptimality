// Préfiltre (flottant, étage X) : t = (2a+1)pi/log 2, score = -sum_{p=3..} p^(11-sigma) cos(t log p). Garde les K meilleurs.
// Usage : pre tmax sigma [np]. np = nombre de premiers à partir de 3 : 13 par défaut (3 à 43) ; np = 8 (3 à 23) refait l'essai consigné.
// Pour h = 3, même l'alignement parfait jusqu'à p = 41 reste sous la cible à sigma = 12,01 (VR-32 D5) : il faut p >= 43.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#ifndef M_PIl
#define M_PIl 3.141592653589793238462643383279502884L
#endif
#define K 4000
static int cmp(const void*x,const void*y){double d=*(const double*)y-*(const double*)x;return d>0?1:d<0?-1:0;}
int main(int argc,char**argv){ double tmax=atof(argv[1]), sig=atof(argv[2]);
  int P[]={3,5,7,11,13,17,19,23,29,31,37,41,43}; int np=argc>3?atoi(argv[3]):13; long double lp[13]; double w[13];
  if(np<1||np>13) return 2;
  for(int i=0;i<np;i++){lp[i]=logl((long double)P[i]); w[i]=pow(P[i],11-sig);}
  long double step=2*M_PIl/logl(2.0L), t0=M_PIl/logl(2.0L); long amax=(long)(tmax/step);
  double thr=-1e9; double *bs=malloc(sizeof(double)*K*2); long double *bt=malloc(sizeof(long double)*K*2); int nb=0;
  for(long a=0;a<amax;a++){ long double t=t0+a*step; double s=0;
    for(int i=0;i<np;i++){ long double x=t*lp[i]; x-=2*M_PIl*floorl(x/(2*M_PIl)); s-=w[i]*cos((double)x);} 
    if(s>thr){ bs[nb]=s; bt[nb]=t; nb++;
      if(nb==2*K){ // keep best K: find K-th value by simple selection
        double *tmp=malloc(sizeof(double)*nb); for(int i=0;i<nb;i++)tmp[i]=bs[i];
        qsort(tmp,nb,sizeof(double),cmp); thr=tmp[K-1]; free(tmp);
        int m=0; for(int i=0;i<nb;i++) if(bs[i]>=thr){bs[m]=bs[i];bt[m]=bt[i];m++;} nb=m; } } }
  for(int i=0;i<nb;i++) printf("%.6f %.12Lf\n",bs[i],bt[i]); return 0; }
