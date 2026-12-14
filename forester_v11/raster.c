#include <math.h>
#include <stdint.h>
void draw(int w,int h,int n,float *v,uint8_t *col,float *z,uint8_t *rgb){
for(int i=0;i<n;i++,v+=9,col+=3){
float x=v[0],y=v[1],a=v[3]-x,b=v[4]-y,c=v[6]-x,d=v[7]-y,det=a*d-b*c;
if(fabsf(det)<0.0001f)continue;
int l=fmaxf(0,floorf(fminf(x,fminf(v[3],v[6])))),r=fminf(w-1,ceilf(fmaxf(x,fmaxf(v[3],v[6]))));
int u=fmaxf(0,floorf(fminf(y,fminf(v[4],v[7])))),m=fminf(h-1,ceilf(fmaxf(y,fmaxf(v[4],v[7]))));
for(int j=u;j<=m;j++)for(int k=l;k<=r;k++){
float s=((k-x)*d-(j-y)*c)/det,t=((j-y)*a-(k-x)*b)/det;
if(s<-.00001f||t<-.00001f||s+t>1.00001f)continue;
float depth=v[2]+s*(v[5]-v[2])+t*(v[8]-v[2]);int p=j*w+k;
if(depth>z[p]){z[p]=depth;for(int o=0;o<3;o++)rgb[3*p+o]=col[o];}
}}}
