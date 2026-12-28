/* BRR: le int16 mono de stdin, escreve blocos de 9 bytes; o ultimo leva a marca de fim. gcc -O2 -o brrenc brrenc.c */
#include <stdio.h>
#include <stdlib.h>
static int pred(int f,int a,int b){
    switch(f){case 1:return a+((-a)>>4);case 2:return 2*a+((-3*a)>>5)-b+(b>>4);case 3:return 2*a+((-13*a)>>6)-b+((3*b)>>4);}return 0;}
int main(void){
    short *x=malloc(1<<24);long n=fread(x,2,1<<23,stdin);while(n%16)x[n++]=0;
    int p=0,q=0;
    for(long i=0;i<n;i+=16){
        double be=1e30;int br=0,bf=0,bp=0,bq=0,bn[16]={0};
        for(int f=0;f<(i?4:1);f++)for(int r=0;r<13;r++){
            int a=p,b=q,ns[16],k;double e=0;
            for(k=0;k<16;k++){
                int t=x[i+k]>>1,pr=pred(f,a,b),d=(t-pr)*2,h=(1<<r)>>1,v=(d+(d<0?-h:h))/(1<<r);
                if(v<-8)v=-8;if(v>7)v=7;
                int s=((v*(1<<r))>>1)+pr;
                if(s<-16384||s>16383)break;                 /* sem estouro de 15 bits */
                e+=(double)(s-t)*(s-t);b=a;a=s;ns[k]=v&15;if(e>=be)break;}
            if(k==16&&e<be){be=e;br=r;bf=f;bp=a;bq=b;for(k=0;k<16;k++)bn[k]=ns[k];}}
        p=bp;q=bq;putchar(br<<4|bf<<2|(i+16>=n));
        for(int k=0;k<16;k+=2)putchar(bn[k]<<4|bn[k+1]);}
    return 0;}
